# Copyright (c) 2026, Miyano Việt Nam.
"""Test công cụ chụp số liệu công-lương (`miyano_hrm/tools/hr_snapshot.py`).

Công cụ chạy cả bằng `exec()` trên bench không có `miyano_hrm`, nên test nạp nó đúng kiểu đó:
đọc file nguồn rồi `exec()` vào một namespace riêng.

Chạy bằng `bench --site miyano2 run-tests --app miyano_hrm --module miyano_hrm.tests.test_hr_snapshot`.
"""

import json
import os
import sys
import tempfile
from unittest import mock

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import getdate

from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.vn_test_utils import default_company, test_employee
from miyano_hrm.tests.work_calendar_fixture import set_company_weekdays

MONTH = "2099-06"
TOOL_PATH = os.path.join(os.path.dirname(__file__), "..", "tools", "hr_snapshot.py")

TOP_KEYS = {
	"versions",
	"counts",
	"attendance",
	"sheet",
	"salary_stored",
	"salary",
	"perms",
	"workflows",
	"server_scripts",
	"client_scripts",
	"meta",
}


def load_tool():
	"""Nạp công cụ bằng `exec()`, y như cách chạy trên bench "trước"."""
	namespace = {"__name__": "hr_snapshot_exec"}
	with open(TOOL_PATH, encoding="utf-8") as f:
		exec(compile(f.read(), TOOL_PATH, "exec"), namespace)  # nosemgrep
	return frappe._dict(namespace)


FIRED = []


def hook_block(doc, method=None):
	frappe.throw("hook chan", frappe.ValidationError)


def hook_commit(doc, method=None):
	frappe.db.commit()


def hook_defer(doc, method=None):
	frappe.db.after_commit.add(lambda: FIRED.append("after"))
	frappe.db.before_commit.add(lambda: FIRED.append("before"))


def make_assignment(employee, structure="ZZ Snapshot Test Structure"):
	"""Cấu trúc lương tối thiểu + gán cho nhân viên từ đầu 2099, chỉ để có `Salary Structure Assignment`.

	Không dùng `make_salary_structure` của hrms vì nó dựng tài khoản theo tên tiếng Anh, vỡ trên
	công ty có hệ thống tài khoản tiếng Việt.
	"""
	company = default_company()
	component = "ZZ Snapshot Basic"
	if not frappe.db.exists("Salary Component", component):
		frappe.get_doc(
			{
				"doctype": "Salary Component",
				"salary_component": component,
				"salary_component_abbr": "ZZSB",
				"type": "Earning",
			}
		).insert()
	doc = frappe.get_doc(
		{
			"doctype": "Salary Structure",
			"name": structure,
			"company": company,
			"payroll_frequency": "Monthly",
			"currency": frappe.get_cached_value("Company", company, "default_currency"),
			"earnings": [{"salary_component": component, "amount_based_on_formula": 1, "formula": "base"}],
		}
	).insert()
	doc.submit()
	assignment = frappe.get_doc(
		{
			"doctype": "Salary Structure Assignment",
			"employee": employee,
			"salary_structure": structure,
			"company": company,
			"from_date": "2099-01-01",
			"base": 10000000,
			"currency": doc.currency,
		}
	).insert()
	assignment.submit()
	return assignment


class TestHrSnapshot(PerTestRollback, FrappeTestCase):
	def setUp(self):
		# Từ Task 13 phiếu lương là `MiyanoSalarySlip`: ngày nghỉ của phiếu đọc lịch tuần (`work_schedule`), như
		# fork. `miyano2` chưa khai lịch tuần (cho-nguoi-dung N5) nên dựng mặc định T2-T6 trong savepoint.
		set_company_weekdays()
		self.tool = load_tool()
		self.tmp = tempfile.TemporaryDirectory()
		self.addCleanup(self.tmp.cleanup)
		self.out = os.path.join(self.tmp.name, "snap.json")

	def make_data(self):
		if not frappe.db.exists("Fiscal Year", "2099"):
			frappe.get_doc(
				{
					"doctype": "Fiscal Year",
					"year": "2099",
					"year_start_date": "2099-01-01",
					"year_end_date": "2099-12-31",
				}
			).insert()
		emp = test_employee("snapshot_fixture@snapshot.test")
		frappe.db.set_value("Employee", emp, "date_of_joining", "2098-01-01")
		make_assignment(emp)
		att = frappe.get_doc(
			{
				"doctype": "Attendance",
				"employee": emp,
				"attendance_date": "2099-06-15",
				"status": "Present",
				"company": default_company(),
			}
		).insert()
		att.submit()
		return emp

	def test_works_when_exec_splits_globals_and_locals(self):
		# `bench console` nhúng IPython trong một hàm: `exec()` gõ ở dấu nhắc chạy với globals khác locals, nên mọi
		# hàm/hằng định nghĩa rơi vào locals mà `__globals__` của hàm là dict kia. Công cụ vẫn phải chạy.
		local_scope = {}
		with open(TOOL_PATH, encoding="utf-8") as handle:
			exec(compile(handle.read(), TOOL_PATH, "exec"), {}, local_scope)  # nosemgrep
		out = os.path.join(self.tmp.name, "split.json")
		result = local_scope["snapshot"]([MONTH], out)
		self.assertTrue(TOP_KEYS <= set(result))
		self.assertTrue(os.path.exists(out))
		self.assertEqual(local_scope["compare"](result, result), [])

	def test_refuses_other_sites(self):
		original = frappe.local.site
		frappe.local.site = "miyano"
		try:
			with self.assertRaises(Exception):
				self.tool.snapshot([MONTH], self.out)
		finally:
			frappe.local.site = original
		self.assertFalse(os.path.exists(self.out))

	def test_compare_identical_is_empty(self):
		snap = {"salary": {MONTH: {"EMP-1": {"net_pay": 1.0, "components": {"A": 2.0}}}}, "counts": {"x": 1}}
		self.assertEqual(self.tool.compare(snap, json.loads(json.dumps(snap))), [])

	def test_compare_reports_changed_leaf(self):
		before = {"salary": {MONTH: {"X": {"net_pay": 100.0, "gross_pay": 120.0}}}}
		after = {"salary": {MONTH: {"X": {"net_pay": 101.0, "gross_pay": 120.0}}}}
		self.assertEqual(
			self.tool.compare(before, after),
			[{"path": f"salary.{MONTH}.X.net_pay", "before": 100.0, "after": 101.0}],
		)

	def test_compare_reports_missing_keys(self):
		diff = self.tool.compare({"a": {"b": 1}}, {"a": {"c": 2}})
		self.assertEqual(
			sorted(d["path"] for d in diff),
			["a.b", "a.c"],
		)

	def test_compare_ignore_prefix(self):
		before = {"server_scripts": {"S1": {"disabled": 0}}, "salary": {MONTH: {"X": {"net_pay": 1}}}}
		after = {"server_scripts": {"S1": {"disabled": 1}}, "salary": {MONTH: {"X": {"net_pay": 1}}}}
		self.assertEqual(len(self.tool.compare(before, after)), 1)
		self.assertEqual(self.tool.compare(before, after, frozenset({"server_scripts.S1"})), [])
		self.assertEqual(self.tool.compare(before, after, frozenset({"server_scripts"})), [])

	def test_snapshot_has_all_keys(self):
		emp = self.make_data()
		result = self.tool.snapshot([MONTH], self.out)
		self.assertEqual(set(result), TOP_KEYS)
		with open(self.out, encoding="utf-8") as f:
			on_disk = json.load(f)
		self.assertEqual(set(on_disk), TOP_KEYS)
		self.assertEqual(result["attendance"][emp]["2099-06-15"]["status"], "Present")
		self.assertIn("frappe", result["versions"])
		self.assertIn("Attendance", result["counts"])
		self.assertIn(("status", "Select"), [tuple(m[:2]) for m in result["meta"]["Attendance"]])
		self.assertIn(MONTH, result["salary"])
		self.assertIn(emp, result["salary"][MONTH])
		self.assertNotIn("error", result["salary"][MONTH][emp], result["salary"][MONTH][emp])
		self.assertEqual(result["salary"][MONTH][emp]["gross_pay"], 10000000)

	def test_optional_fields_absent_are_recorded_not_fatal(self):
		emp = self.make_data()
		result = self.tool.snapshot([MONTH], self.out)
		row = result["attendance"][emp]["2099-06-15"]
		meta = frappe.get_meta("Attendance")
		for field in ("custom_attendance_code", "custom_work_credit"):
			if not meta.has_field(field):
				self.assertEqual(row[field], "<không có trường>")

	def test_salary_recompute_leaves_no_trace(self):
		self.make_data()
		slips_before = frappe.db.sql("select name, modified, docstatus from `tabSalary Slip` order by name")
		count_before = frappe.db.count("Salary Slip")
		# tháng của phiếu có sẵn (nếu site có) cộng tháng của dữ liệu test
		months = {MONTH} | {
			getdate(d).strftime("%Y-%m") for d in frappe.get_all("Salary Slip", pluck="start_date", limit=5)
		}
		self.tool.snapshot(sorted(months), self.out)
		self.assertEqual(frappe.db.count("Salary Slip"), count_before)
		self.assertEqual(
			frappe.db.sql("select name, modified, docstatus from `tabSalary Slip` order by name"),
			slips_before,
		)
		self.assertEqual(
			frappe.db.count("Salary Slip", {"start_date": ["between", ["2099-06-01", "2099-06-30"]]}), 0
		)

	def test_gate_error_is_recorded(self):
		emp = self.make_data()
		from hrms.payroll.doctype.salary_slip.salary_slip import SalarySlip

		with mock.patch.object(SalarySlip, "validate", side_effect=frappe.ValidationError("chan")):
			result = self.tool.snapshot([MONTH], self.out)
		self.assertEqual(result["salary"][MONTH][emp], {"error": "ValidationError: chan"})
		# lượt chụp vẫn chạy hết: khoá khác vẫn có mặt
		self.assertEqual(set(result), TOP_KEYS)

	def run_with_doc_event(self, event, handler):
		"""Chạy `snapshot([MONTH])` với một doc_event của Salary Slip đi qua đường hook thật."""
		doc_hooks = {"Salary Slip": {event: [f"{__name__}.{handler.__name__}"]}}
		with mock.patch.object(frappe.local, "doc_events_hooks", doc_hooks, create=True):
			return self.tool.snapshot([MONTH], self.out)

	def test_gate_error_from_doc_event_is_recorded(self):
		emp = self.make_data()

		result = self.run_with_doc_event("validate", hook_block)
		self.assertEqual(result["salary"][MONTH][emp], {"error": "ValidationError: hook chan"})
		self.assertEqual(set(result), TOP_KEYS)
		self.assertEqual(frappe.db.count("Salary Slip", {"employee": emp}), 0)

	def test_hook_commit_is_blocked_and_reported(self):
		emp = self.make_data()
		commit = mock.MagicMock()

		with mock.patch.object(frappe.db, "commit", commit):
			result = self.run_with_doc_event("before_insert", hook_commit)
		commit.assert_not_called()
		self.assertEqual(result["salary"][MONTH][emp]["commit_blocked"], 1)
		self.assertEqual(result["salary"][MONTH][emp]["gross_pay"], 10000000)
		self.assertEqual(frappe.db.count("Salary Slip", {"employee": emp}), 0)

	def test_hook_commit_callbacks_are_discarded(self):
		self.make_data()
		FIRED.clear()
		self.run_with_doc_event("before_insert", hook_defer)
		frappe.db.before_commit.run()
		frappe.db.after_commit.run()
		self.assertEqual(FIRED, [])

	def test_leftover_slip_raises(self):
		"""Rollback hỏng (phiếu còn lại) thì công cụ phải báo to, không im lặng."""
		self.make_data()
		with mock.patch.object(frappe.db, "rollback"):
			with self.assertRaises(RuntimeError):
				self.tool.snapshot([MONTH], self.out)

	def test_check_existing_patched_on_overriding_subclass(self):
		emp = self.make_data()
		from hrms.payroll.doctype.salary_slip.salary_slip import SalarySlip

		class OverridingSlip(SalarySlip):
			def check_existing(self):
				frappe.throw("phieu trung ky", frappe.ValidationError)

		real = frappe.model.document.get_controller

		def fake(doctype):
			return OverridingSlip if doctype == "Salary Slip" else real(doctype)

		with mock.patch("frappe.model.document.get_controller", fake):
			result = self.tool.snapshot([MONTH], self.out)
		self.assertNotIn("error", result["salary"][MONTH][emp], result["salary"][MONTH][emp])

	def test_months_none_lists_closed_months_only(self):
		emp = self.make_data()
		frappe.db.set_value("Employee", emp, "date_of_joining", "2000-01-01")
		current = getdate(frappe.utils.nowdate())
		for day in ("2020-03-10", str(current)):
			frappe.get_doc(
				{
					"doctype": "Attendance",
					"employee": emp,
					"attendance_date": day,
					"status": "Present",
					"company": default_company(),
				}
			).insert().submit()
		months = self.tool.list_months(None)
		self.assertIn("2020-03", months)
		self.assertNotIn("2099-06", months)  # tháng tương lai chưa đóng
		self.assertNotIn(current.strftime("%Y-%m"), months)
		self.assertTrue(all(len(m) == 7 and m[4] == "-" for m in months), months)
		result = self.tool.snapshot(None, self.out)
		self.assertIn("2020-03", result["salary"])
		self.assertNotIn(current.strftime("%Y-%m"), result["salary"])


class TestHrSnapshotPatchedRecompute(PerTestRollback, FrappeTestCase):
	"""Review cuối M7: trên bench có `miyano_hrm`, phiếu tính lại phải đi qua bản vá lõi (`core_patches.apply()`), vì
	`bench console` không qua hook `before_request`/`before_job`. Bench "trước" không có `miyano_hrm` thì bỏ qua."""

	setUp = TestHrSnapshot.setUp
	make_data = TestHrSnapshot.make_data

	def test_core_patches_are_applied_before_recompute(self):
		self.make_data()
		with mock.patch("miyano_hrm.core_patches.apply") as apply:
			self.tool.snapshot([MONTH], self.out)
		apply.assert_called()

	def test_failed_core_patch_stops_the_snapshot(self):
		self.make_data()
		with (
			mock.patch("miyano_hrm.core_patches.apply"),
			mock.patch.dict("miyano_hrm.core_patches.FAILED", {"_test_patch": "hàm gốc đã đổi"}),
		):
			with self.assertRaises(RuntimeError) as raised:
				self.tool.snapshot([MONTH], self.out)
		self.assertIn("_test_patch", str(raised.exception))
		self.assertFalse(os.path.exists(self.out))

	def test_runs_on_a_bench_without_miyano_hrm(self):
		emp = self.make_data()
		with mock.patch.dict(sys.modules, {"miyano_hrm.core_patches": None}):  # import -> ImportError
			result = self.tool.snapshot([MONTH], self.out)
		self.assertNotIn("error", result["salary"][MONTH][emp], result["salary"][MONTH][emp])


class TestHrSnapshotActiveEmployees(PerTestRollback, FrappeTestCase):
	"""Review cuối T4: chỉ tính lại lương cho nhân viên đang làm trong tháng, theo bộ lọc nhân viên của Payroll Entry
	(`hrms` `get_filtered_employees`): trạng thái khác Inactive, vào làm không sau cuối tháng, nghỉ việc không trước
	đầu tháng."""

	setUp = TestHrSnapshot.setUp
	make_data = TestHrSnapshot.make_data

	def salary_of(self, emp):
		return self.tool.snapshot([MONTH], self.out)["salary"][MONTH].get(emp)

	def test_relieved_before_the_month_is_skipped(self):
		emp = self.make_data()
		frappe.db.set_value("Employee", emp, {"status": "Left", "relieving_date": "2099-05-31"})
		self.assertIsNone(self.salary_of(emp))

	def test_relieved_during_the_month_is_kept(self):
		emp = self.make_data()
		frappe.db.set_value("Employee", emp, {"status": "Left", "relieving_date": "2099-06-20"})
		self.assertIsNotNone(self.salary_of(emp))

	def test_joined_after_the_month_is_skipped(self):
		emp = self.make_data()
		frappe.db.set_value("Employee", emp, "date_of_joining", "2099-07-01")
		self.assertIsNone(self.salary_of(emp))

	def test_inactive_employee_is_skipped(self):
		emp = self.make_data()
		frappe.db.set_value("Employee", emp, "status", "Inactive")
		self.assertIsNone(self.salary_of(emp))

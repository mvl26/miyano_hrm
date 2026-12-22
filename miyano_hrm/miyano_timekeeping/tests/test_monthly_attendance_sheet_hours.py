# Copyright (c) 2026, Miyano Việt Nam.
"""Cột giờ làm của report chuẩn `Monthly Attendance Sheet` (`hrms`) — phần fork `0c2e5de` thêm.

Fork sửa thẳng report chuẩn (`monthly_attendance_sheet.py` 105 dòng, `.js` 7 dòng): bộ lọc "Working Hours By"
(Tháng / Tuần), cột tổng giờ làm net (từng tuần nếu chọn Tuần), giờ định mức theo ca + lịch làm việc, chênh
lệch, trên mọi dòng nhân viên (xem chi tiết lẫn tổng hợp). Ở `miyano_hrm`, file của report chuẩn giữ nguyên:

- `core_patches`: `monthly_attendance_sheet_get_columns` nối cột, `monthly_attendance_sheet_execute` gắn giá
  trị — cả hai gọi `miyano_timekeeping/monthly_attendance_sheet_hours.py`;
- `public/js/monthly_attendance_sheet.js` (`app_include_js`) chèn bộ lọc vào script của report.

Chuyển 4 test fork thêm vào `test_monthly_attendance_sheet.py`, cùng `assert`. Khác fork: 15.64 bắt buộc
`filter_based_on`; dữ liệu ở tháng 3/2099 với nhân viên test tự dựng thay cho `setUp` của upstream (xoá Attendance
của CẢ site); lịch tuần mặc định T2-T6 dựng trong savepoint (định mức hỏi lịch tuần, `miyano2` chưa khai, N5).
Thêm: xem tổng hợp, nhóm theo phòng ban, chế độ "Date Range" của 15.64 (fork chưa có — xem
`monthly_attendance_sheet_hours`), bản vá đã áp, bộ lọc JS.
"""

import json
import os
import shutil
import subprocess
from datetime import date

import frappe
from frappe import _
from frappe.tests.utils import FrappeTestCase
from hrms.hr.doctype.attendance.attendance import mark_attendance
from hrms.hr.report.monthly_attendance_sheet import monthly_attendance_sheet as report

from miyano_hrm.miyano_timekeeping.work_schedule import standard_hours_between
from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.vn_test_utils import test_department, test_employee
from miyano_hrm.tests.work_calendar_fixture import MON_TO_FRI, set_company_weekdays

YEAR, MONTH = 2099, 3  # 1/3/2099 là Chủ nhật: tuần ISO đầu chỉ có một ngày


def execute(**filters):
	return report.execute(frappe._dict(filters))


class SheetHoursBase(PerTestRollback, FrappeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cls.employee = test_employee("mas_hours@codes.com")
		cls.company = frappe.db.get_value("Employee", cls.employee, "company")

	def setUp(self):
		set_company_weekdays(MON_TO_FRI)

	def present(self, day, in_hm, out_hm, shift=None, employee=None):
		d = date(YEAR, MONTH, day)
		name = mark_attendance(employee or self.employee, d, "Present", shift)
		frappe.db.set_value(
			"Attendance", name, {"in_time": f"{d} {in_hm}:00", "out_time": f"{d} {out_hm}:00"}
		)
		return name

	def month(self, **extra):
		return {"filter_based_on": "Month", "month": MONTH, "year": YEAR, "company": self.company, **extra}

	def rows(self, result, employee=None):
		return [r for r in result[1] if r.get("employee") == (employee or self.employee)]


class TestForkColumns(SheetHoursBase):
	"""Bốn test fork thêm vào `test_monthly_attendance_sheet.py`, cùng số liệu."""

	def test_total_working_hours_month_mode(self):
		self.present(2, "08:00", "17:30")  # 9.5 - 1.5 = 8.0
		self.present(3, "08:00", "16:00")  # 8.0 - 1.5 = 6.5

		(row,) = self.rows(execute(**self.month(working_hours_period="Month")))
		self.assertEqual(row["total_working_hours"], 14.5)

	def test_standard_and_variance_columns(self):
		self.present(2, "08:00", "17:30")  # net 8.0

		result = execute(**self.month(working_hours_period="Month"))
		fieldnames = [c["fieldname"] for c in result[0]]
		self.assertIn("standard_hours", fieldnames)
		self.assertIn("variance", fieldnames)

		(row,) = self.rows(result)
		self.assertGreater(row["standard_hours"], 0)
		self.assertEqual(row["variance"], round(row["total_working_hours"] - row["standard_hours"], 2))

	def test_multi_shift_detailed_consistent_variance(self):
		from hrms.hr.doctype.shift_type.test_shift_type import setup_shift_type

		for shift in ("Day Shift", "Night Shift"):
			if not frappe.db.exists("Shift Type", shift):
				setup_shift_type(shift_type=shift)
		self.present(2, "08:00", "17:30", shift="Day Shift")  # 8.0
		self.present(3, "08:00", "16:00", shift="Night Shift")  # 6.5

		rows = self.rows(execute(**self.month(working_hours_period="Month")))
		# 2 dòng (2 shift); mỗi dòng phải là TỔNG của nhân sự (14.5), variance nhất quán với total của dòng
		self.assertGreaterEqual(len(rows), 2)
		for r in rows:
			self.assertEqual(r["total_working_hours"], 14.5)
			self.assertEqual(r["variance"], round(14.5 - r["standard_hours"], 2))

	def test_working_hours_week_mode_columns(self):
		self.present(2, "08:00", "17:30")

		result = execute(**self.month(working_hours_period="Week"))
		fieldnames = [c["fieldname"] for c in result[0]]
		self.assertIn("total_working_hours", fieldnames)
		self.assertTrue(any(fn.startswith("week_") for fn in fieldnames))

		(row,) = self.rows(result)
		week_total = sum(v for k, v in row.items() if k.startswith("week_"))
		self.assertEqual(round(week_total, 2), row["total_working_hours"])


class TestColumnsAndValues(SheetHoursBase):
	def test_month_mode_columns_follow_the_fork_order_and_labels(self):
		self.present(2, "08:00", "17:30")
		columns = execute(**self.month())[0]
		tail = [(c["fieldname"], c["label"], c["fieldtype"]) for c in columns[-3:]]
		self.assertEqual(
			tail,
			[
				("total_working_hours", _("Total Working Hours"), "Float"),
				("standard_hours", _("Standard Hours"), "Float"),
				("variance", _("Variance"), "Float"),
			],
		)

	def test_week_mode_splits_the_month_into_iso_weeks(self):
		self.present(2, "08:00", "17:30")  # tuần 2 (T2 2/3)
		self.present(9, "08:00", "16:00")  # tuần 3 (T2 9/3)

		result = execute(**self.month(working_hours_period="Week"))
		labels = {c["fieldname"]: c["label"] for c in result[0]}
		# 1/3 (CN) | 2-8 | 9-15 | 16-22 | 23-29 | 30-31
		self.assertEqual([f for f in labels if f.startswith("week_")], [f"week_{i}" for i in range(1, 7)])
		self.assertEqual(labels["week_1"], _("Week {0}").format(1))
		self.assertEqual(labels["total_working_hours"], _("Total (Month)"))

		(row,) = self.rows(result)
		self.assertEqual((row["week_1"], row["week_2"], row["week_3"], row["week_4"]), (0.0, 8.0, 6.5, 0.0))
		self.assertEqual(row["total_working_hours"], 14.5)

	def test_standard_hours_come_from_the_work_schedule(self):
		self.present(2, "08:00", "17:30")
		(row,) = self.rows(execute(**self.month()))
		expected = standard_hours_between(self.employee, date(YEAR, MONTH, 1), date(YEAR, MONTH, 31))
		self.assertEqual(row["standard_hours"], expected)
		self.assertEqual(row["variance"], round(8.0 - expected, 2))

	def test_leave_and_absent_days_add_no_hours(self):
		self.present(2, "08:00", "17:30")
		mark_attendance(self.employee, date(YEAR, MONTH, 3), "Absent")
		(row,) = self.rows(execute(**self.month()))
		self.assertEqual(row["total_working_hours"], 8.0)

	def test_summarized_view_rows_carry_the_hours_too(self):
		self.present(2, "08:00", "17:30")
		self.present(3, "08:00", "16:00")

		result = execute(**self.month(summarized_view=1, working_hours_period="Week"))
		(row,) = self.rows(result)
		self.assertEqual(row["total_working_hours"], 14.5)
		self.assertEqual(row["week_2"], 14.5)
		self.assertEqual(row["week_1"], 0.0)
		self.assertEqual(row["variance"], round(14.5 - row["standard_hours"], 2))

	def test_group_header_rows_stay_plain(self):
		"""Xem theo nhóm: dòng tiêu đề nhóm không phải dòng nhân viên, không mang giờ (như fork)."""
		department = test_department("ZZ Giờ làm (test)", self.company)
		frappe.db.set_value("Employee", self.employee, "department", department)
		self.present(2, "08:00", "17:30")

		result = execute(**self.month(group_by="Department"))
		header = next(r for r in result[1] if r.get("department") == department and not r.get("employee"))
		self.assertNotIn("total_working_hours", header)
		(row,) = self.rows(result)
		self.assertEqual(row["total_working_hours"], 8.0)


class TestDateRangeMode(SheetHoursBase):
	"""15.64 thêm chế độ "Date Range" (tối đa 90 ngày) mà fork chưa có. Giờ làm và định mức tính trên đúng
	khoảng ngày đó; chọn Tuần thì chia theo tuần ISO (T2-CN) trong khoảng, như tháng."""

	def date_range(self, start, end, **extra):
		return {
			"filter_based_on": "Date Range",
			"start_date": start,
			"end_date": end,
			"company": self.company,
			**extra,
		}

	def test_hours_and_standard_cover_only_the_range(self):
		self.present(2, "08:00", "17:30")  # trong khoảng
		self.present(9, "08:00", "16:00")  # ngoài khoảng

		(row,) = self.rows(execute(**self.date_range("2099-03-02", "2099-03-06")))
		self.assertEqual(row["total_working_hours"], 8.0)
		self.assertEqual(
			row["standard_hours"], standard_hours_between(self.employee, date(2099, 3, 2), date(2099, 3, 6))
		)

	def test_week_mode_buckets_the_range_by_iso_week(self):
		self.present(2, "08:00", "17:30")
		self.present(9, "08:00", "16:00")

		result = execute(**self.date_range("2099-03-06", "2099-03-10", working_hours_period="Week"))
		labels = {c["fieldname"]: c["label"] for c in result[0]}
		# 6-8 (T6-CN) | 9-10 (T2-T3)
		self.assertEqual([f for f in labels if f.startswith("week_")], ["week_1", "week_2"])
		self.assertEqual(labels["total_working_hours"], _("Total Working Hours"))
		(row,) = self.rows(result)
		self.assertEqual((row["week_1"], row["week_2"], row["total_working_hours"]), (0.0, 6.5, 6.5))


class TestPatchedReport(FrappeTestCase):
	def test_both_report_functions_are_patched(self):
		from miyano_hrm import core_patches

		core_patches.apply()
		self.assertEqual(report.get_columns._miyano_core_patch, "monthly_attendance_sheet_get_columns")
		self.assertEqual(report.execute._miyano_core_patch, "monthly_attendance_sheet_execute")


class TestWorkingHoursFilter(FrappeTestCase):
	"""Bộ lọc "Working Hours By" — fork thêm vào cuối danh sách bộ lọc của `monthly_attendance_sheet.js`."""

	SCRIPT = "public/js/monthly_attendance_sheet.js"

	def test_the_script_is_loaded_on_every_desk_page(self):
		self.assertIn(
			f"/assets/miyano_hrm/js/{os.path.basename(self.SCRIPT)}", frappe.get_hooks("app_include_js")
		)
		self.assertTrue(os.path.exists(frappe.get_app_path("miyano_hrm", *self.SCRIPT.split("/"))))

	def run_in_node(self, steps: str) -> dict:
		"""Chạy script của app rồi script gốc của report trong node, với `frappe` giả tối thiểu."""
		node = shutil.which("node")
		self.assertTrue(node, "cần node (bench nào cũng có) để chạy script Desk")
		ours = frappe.get_app_path("miyano_hrm", *self.SCRIPT.split("/"))
		program = f"""
const vm = require("vm"), fs = require("fs");
const ctx = {{}};
vm.createContext(ctx);
vm.runInContext(`
	var __ = (s) => s;
	var frappe = {{
		provide(ns) {{ let o = globalThis; for (const p of ns.split(".")) o = o[p] = o[p] || {{}}; }},
		datetime: {{ get_today: () => "2099-03-15", str_to_obj: (s) => new Date(s) }},
		defaults: {{ get_user_default: () => null }},
	}};
`, ctx);
const run = (file) => vm.runInContext(fs.readFileSync(file, "utf8"), ctx);
const report = () => vm.runInContext('frappe.query_reports["Monthly Attendance Sheet"]', ctx);
run({json.dumps(ours)});
{steps}
"""
		out = subprocess.run([node, "-e", program], capture_output=True, text=True, timeout=60)
		self.assertEqual(out.returncode, 0, out.stderr)
		return json.loads(out.stdout)

	def test_the_filter_lands_last_when_the_report_script_loads(self):
		got = self.run_in_node(
			f"""
run({json.dumps(frappe.get_app_path("hrms", "hr", "report", "monthly_attendance_sheet", "monthly_attendance_sheet.js"))});
console.log(JSON.stringify(report().filters));
"""
		)
		self.assertEqual(
			got[-1],
			{
				"fieldname": "working_hours_period",
				"label": "Working Hours By",
				"fieldtype": "Select",
				"options": ["Month", "Week"],
				"default": "Month",
			},
		)
		# bộ lọc gốc của 15.64 còn nguyên, đúng thứ tự
		self.assertEqual(got[0]["fieldname"], "filter_based_on")
		self.assertEqual([f["fieldname"] for f in got].count("working_hours_period"), 1)

	def test_desk_storing_the_settings_again_adds_no_second_filter(self):
		"""Desk gán lại `frappe.query_reports[tên]` sau khi eval script, và eval lại khi mở lại report."""
		upstream = json.dumps(
			frappe.get_app_path(
				"hrms", "hr", "report", "monthly_attendance_sheet", "monthly_attendance_sheet.js"
			)
		)
		got = self.run_in_node(
			f"""
run({upstream});
vm.runInContext('frappe.query_reports["Monthly Attendance Sheet"] = frappe.query_reports["Monthly Attendance Sheet"]', ctx);
run({upstream});
console.log(JSON.stringify(report().filters.map((f) => f.fieldname)));
"""
		)
		self.assertEqual(got.count("working_hours_period"), 1)
		self.assertEqual(got[-1], "working_hours_period")

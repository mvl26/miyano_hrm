# Copyright (c) 2026, Miyano Việt Nam.
"""API `mg_lich_thang` ("Lịch tháng dạng lưới") phải trả về GIỐNG HỆT Server Script API "Lịch tháng - dữ liệu theo
người" của production, với từng loại người xem (lãnh đạo, trưởng bộ phận, nhân viên, người đã nghỉ, người không có hồ
sơ) và từng phạm vi.

Chuyển từ `miyano_erp/miyano_hr/tests/test_lich_thang.py` (Task 16). Khác bản gốc:

- bản gốc chạy chính script của production trong sandbox rồi so với hàm. `miyano_hrm` không giữ nội dung script
  (CLAUDE.md), nên kết quả của script gốc trên đúng 37 tổ hợp dưới đây được chụp một lần (10/12/2026, site `miyano2`,
  bộ chạy sandbox của `miyano_erp`) vào `lich_thang_expected.json`; test so hàm với bản chụp đó. Đổi kịch bản thì phải
  chụp lại từ script gốc;
- kết quả được chuẩn hoá trước khi so: mã nhân viên, phòng ban, người dùng, tên Task đổi thành khoá của kịch bản; bỏ tên
  ToDo / đơn nghỉ / phân ca (mã băm ngẫu nhiên); danh sách mà truy vấn không `order_by` thì xếp lại;
- trên site chỉ còn dữ liệu của kịch bản: mọi nhân viên khác đặt Đã nghỉ (như bản gốc), việc cần làm, Task, đơn nghỉ,
  lượt chấm, phân ca trong khoảng ngày bị xoá trong giao dịch (rollback cuối lớp, commit bị chặn cả lớp);
- Task của kịch bản có mô tả: ở Miyano `Task.description` bắt buộc (bản gốc vỡ ở `setUpClass` trên `miyano2` vì thiếu);
- phòng "Ban lãnh đạo" theo công ty mặc định của site; `LEADER_DEPT` được đặt theo đúng phòng đó trong test;
- trường "Trưởng bộ phận" (`Department.custom_truong_bo_phan`) còn do `miyano_erp` tạo (chờ bản xuất 04/12): site
  không có trường (CI chỉ cài `miyano_hrm`) thì cả lớp bỏ qua, có ghi lý do.
"""

import json
import os
from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.miyano_hrm import lich_thang
from miyano_hrm.miyano_hrm.tests.people import make_person, make_user, suspend_commit_for_class
from miyano_hrm.tests.vn_test_utils import call_endpoint, default_company

EXPECTED_FILE = os.path.join(os.path.dirname(__file__), "lich_thang_expected.json")
START, END = "2026-12-01", "2026-12-31"
USER_KEYS = ("sep", "truong", "kho1", "kd1", "nghi", "ngoai")


def insert_raw(doctype, **values):
	"""Ghi thẳng một dòng (không qua kiểm tra của HRMS): test chỉ đo phần đọc dữ liệu."""
	doc = frappe.get_doc({"doctype": doctype, **values})
	doc.name = values.get("name") or frappe.generate_hash(length=10)
	doc.db_insert()
	return doc.name


def clear_window():
	"""Dữ liệu có sẵn trên site trong khoảng ngày: lãnh đạo xem "all" thấy mọi thứ, nên phải gỡ khỏi kịch bản."""
	frappe.db.sql("update `tabEmployee` set status = 'Left'")
	frappe.db.delete("ToDo", {"date": ["between", [START, "2027-01-31"]]})
	frappe.db.delete("Task", {"exp_end_date": ["between", [START, "2027-01-31"]]})
	frappe.db.delete("Task", {"exp_start_date": ["between", [START, "2027-01-31"]]})
	frappe.db.delete("Leave Application", {"from_date": ["<=", "2027-01-31"], "to_date": [">=", START]})
	frappe.db.delete("Employee Checkin", {"time": ["between", [START + " 00:00:00", "2027-01-31 23:59:59"]]})
	frappe.db.delete("Shift Assignment", {"start_date": ["between", [START, "2027-01-31"]]})
	frappe.db.delete("Shift Assignment", {"end_date": ["between", [START, "2027-01-31"]]})


def build_scenario() -> frappe._dict:
	"""Kịch bản của bản gốc. Trả các khoá để chuẩn hoá kết quả."""
	clear_window()
	company = default_company()
	depts = {}
	for key, name in (("bld", "Ban lãnh đạo"), ("kho", "LT Kho"), ("kd", "LT Kinh doanh")):
		depts[key] = frappe.db.get_value("Department", {"department_name": name, "company": company})
		if not depts[key]:
			depts[key] = (
				frappe.get_doc({"doctype": "Department", "department_name": name, "company": company})
				.insert()
				.name
			)
	users = {k: make_user(f"lt.{k}@example.com", "LT " + k) for k in USER_KEYS}
	people = {
		"sep": make_person("LT Sếp", users["sep"], depts["bld"]),
		# Trưởng kho thuộc bộ phận khác với bộ phận mình phụ trách: vẫn phải thấy lịch của mình.
		"truong": make_person("LT Trưởng kho", users["truong"], depts["kd"]),
		"kho1": make_person("LT Thủ kho", users["kho1"], depts["kho"]),
		"kd1": make_person("LT Bán hàng", users["kd1"], depts["kd"]),
		"nghi": make_person("LT Đã nghỉ", users["nghi"], depts["kho"], status="Left"),
		"khong_tk": make_person("LT Không tài khoản", None, depts["kho"]),
	}
	frappe.db.set_value("Department", depts["kho"], "custom_truong_bo_phan", people["truong"])
	tasks = {}

	def task(subject, **values):
		tasks[subject] = (
			frappe.get_doc({"doctype": "Task", "subject": subject, "description": subject}).insert().name
		)
		if values:
			frappe.db.set_value("Task", tasks[subject], values)
		return tasks[subject]

	done = task("LT việc đã xong", status="Completed")
	open_ = task("LT việc đang mở")
	# Việc cần làm của từng người, có chứng từ gốc đã xong / chưa xong; đã đóng; đã huỷ; tháng sau; người ngoài.
	for who, date, status, ref_type, ref_name in (
		("kho1", "2026-12-05", "Open", "Task", done),
		("kho1", "2026-12-06", "Open", "Task", open_),
		("kd1", "2026-12-07", "Open", None, None),
		("truong", "2026-12-08", "Closed", None, None),
		("sep", "2026-12-09", "Cancelled", None, None),
		("kho1", "2027-01-05", "Open", None, None),
		("ngoai", "2026-12-10", "Open", None, None),
	):
		insert_raw(
			"ToDo",
			allocated_to=users[who],
			assigned_by=users["sep"],
			date=date,
			status=status,
			priority="Medium",
			description="LT " + who + " " + date,
			reference_type=ref_type,
			reference_name=ref_name,
		)
	# Task theo người được giao (`_assign`), trong và ngoài khoảng ngày.
	for subject, start, end, assigned, status in (
		("LT task kho", "2026-12-02", "2026-12-04", [users["kho1"]], "Open"),
		("LT task chung", "2026-11-28", "2026-12-03", [users["kd1"], users["ngoai"]], "Working"),
		("LT task không ai", "2026-12-10", "2026-12-12", [], "Open"),
		("LT task đã huỷ", "2026-12-10", "2026-12-12", [users["kho1"]], "Cancelled"),
		("LT task tháng sau", "2027-01-10", "2027-01-12", [users["kho1"]], "Open"),
	):
		task(subject, exp_start_date=start, exp_end_date=end, _assign=json.dumps(assigned), status=status)
	for who, from_date, to_date, docstatus in (
		("kho1", "2026-11-29", "2026-12-02", 1),
		("kd1", "2026-12-20", "2026-12-21", 0),
		("truong", "2026-12-24", "2026-12-24", 2),
		("kho1", "2027-01-02", "2027-01-03", 1),
	):
		insert_raw(
			"Leave Application",
			employee=people[who],
			employee_name="LT " + who,
			leave_type="Nghỉ phép",
			from_date=from_date,
			to_date=to_date,
			status="Approved",
			total_leave_days=1,
			docstatus=docstatus,
		)
	for who, time, log_type in (
		("kho1", "2026-12-01 07:58:00", "IN"),
		("kho1", "2026-12-01 17:31:00", "OUT"),
		("kd1", "2026-12-31 23:59:59", "IN"),
		("truong", "2026-11-30 23:59:59", "IN"),
	):
		insert_raw(
			"Employee Checkin", employee=people[who], employee_name="LT " + who, time=time, log_type=log_type
		)
	for who, start, end, docstatus in (
		("kho1", "2026-12-01", "2026-12-15", 1),
		("kd1", "2026-11-15", "2026-12-10", 1),
		("truong", "2026-12-05", None, 0),
	):
		insert_raw(
			"Shift Assignment",
			employee=people[who],
			employee_name="LT " + who,
			shift_type="Ca ngày",
			start_date=start,
			end_date=end,
			status="Active",
			docstatus=docstatus,
		)
	return frappe._dict(depts=depts, users=users, people=people, tasks=tasks)


def cases(scenario) -> list[tuple[str, dict]]:
	"""37 tổ hợp (người xem, tham số) của bản gốc."""
	users, people = scenario.users, scenario.people
	viewers = ("Administrator", *(users[k] for k in ("sep", "truong", "kho1", "kd1", "nghi", "ngoai")))
	result = [
		(viewer, dict(start=START, end=END, scope=scope))
		for viewer in viewers
		for scope in (None, "all", "me", people["kho1"], people["kd1"])
	]
	result.append((users["sep"], dict(start=START, end=None)))
	result.append((users["sep"], dict(start="2027-01-01", end="2027-01-31", scope="all")))
	return result


def scenario_keys(scenario) -> dict:
	"""Định danh sinh ra trên site (mã nhân viên, phòng, người dùng, tên Task) → khoá của kịch bản."""
	keys = {v: k for k, v in scenario.people.items()}
	keys.update({v: "dept:" + k for k, v in scenario.depts.items()})
	keys.update({v: "user:" + k for k, v in scenario.users.items()})
	keys.update({v: "task:" + k for k, v in scenario.tasks.items()})
	return keys


def normalize(result, scenario):
	"""Kết quả của API với định danh đổi thành khoá của kịch bản (so được giữa hai lần dựng)."""
	if "loi" in result:
		return result
	keys = scenario_keys(scenario)

	def key(value):
		return keys.get(value, value)

	def rows(name, drop=(), sort=False):
		out = [{k: key(v) for k, v in row.items() if k not in drop} for row in result[name]]
		return sorted(out, key=lambda r: json.dumps(r, sort_keys=True)) if sort else out

	tasks = rows("task")
	for row in tasks:
		row["_assign"] = [key(u) for u in json.loads(row["_assign"] or "[]")]
		# erpnext v16 đổi `exp_start_date`, `exp_end_date` của Task từ Date sang Datetime; bản chụp script gốc là
		# Date. Lưới lịch chỉ đọc 10 ký tự đầu (`parse` của khối HTML), nên so phần ngày.
		for field in ("exp_start_date", "exp_end_date"):
			if row.get(field) and str(row[field]).endswith(" 00:00:00"):
				row[field] = str(row[field])[:10]
	tasks.sort(key=lambda r: json.dumps(r, sort_keys=True))
	return {
		"role": result["role"],
		"me": key(result["me"]),
		"head_depts": sorted(key(d) for d in result["head_depts"]),
		"allowed": rows("allowed"),
		"names": {key(u): n for u, n in sorted(result["names"].items())},
		# ToDo, lượt chấm có `order_by` trong truy vấn: giữ thứ tự
		"todo": rows("todo", drop=("name",)),
		"task": tasks,
		"leave": rows("leave", drop=("name",), sort=True),
		"chk": rows("chk"),
		"shift": rows("shift", drop=("name",), sort=True),
	}


def call_as(function, user, **params):
	frappe.set_user(user)
	try:
		return json.loads(json.dumps(function(**params), default=str, ensure_ascii=False, sort_keys=True))
	except frappe.ValidationError as e:
		return {"loi": str(e)}
	finally:
		frappe.set_user("Administrator")


def run_cases(function, scenario) -> list:
	"""Gọi `function` (API của app, hoặc script gốc khi chụp) với mọi tổ hợp; kết quả đã chuẩn hoá."""
	keys = scenario_keys(scenario)
	return [
		{
			"viewer": keys.get(viewer, viewer),
			"params": {k: keys.get(v, v) for k, v in params.items()},
			"result": normalize(call_as(function, viewer, **params), scenario),
		}
		for viewer, params in cases(scenario)
	]


def load_expected() -> list:
	with open(EXPECTED_FILE, encoding="utf-8") as f:
		return json.load(f)


class TestLichThangConstants(FrappeTestCase):
	def test_leader_dept_literal(self):
		# test chính thay LEADER_DEPT bằng phòng của kịch bản, nên đổi chuỗi gốc sẽ không bị lộ ở đó
		self.assertEqual(lich_thang.LEADER_DEPT, "Ban lãnh đạo - M")


class TestLichThang(FrappeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		if not frappe.get_meta("Department").has_field("custom_truong_bo_phan"):
			raise cls.skipTest(
				cls,
				"site không có trường Department.custom_truong_bo_phan (Custom Field còn do `miyano_erp` tạo, "
				"chờ bản xuất 04/12)",
			)
		suspend_commit_for_class(cls)
		cls.scenario = build_scenario()
		leader = patch.object(lich_thang, "LEADER_DEPT", cls.scenario.depts["bld"])
		leader.start()
		cls.addClassCleanup(leader.stop)

	def test_every_viewer_and_scope_like_the_original_script(self):
		# Bản chụp là chữ của script gốc (tiếng Việt): chạy trong ngôn ngữ vi để so đúng chữ người dùng thấy.
		with patch.object(frappe.local, "lang", "vi"):
			got = run_cases(lich_thang.mg_lich_thang, self.scenario)
		expected = load_expected()
		self.assertEqual(len(got), 37)
		for g, e in zip(got, expected, strict=True):
			self.assertEqual(g, e, (e["viewer"], e["params"]))
		roles = {
			c["viewer"]: c["result"]["role"]
			for c in got
			if "loi" not in c["result"]
			and c["params"].get("scope") in (None, "all")
			and c["params"]["start"] == START
		}
		# Thiếu ngày kết thúc thì báo lỗi, như script gốc.
		self.assertIn("loi", got[-2]["result"])
		self.assertEqual(
			roles,
			{
				"Administrator": "leader",
				"user:sep": "leader",
				"user:truong": "head",
				"user:kho1": "staff",
				"user:kd1": "staff",
				"user:nghi": "staff",
				"user:ngoai": "staff",
			},
		)

	def test_old_bare_name_still_answers(self):
		"""Khối HTML "Lịch tháng dạng lưới" gọi `/api/method/mg_lich_thang` (tên trần của Server Script cũ)."""
		self.assertEqual(
			frappe.get_hooks("override_whitelisted_methods")["mg_lich_thang"],
			["miyano_hrm.miyano_hrm.lich_thang.mg_lich_thang"],
		)
		method = frappe.get_attr(frappe.override_whitelisted_method("mg_lich_thang"))
		self.assertIs(method, lich_thang.mg_lich_thang)
		self.assertIn(method, frappe.whitelisted)
		self.assertNotIn(method, frappe.guest_methods)
		answer = call_endpoint("mg_lich_thang", start=START, end=END, scope="me")
		self.assertEqual(answer["role"], "leader")  # Administrator

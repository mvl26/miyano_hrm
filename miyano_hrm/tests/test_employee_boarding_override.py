# Copyright (c) 2026, Miyano Việt Nam.
"""Onboarding / Separation của Miyano (`overrides/employee_boarding.py`, Task 15).

Fork `0c2e5de` sửa `EmployeeBoardingController` (upstream 15.64 không đổi file đó so với 15.51):

- ngày của task đẩy sang ngày LÀM VIỆC kế tiếp theo lịch tuần, không rơi vào thứ Bảy, Chủ nhật dù Holiday List đã
  tách khỏi cuối tuần (spec mục 5.8);
- `Task.description` bắt buộc ở Miyano, hoạt động bỏ trống mô tả vẫn tạo được task (lấy tên hoạt động).
"""

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import add_days, getdate
from hrms.controllers.employee_boarding_controller import EmployeeBoardingController

from miyano_hrm import core_patches
from miyano_hrm.overrides.employee_boarding import MiyanoEmployeeOnboarding, MiyanoEmployeeSeparation
from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.work_calendar_fixture import build_scenario

# Tuần 07-14/06/2027 của bộ dựng cảnh (ca hành chính T2-T6; ca sáu ngày có T7).
THURSDAY, FRIDAY, SATURDAY, SUNDAY, MONDAY = (
	getdate(d) for d in ("2027-06-10", "2027-06-11", "2027-06-12", "2027-06-13", "2027-06-14")
)

# sha256 trên `hrms` 16.60.3 (nhánh fix/loi-v16) của phương thức gốc mà lớp con ghi đè hoặc bọc. v16 viết lại truy vấn
# vai trò của `create_task_and_notify_user` bằng query builder; lớp con gọi `super()` nên không phải gộp.
UPSTREAM_METHODS = {
	"update_if_holiday": "28e71b5b055aa92ea52e7f05d0c23be33abda48836eb6c259b3aadedd34ddc35",
	"create_task_and_notify_user": "4edfaf090f39e2c57e5c43361baa4071af7f05659721ed13b992404b8b446301",
}

OVERRIDES = {
	"Employee Onboarding": ("miyano_hrm.overrides.employee_boarding.MiyanoEmployeeOnboarding"),
	"Employee Separation": ("miyano_hrm.overrides.employee_boarding.MiyanoEmployeeSeparation"),
}


class TestBoardingHooks(FrappeTestCase):
	def test_hooks_point_at_the_miyano_classes(self):
		hooks = frappe.get_hooks("override_doctype_class", app_name="miyano_hrm")
		for doctype, path in OVERRIDES.items():
			self.assertEqual(hooks.get(doctype), [path])
			self.assertEqual(frappe.get_hooks("override_doctype_class").get(doctype), [path])
		self.assertIsInstance(frappe.get_doc({"doctype": "Employee Onboarding"}), MiyanoEmployeeOnboarding)
		self.assertIsInstance(frappe.get_doc({"doctype": "Employee Separation"}), MiyanoEmployeeSeparation)

	def test_upstream_methods_the_override_builds_on_are_unchanged(self):
		for name, sha in UPSTREAM_METHODS.items():
			self.assertEqual(core_patches.source_hash(vars(EmployeeBoardingController)[name]), sha, name)

	def test_no_helper_name_starts_with_an_underscore(self):
		for cls in (MiyanoEmployeeOnboarding, MiyanoEmployeeSeparation):
			# chỉ xét phương thức: frappe v16 tự gắn cờ `_computed_ct_props_updated` lên lớp Document
			own = [
				n
				for n, v in vars(cls).items()
				if n.startswith("_") and not n.startswith("__") and (callable(v) or isinstance(v, property))
			]
			self.assertEqual(own, [])


class TestTaskDatesFollowTheWorkWeek(PerTestRollback, FrappeTestCase):
	def setUp(self):
		self.scenario = build_scenario()
		self.office = self.scenario.employees["A"]  # ca hành chính T2-T6
		self.six_day = self.scenario.employees["B"]  # ca sáu ngày, có thứ Bảy

	def separation(self, employee, **values):
		return frappe.get_doc(
			{
				"doctype": "Employee Separation",
				"employee": employee,
				"company": self.scenario.company,
				**values,
			}
		)

	def test_a_working_day_is_kept(self):
		doc = self.separation(self.office)
		self.assertEqual(doc.update_if_holiday(FRIDAY, self.scenario.holiday_list), FRIDAY)

	def test_a_task_never_lands_on_the_weekend(self):
		# Holiday List của kịch bản chỉ có ngày lễ, không có T7/CN: upstream sẽ để task rơi vào thứ Bảy.
		doc = self.separation(self.office)
		self.assertEqual(doc.update_if_holiday(SATURDAY, self.scenario.holiday_list), MONDAY)
		self.assertEqual(doc.update_if_holiday(SUNDAY, self.scenario.holiday_list), MONDAY)

	def test_a_six_day_shift_keeps_saturday(self):
		doc = self.separation(self.six_day)
		self.assertEqual(doc.update_if_holiday(SATURDAY, self.scenario.holiday_list), SATURDAY)
		self.assertEqual(doc.update_if_holiday(SUNDAY, self.scenario.holiday_list), add_days(SUNDAY, 1))

	def test_a_public_holiday_is_skipped(self):
		holiday = getdate(self.scenario.company_holiday)
		doc = self.separation(self.office)
		moved = doc.update_if_holiday(holiday, self.scenario.holiday_list)
		self.assertGreater(moved, holiday)
		self.assertTrue(
			frappe.get_attr("miyano_hrm.miyano_timekeeping.work_schedule.is_working_day")(self.office, moved)
		)

	def test_task_dates_go_through_the_same_rule(self):
		doc = self.separation(self.office, boarding_begins_on=THURSDAY)
		activity = frappe._dict(
			begin_on=2, duration=1
		)  # T7 -> T2; T2 -> T2 (CN là hết 1 ngày, T2 là ngày làm)
		start, end = doc.get_task_dates(activity, self.scenario.holiday_list)
		self.assertEqual(start, MONDAY)
		self.assertEqual(end, MONDAY)

	def test_onboarding_without_an_employee_falls_back_to_the_holiday_list(self):
		holiday = getdate(self.scenario.company_holiday)
		doc = frappe.get_doc({"doctype": "Employee Onboarding", "holiday_list": self.scenario.holiday_list})
		self.assertFalse(doc.get("employee"))
		moved = doc.update_if_holiday(holiday, self.scenario.holiday_list)
		self.assertGreater(moved, holiday)
		# không có lịch tuần để hỏi: thứ Bảy không phải ngày nghỉ của Holiday List nên giữ nguyên
		self.assertEqual(doc.update_if_holiday(SATURDAY, self.scenario.holiday_list), SATURDAY)


class TestActivityWithoutDescription(PerTestRollback, FrappeTestCase):
	def setUp(self):
		self.scenario = build_scenario()
		self.employee = self.scenario.employees["A"]

	def submit_separation(self, activities):
		doc = frappe.get_doc(
			{
				"doctype": "Employee Separation",
				"employee": self.employee,
				"company": self.scenario.company,
				"boarding_begins_on": MONDAY,
				"resignation_letter_date": MONDAY,
				"activities": activities,
			}
		)
		doc.insert(ignore_permissions=True)
		doc.submit()
		doc.reload()
		return doc

	def test_an_activity_without_a_description_still_creates_its_task(self):
		doc = self.submit_separation(
			[
				{"activity_name": "Ban giao thiet bi", "begin_on": 0, "duration": 1},
				{
					"activity_name": "Chot cong no",
					"description": "Doi chieu so du",
					"begin_on": 0,
					"duration": 1,
				},
			]
		)
		tasks = {
			row.activity_name: frappe.db.get_value("Task", row.task, ["description", "subject"], as_dict=True)
			for row in doc.activities
		}
		self.assertEqual(tasks["Ban giao thiet bi"].description, "Ban giao thiet bi")
		self.assertEqual(tasks["Chot cong no"].description, "Doi chieu so du")

	def test_the_stand_in_description_is_not_written_back_to_the_activity(self):
		doc = self.submit_separation([{"activity_name": "Ban giao thiet bi", "begin_on": 0, "duration": 1}])
		self.assertFalse(
			frappe.db.get_value("Employee Boarding Activity", doc.activities[0].name, "description")
		)
		self.assertFalse(doc.activities[0].description)

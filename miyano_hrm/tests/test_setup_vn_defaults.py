# Copyright (c) 2026, Miyano Việt Nam.
"""Cấu hình nền chuyển từ fork `hrms` (`hrms/tests/test_setup_vn_defaults.py`), Task 5.

Phần còn lại của test fork đi cùng task sở hữu DocType của nó:
- Workflow Công tác và role `COO` (Q4: không tạo Workflow): Task 12.
- Gieo Loại nghỉ + Mã công (`TestSeedNeverOverwritesHrChoices`) và cảnh báo loại nghỉ chưa gắn mã: Task 7.

Cảnh báo ca chưa khai lịch tuần (`warn_shifts_without_working_days`) đến ở Task 6, cùng `work_schedule`.
"""

import json
import os

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm import hooks
from miyano_hrm.miyano_hrm.setup_vn_defaults import (
	FIXTURE_CUSTOM_FIELDS,
	FIXTURE_PROPERTY_SETTERS,
	check_fixture_master_data,
	ensure_defaults,
	fixture_names,
	warn_shifts_without_working_days,
)
from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.work_calendar_fixture import MON_TO_FRI, ensure_shift, set_company_weekdays

ENSURE_DEFAULTS = "miyano_hrm.miyano_hrm.setup_vn_defaults.ensure_defaults"


def name_filters():
	"""{doctype: danh sách `name in [...]`} của từng mục fixtures có lọc theo tên."""
	out = {}
	for entry in hooks.fixtures:
		if not isinstance(entry, dict):
			continue
		name_filter = (entry.get("filters") or {}).get("name")
		if isinstance(name_filter, list | tuple) and name_filter and name_filter[0] == "in":
			out[entry["dt"]] = list(name_filter[1])
	return out


class TestSetupVnDefaults(PerTestRollback, FrappeTestCase):
	def test_ensure_defaults_wired_to_install_and_migrate(self):
		self.assertIn(ENSURE_DEFAULTS, frappe.get_hooks("after_install", app_name="miyano_hrm"))
		self.assertIn(ENSURE_DEFAULTS, frappe.get_hooks("after_migrate", app_name="miyano_hrm"))

	def test_ensure_defaults_is_idempotent(self):
		first = ensure_defaults()
		second = ensure_defaults()  # không lỗi, không nhân đôi
		self.assertEqual(first, second)

	def test_fixture_master_data_present(self):
		# Fixtures của app đã đồng bộ lên site ở lần migrate → không thiếu gì
		self.assertEqual(check_fixture_master_data(), {})

	def test_ensure_defaults_is_payroll_neutral(self):
		doctypes = ("Attendance", "Salary Slip", "Employee Checkin")
		before = {dt: frappe.db.count(dt) for dt in doctypes}
		ensure_defaults()
		self.assertEqual({dt: frappe.db.count(dt) for dt in doctypes}, before)

	def test_ensure_defaults_writes_no_permissions_or_workflows(self):
		"""RBAC của `miyano_erp` là chủ duy nhất của Workflow, Custom DocPerm, Custom Role (spec 5.1, Q4)."""
		doctypes = ("Workflow", "Custom DocPerm", "Custom Role")
		before = {dt: frappe.db.count(dt) for dt in doctypes}
		ensure_defaults()
		self.assertEqual({dt: frappe.db.count(dt) for dt in doctypes}, before)

	def test_hooks_fixture_filters_match_fixture_files(self):
		# Bộ lọc `name in [...]` phải khớp đúng bản ghi trong file JSON, nếu không
		# `bench export-fixtures` sẽ lặng lẽ bỏ các bản ghi thiếu trong bộ lọc.
		filters = name_filters()
		self.assertTrue(filters, "hooks.py chưa có fixtures lọc theo tên")
		for doctype, names in filters.items():
			self.assertEqual(
				set(names),
				set(fixture_names(frappe.scrub(doctype))),
				f"bộ lọc fixtures của {doctype} trong hooks.py lệch file fixtures",
			)

	def test_fixture_constants_are_the_hook_filters(self):
		"""Hằng trong `setup_vn_defaults` là nguồn duy nhất của bộ lọc fixtures của fork."""
		filters = name_filters()
		self.assertEqual(filters.get("Custom Field"), FIXTURE_CUSTOM_FIELDS)
		self.assertEqual(filters.get("Property Setter"), FIXTURE_PROPERTY_SETTERS)
		self.assertEqual(len(set(FIXTURE_CUSTOM_FIELDS)), len(FIXTURE_CUSTOM_FIELDS))
		self.assertEqual(len(set(FIXTURE_PROPERTY_SETTERS)), len(FIXTURE_PROPERTY_SETTERS))


class TestSeedDataIsNotFixture(FrappeTestCase):
	"""Mã công + Loại nghỉ là dữ liệu GIEO MỘT LẦN, không phải fixture (sự cố 2026-10-29 của fork).

	`sync_fixtures` nạp mọi JSON trong `fixtures/` theo kiểu xoá-rồi-chèn, nên nếu hai file này nằm
	đó thì mỗi lần migrate sẽ ghi đè lựa chọn của HR. Hàm gieo (`seed_master_data`) đi cùng DocType
	Attendance Code ở Task 7; Task 5 chỉ chép dữ liệu."""

	def test_codes_and_leave_types_are_not_fixtures(self):
		declared = {e if isinstance(e, str) else e["dt"] for e in hooks.fixtures}
		self.assertNotIn("Attendance Code", declared)
		self.assertNotIn("Leave Type", declared)
		fixture_dir = frappe.get_app_path("miyano_hrm", "fixtures")
		self.assertNotIn("attendance_code.json", os.listdir(fixture_dir))
		self.assertNotIn("leave_type.json", os.listdir(fixture_dir))

	def test_seed_files_ship_with_the_app(self):
		def load(name):
			path = frappe.get_app_path("miyano_hrm", "miyano_hrm", "seed_data", f"{name}.json")
			with open(path, encoding="utf-8") as f:
				return [record for record in json.load(f) if record.get("name")]

		leave_types = {record["name"] for record in load("leave_type")}
		codes = load("attendance_code")
		self.assertEqual(len(leave_types), 10)
		self.assertEqual(len(codes), 17)
		# mã công trỏ tới loại nghỉ: mọi loại nghỉ được trỏ phải có trong bộ gieo
		self.assertLessEqual({c["leave_type"] for c in codes if c.get("leave_type")}, leave_types)


class TestShiftsWithoutWorkingDays(PerTestRollback, FrappeTestCase):
	"""Ca bật chấm công tự động mà chưa khai lịch tuần, trong khi công ty cũng chưa có lịch mặc định.

	Chuyển từ `hrms/setup_vn_defaults.py::warn_shifts_without_working_days` của fork (Task 6). Chỉ CẢNH
	BÁO, không tự vá: lịch tuần là mẫu số của phiếu lương, đoán hộ một giá trị là thay đổi im lặng."""

	def setUp(self):
		set_company_weekdays([])
		self.shift = ensure_shift("_Test VN Ca chua khai lich tuan", [])
		frappe.db.set_value("Shift Type", self.shift, "enable_auto_attendance", 1)

	def test_reports_an_auto_attendance_shift_without_a_schedule(self):
		self.assertIn(self.shift, warn_shifts_without_working_days())
		self.assertIn(self.shift, ensure_defaults()["shifts_without_working_days"])

	def test_company_default_schedule_covers_every_shift(self):
		set_company_weekdays(MON_TO_FRI)
		self.assertEqual(warn_shifts_without_working_days(), [])

	def test_shift_without_auto_attendance_is_not_reported(self):
		frappe.db.set_value("Shift Type", self.shift, "enable_auto_attendance", 0)
		self.assertNotIn(self.shift, warn_shifts_without_working_days())

	def test_warning_does_not_fill_in_a_schedule(self):
		warn_shifts_without_working_days()
		ensure_defaults()
		self.assertFalse(
			frappe.db.exists(
				"Assignment Rule Day", {"parent": self.shift, "parentfield": "custom_working_days"}
			)
		)
		self.assertFalse(
			frappe.db.exists(
				"Assignment Rule Day",
				{"parent": "Work Calendar Settings", "parentfield": "default_working_days"},
			)
		)

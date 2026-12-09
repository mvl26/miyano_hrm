# Copyright (c) 2026, Miyano Việt Nam.
"""Cấu hình nền chuyển từ fork `hrms` (`hrms/tests/test_setup_vn_defaults.py`), Task 5.

Task 12: hai test Workflow/role của fork (tạo "Cong Tac Approval" và role `COO`) viết lại theo Q4: `ensure_defaults`
không tạo Workflow, chỉ tạo role `COO`, Workflow State, Workflow Action Master còn thiếu cho Business Trip.

Cảnh báo ca chưa khai lịch tuần (`warn_shifts_without_working_days`) đến ở Task 6, cùng `work_schedule`.
Gieo Loại nghỉ + Mã công (`TestSeedNeverOverwritesHrChoices`) và cảnh báo loại nghỉ chưa gắn mã
(`test_reports_leave_types_without_any_attendance_code`) đến ở Task 7, cùng DocType Attendance Code.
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
	leave_types_without_code,
	seed_master_data,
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

	def test_reports_leave_types_without_any_attendance_code(self):
		"""Loại nghỉ chưa gắn mã phải lộ ra lúc migrate, không đợi tới lúc in bảng công."""
		# Không đòi cả site sạch: site CI có sẵn loại nghỉ upstream (Casual Leave…) chưa gắn mã.
		self.assertNotIn("Nghỉ thử chưa gắn mã", leave_types_without_code())

		frappe.get_doc(
			{"doctype": "Leave Type", "leave_type_name": "Nghỉ thử chưa gắn mã", "is_lwp": 0}
		).insert(ignore_permissions=True)

		self.assertIn("Nghỉ thử chưa gắn mã", leave_types_without_code())
		self.assertIn("Nghỉ thử chưa gắn mã", ensure_defaults()["leave_types_without_code"])

	def test_ensure_defaults_seeds_master_data(self):
		"""`ensure_defaults` gieo bộ mặc định còn thiếu (Task 7 nối `seed_master_data` như fork)."""
		frappe.db.delete("Attendance Code", {"name": "KH"})
		frappe.db.delete("Leave Type", {"name": "Nghỉ kết hôn"})
		summary = ensure_defaults()
		self.assertEqual(summary["seeded"], {"Leave Type": ["Nghỉ kết hôn"], "Attendance Code": ["KH"]})
		self.assertEqual(frappe.db.get_value("Attendance Code", "KH", "leave_type"), "Nghỉ kết hôn")

	def test_fixture_constants_are_the_hook_filters(self):
		"""Hằng trong `setup_vn_defaults` là nguồn duy nhất của bộ lọc fixtures của fork."""
		filters = name_filters()
		self.assertEqual(filters.get("Custom Field"), FIXTURE_CUSTOM_FIELDS)
		self.assertEqual(filters.get("Property Setter"), FIXTURE_PROPERTY_SETTERS)
		self.assertEqual(len(set(FIXTURE_CUSTOM_FIELDS)), len(FIXTURE_CUSTOM_FIELDS))
		self.assertEqual(len(set(FIXTURE_PROPERTY_SETTERS)), len(FIXTURE_PROPERTY_SETTERS))


class TestBusinessTripDefaults(PerTestRollback, FrappeTestCase):
	"""Phần Business Trip của `ensure_defaults` (Task 12, Q4): role + trạng thái + hành động, KHÔNG Workflow."""

	STATES = ("Nháp", "Chờ COO duyệt", "COO đã duyệt", "Đã ra QĐ", "Hoàn tất", "Từ chối")
	ACTIONS = ("Gửi duyệt", "Duyệt", "Từ chối", "Ra QĐ", "Hoàn tất")

	def clear_workflows(self):
		for name in frappe.get_all("Workflow", filters={"document_type": "Business Trip"}, pluck="name"):
			frappe.delete_doc("Workflow", name, force=True, ignore_permissions=True)

	def test_ensure_defaults_creates_no_workflow(self):
		"""Site không có workflow nào cho Business Trip: chạy xong vẫn không có, role `COO` thì có."""
		self.clear_workflows()
		frappe.db.delete("Has Role", {"role": "COO"})
		frappe.db.delete("Role", {"name": "COO"})
		self.assertFalse(frappe.db.exists("Role", "COO"))

		ensure_defaults()

		self.assertEqual(frappe.db.count("Workflow", {"document_type": "Business Trip"}), 0)
		self.assertFalse(frappe.db.exists("Workflow", "Cong Tac Approval"))
		self.assertTrue(frappe.db.exists("Role", "COO"))

	def test_ensure_defaults_creates_missing_states_and_actions_only(self):
		for state in self.STATES:
			frappe.db.delete("Workflow Document State", {"state": state})
			frappe.db.delete("Workflow Transition", {"state": state})
			frappe.db.delete("Workflow Transition", {"next_state": state})
			frappe.db.delete("Workflow State", {"name": state})
		for action in self.ACTIONS:
			frappe.db.delete("Workflow Transition", {"action": action})
			frappe.db.delete("Workflow Action Master", {"name": action})
		# trạng thái đã có thì giữ nguyên kiểu hiển thị HR/RBAC đã chọn
		frappe.get_doc(
			{"doctype": "Workflow State", "workflow_state_name": "Hoàn tất", "style": "Primary"}
		).insert(ignore_permissions=True)

		ensure_defaults()

		for state in self.STATES:
			self.assertTrue(frappe.db.exists("Workflow State", state), state)
		for action in self.ACTIONS:
			self.assertTrue(frappe.db.exists("Workflow Action Master", action), action)
		self.assertEqual(frappe.db.get_value("Workflow State", "Hoàn tất", "style"), "Primary")

	def test_ensure_defaults_keeps_existing_workflow_flag(self):
		"""Workflow có sẵn đang tắt thì vẫn tắt, và không bị sửa gì (Q4: "Cong Tac Approval" trên production)."""
		self.clear_workflows()
		ensure_defaults()  # có đủ state/action cho workflow bên dưới
		frappe.get_doc(
			{
				"doctype": "Workflow",
				"workflow_name": "Cong Tac Approval",
				"document_type": "Business Trip",
				"is_active": 0,
				"workflow_state_field": "workflow_state",
				"states": [{"state": "Nháp", "doc_status": "0", "allow_edit": "HR User"}],
				"transitions": [],
			}
		).insert(ignore_permissions=True)
		before = frappe.db.get_value("Workflow", "Cong Tac Approval", ["is_active", "modified"], as_dict=True)
		self.assertEqual(before.is_active, 0)

		ensure_defaults()

		after = frappe.db.get_value("Workflow", "Cong Tac Approval", ["is_active", "modified"], as_dict=True)
		self.assertEqual(after, before)
		self.assertEqual(frappe.db.count("Workflow", {"document_type": "Business Trip"}), 1)

	def test_ensure_defaults_does_not_touch_existing_coo_role(self):
		frappe.db.set_value("Role", "COO", "desk_access", 0) if frappe.db.exists("Role", "COO") else None
		ensure_defaults()
		before = frappe.db.get_value("Role", "COO", ["desk_access", "modified"], as_dict=True)
		ensure_defaults()
		self.assertEqual(
			frappe.db.get_value("Role", "COO", ["desk_access", "modified"], as_dict=True), before
		)


class TestSeedDataIsNotFixture(FrappeTestCase):
	"""Mã công + Loại nghỉ là dữ liệu GIEO MỘT LẦN, không phải fixture (sự cố 2026-10-29 của fork).

	`sync_fixtures` nạp mọi JSON trong `fixtures/` theo kiểu xoá-rồi-chèn, nên nếu hai file này nằm
	đó thì mỗi lần migrate sẽ ghi đè lựa chọn của HR. Task 5 chép dữ liệu, hàm gieo
	(`seed_master_data`) đến ở Task 7 cùng DocType Attendance Code."""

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


class TestSeedNeverOverwritesHrChoices(PerTestRollback, FrappeTestCase):
	"""Mã công + Loại nghỉ là dữ liệu GIEO MỘT LẦN, không phải fixture.

	Sự cố 2026-10-29: HR gắn `P` sang một loại nghỉ phép năm có lương của họ, rồi mỗi lần
	`bench migrate` thì `P` lại về "Nghỉ phép năm" mặc định. Lý do: `sync_fixtures` nạp MỌI file
	JSON trong `hrms/fixtures/` theo kiểu xoá-rồi-chèn (`import_doc(force=True)`), nên nó ghi đè
	từng mã công và dựng lại từng loại nghỉ mặc định. Công xoay quanh mã công — mã đã có chủ thì
	app không được đổi chủ, cũng không được đẻ thêm loại nghỉ cho nó.

	Chuyển từ `hrms/tests/test_setup_vn_defaults.py` của fork `0c2e5de` (Task 7). Test thứ sáu của lớp này
	ở fork (`test_codes_and_leave_types_are_not_fixtures`) đã chuyển ở Task 5 (`TestSeedDataIsNotFixture`)."""

	OWN_TYPE = "Phép năm có lương (HR tự tạo)"

	def setUp(self):
		frappe.get_doc({"doctype": "Leave Type", "leave_type_name": self.OWN_TYPE, "is_lwp": 0}).insert(
			ignore_permissions=True
		)
		# đổi chủ thẳng ở nguồn sự thật, như HR làm trên form Mã Công
		for code in ("P", "1/2P"):
			frappe.db.set_value("Attendance Code", code, "leave_type", self.OWN_TYPE)

	def test_seed_keeps_a_code_on_the_leave_type_hr_chose(self):
		seed_master_data()
		self.assertEqual(frappe.db.get_value("Attendance Code", "P", "leave_type"), self.OWN_TYPE)
		self.assertEqual(frappe.db.get_value("Attendance Code", "1/2P", "leave_type"), self.OWN_TYPE)

	def test_seed_does_not_recreate_a_default_leave_type_whose_codes_are_taken(self):
		frappe.db.delete("Leave Type", {"name": "Nghỉ phép năm"})
		seed_master_data()
		self.assertFalse(frappe.db.exists("Leave Type", "Nghỉ phép năm"))

	def test_seed_keeps_hr_edits_on_an_existing_leave_type(self):
		frappe.db.set_value("Leave Type", "Nghỉ phép năm", "max_leaves_allowed", 99)
		seed_master_data()
		self.assertEqual(frappe.db.get_value("Leave Type", "Nghỉ phép năm", "max_leaves_allowed"), 99)

	def test_seed_still_fills_a_fresh_site(self):
		"""Site mới (CI, cài lại) vẫn phải có đủ bộ mặc định, đã gắn sẵn với nhau."""
		frappe.db.delete("Attendance Code", {"name": "KH"})
		frappe.db.delete("Leave Type", {"name": "Nghỉ kết hôn"})
		seed_master_data()
		self.assertTrue(frappe.db.exists("Leave Type", "Nghỉ kết hôn"))
		self.assertEqual(frappe.db.get_value("Attendance Code", "KH", "leave_type"), "Nghỉ kết hôn")

	def test_seed_is_idempotent(self):
		seed_master_data()
		before = (frappe.db.count("Attendance Code"), frappe.db.count("Leave Type"))
		seed_master_data()
		self.assertEqual((frappe.db.count("Attendance Code"), frappe.db.count("Leave Type")), before)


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

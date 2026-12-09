# Copyright (c) 2026, Miyano Việt Nam.
"""Công cụ dựng lại Attendance từ checkin — bất biến quan trọng nhất là KHÔNG đụng ngày nghỉ phép.

Chép từ `hrms/tests/test_rebuild_attendance_from_checkin.py` của fork `0c2e5de` (Task 8), đổi import. Công cụ
ở `miyano_hrm.miyano_timekeeping.rebuild_attendance_from_checkin` (đường dẫn `bench execute` mới, README).
Thêm `test_rebuild_applies_the_core_patches_itself`: lệnh chạy tay không qua hook `before_request`/`before_job`.
"""

import datetime

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.miyano_timekeeping.rebuild_attendance_from_checkin import (
	FIELDS_BACKUP,
	month_bounds,
	rebuild,
	shift_employees,
)
from miyano_hrm.tests.isolation import PerTestRollback

D = datetime.date
SHIFT = "Ca Hành Chính"


class TestRebuildAttendanceFromCheckin(PerTestRollback, FrappeTestCase):
	def test_month_bounds(self):
		self.assertEqual(month_bounds(2026, 6), (D(2026, 6, 1), D(2026, 6, 30)))
		self.assertEqual(month_bounds(2026, 2), (D(2026, 2, 1), D(2026, 2, 28)))
		self.assertEqual(month_bounds(2026, 12), (D(2026, 12, 1), D(2026, 12, 31)))

	def test_backup_captures_leave_application_link(self):
		"""Cả thiết kế dựa vào cột này để biết bản nào do đơn nghỉ sinh ra — thiếu là xoá nhầm."""
		self.assertIn("leave_application", FIELDS_BACKUP)

	def test_dry_run_changes_nothing_and_separates_leave_records(self):
		if not frappe.db.exists("Shift Type", SHIFT):
			self.skipTest(f"site không có ca {SHIFT}")

		start, end = month_bounds(2026, 6)
		employees = shift_employees(SHIFT, start, end)
		if not employees:
			self.skipTest("không có nhân viên nào thuộc ca trong kỳ")

		def counts():
			return (
				frappe.db.count("Attendance", {"attendance_date": ["between", [start, end]]}),
				frappe.db.count("Employee Checkin", {"time": ["between", [str(start), f"{end} 23:59:59"]]}),
			)

		before = counts()
		plan = rebuild(2026, 6, shift=SHIFT, apply=False)
		self.assertEqual(counts(), before, "chạy thử không được đổi bất cứ thứ gì")

		# bản ghi giữ lại + bản ghi xoá phải cộng đúng tổng: không bỏ sót, không đếm trùng
		self.assertEqual(
			plan["attendance_keep_from_leave"] + plan["attendance_to_delete"],
			plan["attendance_total"],
		)
		self.assertIn("CHẠY THỬ", plan["note"])

	def test_rebuild_applies_the_core_patches_itself(self):
		"""`bench execute` không đi qua `before_request`/`before_job`: công cụ tự gọi `core_patches.apply()`,
		vì job chấm công nó chạy dùng bản vá `mark_attendance_and_link_log` (Task 8)."""
		from unittest.mock import patch

		shift = "_Test T8 Ca Dung Lai"
		if not frappe.db.exists("Shift Type", shift):
			frappe.get_doc(
				{
					"doctype": "Shift Type",
					"__newname": shift,
					"start_time": "08:00:00",
					"end_time": "17:00:00",
				}
			).insert()
		with patch("miyano_hrm.core_patches.apply") as apply:
			plan = rebuild(2098, 5, shift=shift, apply=False)
		apply.assert_called_once_with()
		self.assertIn("CHẠY THỬ", plan["note"])

	def test_shift_employees_includes_default_shift_holders(self):
		if not frappe.db.exists("Shift Type", SHIFT):
			self.skipTest(f"site không có ca {SHIFT}")

		start, end = month_bounds(2026, 6)
		found = set(shift_employees(SHIFT, start, end))
		by_default = set(frappe.get_all("Employee", filters={"default_shift": SHIFT}, pluck="name"))
		self.assertTrue(by_default <= found, "người lấy ca này làm mặc định phải nằm trong phạm vi")


class TestRebuildSkipsPeopleWhoLeft(PerTestRollback, FrappeTestCase):
	"""Công cụ dựng lại công cũng chỉ được dựng cho người ĐANG làm việc.

	`shift_employees` gom người theo Shift Assignment và theo `default_shift` — cả hai nhánh trước
	đây không lọc trạng thái, nên chạy rebuild một tháng là dựng lại công cho cả người đã nghỉ việc.
	"""

	def setUp(self):
		self.shift = "VN Rebuild Status Shift (test)"
		if not frappe.db.exists("Shift Type", self.shift):
			frappe.get_doc(
				{
					"doctype": "Shift Type",
					"__newname": self.shift,
					"start_time": "08:00:00",
					"end_time": "17:30:00",
				}
			).insert()

	def mk_employee(self, ten, status, relieving=None):
		from erpnext.setup.doctype.employee.test_employee import make_employee

		from miyano_hrm.tests.vn_test_utils import default_company

		emp = make_employee(f"{ten}@rebuild.test", company=default_company(), date_of_joining="2098-01-01")
		frappe.db.set_value(
			"Employee", emp, {"default_shift": self.shift, "status": status, "relieving_date": relieving}
		)
		return emp

	def scope(self):
		from miyano_hrm.miyano_timekeeping.rebuild_attendance_from_checkin import shift_employees

		return set(shift_employees(self.shift, "2098-05-01", "2098-05-31"))

	def test_active_employee_is_rebuilt(self):
		self.assertIn(self.mk_employee("rb_active", "Active"), self.scope())

	def test_employee_who_left_is_not_rebuilt(self):
		self.assertNotIn(self.mk_employee("rb_left", "Left"), self.scope())

	def test_inactive_employee_is_not_rebuilt(self):
		self.assertNotIn(self.mk_employee("rb_inactive", "Inactive"), self.scope())

	def test_someone_who_left_mid_period_is_still_rebuilt(self):
		"""Ngày đã làm trước khi nghỉ vẫn phải dựng lại, nếu không là mất công của họ."""
		self.assertIn(self.mk_employee("rb_left_mid", "Left", relieving="2098-05-15"), self.scope())

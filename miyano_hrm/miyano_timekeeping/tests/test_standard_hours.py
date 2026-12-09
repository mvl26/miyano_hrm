# Copyright (c) 2026, Miyano Việt Nam.
"""Giờ định mức suy từ CA và LỊCH LÀM VIỆC — không hardcode 8h, không đọc Holiday List.

Chuyển từ `hrms/hr/tests/test_standard_hours.py` của fork `0c2e5de`. Task 6 chuyển phần chạy được với
`work_schedule` đứng một mình. Phần còn lại đi cùng task sở hữu thứ nó cần:

- giờ ca (`shift_hours_per_day` có ca) và `standard_hours_between`: cần `vn_day_classifier`
  (`resolve_lunch_window`) và trường mã công trên Attendance, chuyển ở Task 7;
- hai nơi tiêu thụ (`working_hours.get_standard_hours_map`, report `monthly_attendance_sheet`):
  Task 14 và Task 9.
"""

from frappe.tests.utils import FrappeTestCase
from frappe.utils import getdate

from miyano_hrm.miyano_timekeeping.work_schedule import (
	FALLBACK_SHIFT_HOURS,
	scheduled_days_between,
	shift_hours_per_day,
	working_days_between,
)
from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.work_calendar_fixture import COMPANY_HOLIDAY, build_scenario

JUNE = ("2027-06-01", "2027-06-30")


class TestWorkingDays(PerTestRollback, FrappeTestCase):
	def setUp(self):
		self.scenario = build_scenario()
		self.emp = self.scenario.employees["A"]  # ca hành chính T2-T6

	def test_no_shift_uses_the_fallback(self):
		"""Nhân viên không có ca vẫn phải có một định mức — 8h là lưới an toàn, không phải chính sách."""
		self.assertEqual(shift_hours_per_day(None), 8.0)
		self.assertEqual(FALLBACK_SHIFT_HOURS, 8.0)

	def test_working_days_exclude_public_holidays(self):
		"""`scheduled_*` KỂ CẢ lễ (mẫu số lương); `working_*` thì KHÔNG (kỳ vọng có mặt)."""
		scheduled = scheduled_days_between(self.emp, *JUNE)
		working = working_days_between(self.emp, *JUNE)
		self.assertIn(getdate(COMPANY_HOLIDAY), scheduled)
		self.assertNotIn(getdate(COMPANY_HOLIDAY), working)
		self.assertEqual(len(working), len(scheduled) - 1)

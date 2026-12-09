# Copyright (c) 2026, Miyano Việt Nam.
"""Task 18 (Q1 a): PWA `/hrms` gốc không mang các sửa giao diện của fork, nên luật nghiệp vụ phải đứng ở server.

Mỗi test gọi `frappe.client.insert` (đường `docList.insert` của PWA gốc dùng) với đúng các trường PWA gốc gửi:
PWA gốc không đọc `depends_on` / `mandatory_depends_on`, hiện MỌI trường Select (kể cả `custom_half_day_session`,
`custom_had_lunch`) nhưng chỉ bắt buộc theo `reqd` tĩnh (= 0 với các trường Miyano), và gửi `half_day_date` khi
tick nửa ngày. Các luật đã có test riêng ở Task 11 thì không lặp lại, xem bảng trong `task-18-report.md`:

- đơn nửa ngày chỉ một ngày: `TestHalfDayIsOneDayOnly` (test_attendance_request_miyano.py);
- nghỉ nửa ngày phải chọn buổi: `test_half_day_requires_period` (test_leave_attendance_code.py).
"""

import frappe
from erpnext.setup.doctype.employee.test_employee import make_employee
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.miyano_timekeeping.attendance_request_miyano import lunch_field_ready
from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.vn_test_utils import default_company, use_fixed_approver
from miyano_hrm.tests.work_calendar_fixture import set_company_weekdays


class TestPwaPayloadAttendanceRequest(PerTestRollback, FrappeTestCase):
	def setUp(self):
		set_company_weekdays()
		use_fixed_approver(self, None)
		self.company = default_company()
		self.emp = make_employee("pwa_rules@wfh.test", company=self.company, date_of_joining="2098-01-01")

	def pwa_insert(self, **fields):
		"""Tải trọng PWA gốc: các trường người dùng nhìn thấy trên form, không có trường Miyano nào nếu họ bỏ trống."""
		doc = {
			"doctype": "Attendance Request",
			"employee": self.emp,
			"company": self.company,
			"from_date": "2098-05-14",
			"to_date": "2098-05-14",
			"reason": "On Duty",
			**fields,
		}
		return frappe.get_doc(frappe.client.insert(doc))

	def test_half_day_over_several_days_is_refused(self):
		"""PWA gốc hiện ô Half Day cho mọi đơn; đơn nhiều ngày tick nửa ngày bị server chặn."""
		with self.assertRaisesRegex(frappe.ValidationError, "một ngày"):
			self.pwa_insert(to_date="2098-05-15", half_day=1, half_day_date="2098-05-14")

	def test_half_day_date_sent_by_the_pwa_is_replaced_by_the_request_day(self):
		doc = self.pwa_insert(half_day=1, half_day_date="2098-05-15")
		self.assertEqual(str(doc.half_day_date), "2098-05-14")

	def test_half_day_without_a_session_defaults_to_morning(self):
		"""PWA gốc không bắt chọn buổi (ô không `reqd`): server lưu "Sáng" mặc định như form của fork."""
		doc = self.pwa_insert(half_day=1)
		self.assertEqual(doc.custom_half_day_session, "Sáng")

	def test_half_day_session_only_takes_morning_or_afternoon(self):
		self.assertEqual(
			self.pwa_insert(half_day=1, custom_half_day_session="Chiều").custom_half_day_session, "Chiều"
		)
		with self.assertRaises(frappe.ValidationError):
			self.pwa_insert(half_day=1, custom_half_day_session="Tối")

	def test_missed_punch_and_late_leave_without_lunch_answer_are_refused(self):
		"""Chạy thật, không vá `lunch_field_ready`: trường `custom_had_lunch` phải có trên site."""
		self.assertTrue(lunch_field_ready(), "chưa migrate: trường custom_had_lunch chưa lên site")
		for reason in ("Missed Punch", "Late Or Early Leave"):
			with self.subTest(reason=reason), self.assertRaisesRegex(frappe.ValidationError, "ăn trưa"):
				self.pwa_insert(reason=reason)

	def test_lunch_answer_lets_the_request_through_and_other_reasons_need_none(self):
		self.assertEqual(self.pwa_insert(reason="Missed Punch", custom_had_lunch="Có").custom_had_lunch, "Có")
		self.pwa_insert(reason="Work From Home", from_date="2098-05-19", to_date="2098-05-19")

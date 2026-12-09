# Copyright (c) 2026, Miyano Việt Nam.
"""Nút Đồng bộ mã công: dọn các ngày mà mã công lệch với status/leave_type.

Xem trước rồi mới áp — không tự ý sửa hàng loạt trên dữ liệu lương thật.

Chuyển từ `hrms/hr/tests/test_attendance_code_sync.py` của fork `0c2e5de` (Task 7), phần chạy được với
`attendance_code_sync` đứng một mình (`expected_code` trên ngày không có phiếu Yêu cầu chấm công). Phần
còn lại đi cùng task sở hữu thứ nó cần:
- `TestSyncRespectsAttendanceRequestSource`: phiếu Yêu cầu chấm công và hook ghi mã của nó, Task 11;
- `TestAttendanceCodeSync`, `TestSyncFixesWorkCredit` (`preview_sync`, `apply_sync`): quyền soát công
  (`attendance_review`, Task 9), khoá kỳ (`period_lock`, Task 10), Bảng Công Tháng (Task 10), cờ ăn trưa
  (`lunch`, Task 13); chuyển ở Task 13.
"""

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.tests.isolation import PerTestRollback


class TestSyncKeepsValidCodes(PerTestRollback, FrappeTestCase):
	"""Đồng bộ KHÔNG được đè mã đang hợp lệ — nhiều mã chung một status, không thay nhau được.

	Lỗi 2026-08-05: `W` (làm tại nhà, do Yêu cầu chấm công sinh ra) và `CT` (đi công tác) đều mang
	status `Work From Home`; bộ đồng bộ luôn trả mã "chuẩn" `CT` nên bấm Đồng bộ là mọi ngày làm
	tại nhà bị đè thành đi công tác."""

	def row(self, code, status="Work From Home", leave_type=None):
		return frappe._dict(status=status, leave_type=leave_type, custom_attendance_code=code)

	def test_work_from_home_code_is_kept(self):
		from miyano_hrm.miyano_timekeeping.attendance_code_sync import expected_code

		self.assertEqual(expected_code(self.row("W")), "W", "W đang hợp lệ → phải giữ, không hoá CT")

	def test_business_trip_code_is_kept_too(self):
		from miyano_hrm.miyano_timekeeping.attendance_code_sync import expected_code

		self.assertEqual(expected_code(self.row("CT")), "CT")

	def test_a_code_that_contradicts_the_status_is_still_corrected(self):
		"""Đây mới là việc của bộ đồng bộ: V kẹt lại trên ngày đã thành đi làm."""
		from miyano_hrm.miyano_timekeeping.attendance_code_sync import expected_code

		self.assertEqual(expected_code(self.row("V", status="Present")), "X")

	def test_empty_code_still_gets_filled(self):
		from miyano_hrm.miyano_timekeeping.attendance_code_sync import expected_code

		self.assertEqual(expected_code(self.row(None, status="Present")), "X")


class TestSyncWithoutAttendanceRequest(PerTestRollback, FrappeTestCase):
	"""`TestSyncRespectsAttendanceRequestSource.test_day_without_a_request_is_still_corrected` của fork:
	không cần phiếu Yêu cầu chấm công nên chạy được ngay ở Task 7."""

	def test_day_without_a_request_is_still_corrected(self):
		"""Không đụng việc chính của bộ đồng bộ: ngày KHÔNG có phiếu, mã lệch → vẫn sửa."""
		from miyano_hrm.miyano_timekeeping.attendance_code_sync import expected_code

		row = frappe._dict(
			status="Present", leave_type=None, custom_attendance_code="V", attendance_request=None
		)
		self.assertEqual(expected_code(row), "X")

	def test_credit_follows_the_paid_credit_rule(self):
		"""`expected_credit` dùng chung luật `paid_credit` với cầu nối (thêm ở Task 7: ở fork chỉ được
		đo gián tiếp qua `apply_sync`, chuyển ở Task 13)."""
		from miyano_hrm.miyano_timekeeping.attendance_code_sync import expected_credit

		self.assertEqual(expected_credit("X"), 1.0)
		self.assertEqual(expected_credit("P"), 1.0)
		self.assertEqual(expected_credit("Ô"), 0.0)
		self.assertEqual(expected_credit("V"), 0.0)
		self.assertEqual(expected_credit("1/2K"), 0.5)
		self.assertEqual(expected_credit("mã không tồn tại"), 0.0)

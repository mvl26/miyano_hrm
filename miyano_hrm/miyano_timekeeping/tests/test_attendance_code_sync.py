# Copyright (c) 2026, Miyano Việt Nam.
"""Nút Đồng bộ mã công: dọn các ngày mà mã công lệch với status/leave_type.

Xem trước rồi mới áp — không tự ý sửa hàng loạt trên dữ liệu lương thật.

Chuyển từ `hrms/hr/tests/test_attendance_code_sync.py` của fork `0c2e5de` (Task 7), phần chạy được với
`attendance_code_sync` đứng một mình (`expected_code` trên ngày không có phiếu Yêu cầu chấm công). Phần
còn lại đi cùng task sở hữu thứ nó cần:
- `TestSyncRespectsAttendanceRequestSource`: phiếu Yêu cầu chấm công và hook ghi mã của nó, chuyển ở Task 11 (lịch
  tuần mặc định T2-T6 của công ty trong savepoint và chỉ giữ `doc_events` của chính app trên Yêu cầu chấm công,
  `only_own_doc_events`: `miyano2` chưa khai lịch tuần, và hook người duyệt cố định của `miyano_erp` ghi một User
  không có trên site dev);
- `TestAttendanceCodeSync`, `TestSyncFixesWorkCredit` (`preview_sync`, `apply_sync`): quyền soát công
  (`attendance_review`, Task 9), khoá kỳ (`period_lock`, Task 10), Bảng Công Tháng (Task 10), cờ ăn trưa
  (`lunch`, Task 13); chuyển ở Task 13.
"""

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.vn_test_utils import only_own_doc_events, test_employee
from miyano_hrm.tests.work_calendar_fixture import set_company_weekdays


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


class TestSyncRespectsAttendanceRequestSource(PerTestRollback, FrappeTestCase):
	"""Ngày do Yêu cầu chấm công sinh ra: **phiếu là nguồn có thẩm quyền của mã**, không phải status.

	Lỗi thật (2026-07-14): phiếu lý do `On Duty` → upstream đặt `status = Present` (chỉ riêng lý do WFH mới ra
	status `Work From Home`), hook Miyano ghi mã `CT`. Nhưng `Attendance Code CT` khai
	`maps_to_status = Work From Home`, nên bộ đồng bộ tính `matching_codes(Present) = ['X']`, thấy CT không
	thuộc đó và đề xuất **CT → X** — xoá mất thông tin đi công tác có thật. Cùng họ với lỗi W-hoá-CT
	(2026-08-05), nhưng nguồn sai là PHIẾU chứ không phải status.

	`test_day_without_a_request_is_still_corrected` của lớp này ở fork đã chuyển ở Task 7
	(`TestSyncWithoutAttendanceRequest`)."""

	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cls.year = 2095  # ngày dùng dưới đây là thứ Hai-Sáu: T7/CN phiếu On Duty không sinh ngày công
		cls.emp = test_employee()
		cls.company = frappe.db.get_value("Employee", cls.emp, "company")

	def setUp(self):
		set_company_weekdays()
		only_own_doc_events(self, "Attendance Request")

	def on_duty_day(self, date):
		"""Dựng đúng đường thật: phiếu Yêu cầu chấm công lý do On Duty, duyệt → sinh ngày công."""
		req = frappe.get_doc(
			{
				"doctype": "Attendance Request",
				"employee": self.emp,
				"from_date": date,
				"to_date": date,
				"reason": "On Duty",
				"company": self.company,
			}
		)
		req.insert(ignore_permissions=True)
		req.submit()
		return frappe.db.get_value(
			"Attendance",
			{"employee": self.emp, "attendance_date": date, "docstatus": ("<", 2)},
			["name", "status", "leave_type", "custom_attendance_code", "attendance_request"],
			as_dict=True,
		)

	def test_on_duty_day_is_present_with_ct_code(self):
		"""Tiền đề của lỗi: status là Present chứ không phải Work From Home."""
		row = self.on_duty_day(f"{self.year}-04-14")
		self.assertEqual(row.status, "Present")
		self.assertEqual(row.custom_attendance_code, "CT")

	def test_ct_from_an_on_duty_request_is_kept(self):
		from miyano_hrm.miyano_timekeeping.attendance_code_sync import expected_code

		row = self.on_duty_day(f"{self.year}-04-15")
		self.assertEqual(expected_code(row), "CT", "phiếu On Duty quy định CT — không được hoá X")

	def test_preview_does_not_list_the_on_duty_day(self):
		from miyano_hrm.miyano_timekeeping.attendance_code_sync import preview_sync

		date = f"{self.year}-04-18"
		self.on_duty_day(date)

		result = preview_sync({"month": 4, "year": self.year, "company": self.company})

		self.assertEqual(
			[c for c in result["changes"] if str(c["attendance_date"]) == date],
			[],
			"ngày đi công tác đang đúng thì không được nằm trong danh sách đề xuất sửa",
		)

	def test_a_wiped_code_is_refilled_from_the_request(self):
		"""Mã bị xoá trên ngày có phiếu → điền lại theo PHIẾU (CT), không suy từ status (X)."""
		from miyano_hrm.miyano_timekeeping.attendance_code_sync import expected_code

		row = self.on_duty_day(f"{self.year}-04-19")
		frappe.db.set_value("Attendance", row.name, "custom_attendance_code", None, update_modified=False)
		row.custom_attendance_code = None

		self.assertEqual(expected_code(row), "CT")

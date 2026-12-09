# Copyright (c) 2026, Miyano Việt Nam.
"""Nghỉ nửa ngày (đơn nghỉ) + nửa còn lại đi làm — kể cả làm bên ngoài theo Yêu cầu chấm công.

Tình huống (2026-10-30): sáng nghỉ không lương, chiều làm remote. Hai lỗi:

1. Job chấm công hằng giờ (`mark_absent_for_half_day_dates`) ép nửa còn lại thành **Absent** khi nửa
   đó không có lượt chấm — trái quy ước 2026-07-28 "nửa nghỉ + nửa kia không chấm công = coi như đi
   làm". Bảng công vẫn ghi 1/2P đủ công nhưng phiếu lương trừ thêm 0,5 ngày.
2. Đã có đơn nghỉ nửa ngày thì Yêu cầu chấm công cho buổi CÒN LẠI bị chặn ("No attendance records to
   create") — upstream bỏ qua mọi ngày có đơn nghỉ, kể cả nửa ngày.

Luật: đơn nghỉ giữ nguyên (mã 1/2K / 1/2P, payroll theo loại nghỉ), nửa kia Present; phần làm theo
đơn tính đủ nửa giờ ca. Đơn trùng ĐÚNG buổi đã nghỉ vẫn bị chặn.

Chuyển từ `hrms/tests/test_half_day_leave_other_half.py` của fork `0c2e5de`. Task 7 chuyển hai test chỉ
cần cầu nối mã công của Attendance (mục 5 của fork: bản ghi Attendance nhập TAY trên ngày có đơn nghỉ
nửa ngày đã duyệt). `setUp` rút gọn cho đúng hai test này: không dựng ca chấm công tự động, không hỏi
khoá kỳ, ngày cố định 2099-06-17 (thứ Tư) thay vì hôm nay vì không còn cửa sổ xử lý của
`setup_shift_type`. Phần còn lại cần job chấm công tự động (Task 8), khoá kỳ (Task 10), Yêu cầu chấm công
và đơn nghỉ của Miyano (Task 11), bước soát công (Task 9), patch sửa dữ liệu và đối soát công-lương
(Task 13); chuyển ở Task 11 (danh sách ở plan, mục "Nhận từ Task 7").
"""

import frappe
from erpnext.setup.doctype.employee.test_employee import make_employee
from frappe.tests.utils import FrappeTestCase
from frappe.utils import getdate

from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.vn_test_utils import default_company
from miyano_hrm.tests.work_calendar_fixture import work_every_day

ANNUAL, UNPAID = "Nghỉ phép năm", "Nghỉ không lương"


class TestHalfDayLeaveOtherHalf(PerTestRollback, FrappeTestCase):
	def setUp(self):
		self.date = getdate("2099-06-17")
		self.company = default_company()
		self.emp = make_employee(
			f"vn_half_leave_other_{frappe.generate_hash(length=8)}@codes.com", company=self.company
		)
		work_every_day(self.emp)
		frappe.get_doc(
			{
				"doctype": "Leave Allocation",
				"employee": self.emp,
				"leave_type": ANNUAL,
				"from_date": self.date.replace(month=1, day=1),
				"to_date": self.date.replace(month=12, day=31),
				"new_leaves_allocated": 12,
				"company": self.company,
			}
		).submit()

	# --- dựng tình huống -------------------------------------------------------------------------
	def leave(self, leave_type, period="Sáng"):
		code = {ANNUAL: "1/2P", UNPAID: "1/2K"}[leave_type]
		la = frappe.get_doc(
			{
				"doctype": "Leave Application",
				"employee": self.emp,
				"company": self.company,
				"leave_type": leave_type,
				"from_date": self.date,
				"to_date": self.date,
				"half_day": 1,
				"half_day_date": self.date,
				"custom_half_day_period": period,
				"custom_attendance_code": code,
				"status": "Approved",
			}
		)
		la.insert()
		la.submit()
		return la

	def day(self):
		return frappe.db.get_value(
			"Attendance",
			{"employee": self.emp, "attendance_date": self.date, "docstatus": 1},
			[
				"name",
				"status",
				"half_day_status",
				"leave_type",
				"attendance_request",
				"custom_attendance_code",
				"custom_work_credit",
				"custom_lunch",
				"working_hours",
			],
			as_dict=True,
		)

	def payable_days(self):
		"""Đúng hai truy vấn payroll đọc cho một ngày Half Day / Absent (`get_half_absent_days` +
		`calculate_lwp_ppl_and_absent_days_based_on_attendance`)."""
		ss = frappe.new_doc("Salary Slip")
		ss.employee = self.emp
		ss.start_date = ss.end_date = self.date
		lwp, absent = ss.calculate_lwp_ppl_and_absent_days_based_on_attendance(
			holidays=[], daily_wages_fraction_for_half_day=0.5, consider_marked_attendance_on_holidays=False
		)
		half_absent = frappe.db.count(
			"Attendance",
			{
				"employee": self.emp,
				"attendance_date": self.date,
				"docstatus": 1,
				"status": "Half Day",
				"half_day_status": "Absent",
			},
		)
		return 1 - lwp - absent - 0.5 * half_absent

	# --- 5. mã công là chuẩn: Công trên bản ghi = số ngày phiếu lương trả (HR chốt 2026-11-03) ------
	def test_half_leave_code_entered_by_hand_over_an_absent_half_pays_in_full(self):
		self.leave(ANNUAL, "Sáng")
		frappe.get_doc("Attendance", self.day().name).cancel()
		hand = frappe.get_doc(
			{
				"doctype": "Attendance",
				"employee": self.emp,
				"attendance_date": self.date,
				"company": self.company,
				"custom_attendance_code": "1/2P",
				"half_day_status": "Absent",
			}
		)
		hand.insert()
		hand.submit()
		day = self.day()
		self.assertEqual(day.half_day_status, "Present")
		self.assertEqual(self.payable_days(), day.custom_work_credit)
		self.assertEqual(self.payable_days(), 1.0)

	def test_hand_made_record_choosing_absent_on_an_approved_half_day_leave_pays_in_full(self):
		"""HR-ATT-2026-04029 (16/10/2026): HR tạo TAY Attendance, chọn Half Day + Nghỉ phép
		năm + Status for Other Half = Absent, KHÔNG nhập mã công, trên ngày có đơn nghỉ nửa ngày đã duyệt
		và có giờ vào/ra. Ngày có đơn nghỉ nửa buổi thì nửa kia đi làm (HR 2026-07-28) — người nhập chọn
		gì ở ô nửa kia cũng không được trừ 0,5."""
		self.leave(ANNUAL, "Chiều")
		frappe.get_doc("Attendance", self.day().name).cancel()
		hand = frappe.get_doc(
			{
				"doctype": "Attendance",
				"employee": self.emp,
				"attendance_date": self.date,
				"company": self.company,
				"status": "Half Day",
				"leave_type": ANNUAL,
				"half_day_status": "Absent",
				"in_time": f"{self.date} 09:10:48",
				"out_time": f"{self.date} 13:23:58",
				"working_hours": 2.8,
			}
		)
		hand.insert()
		hand.submit()
		day = self.day()
		self.assertEqual(day.half_day_status, "Present")
		self.assertEqual(day.custom_attendance_code, "1/2P")
		self.assertEqual(self.payable_days(), day.custom_work_credit)
		self.assertEqual(self.payable_days(), 1.0)

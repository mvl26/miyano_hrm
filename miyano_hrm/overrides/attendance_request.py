# Copyright (c) 2026, Miyano Việt Nam.
"""Lớp `Attendance Request` của Miyano: nửa ngày chỉ cho đơn một ngày, ngày không phải đi làm theo lịch tuần, nửa
còn lại của ngày nửa buổi theo lượt chấm, đơn cho buổi còn lại của ngày nghỉ nửa ngày, gắn lại ngày công về đơn.

Chuyển phần fork `0c2e5de` sửa TRONG lớp `AttendanceRequest` (`hrms/hr/doctype/attendance_request/attendance_request.py`,
Task 11) sang lớp con, gắn bằng `override_doctype_class`. Logic dùng chung (người duyệt, mã công, ăn trưa, dựng lại
ngày theo đơn) ở `miyano_hrm/miyano_timekeeping/attendance_request_miyano.py`, gắn bằng `doc_events`.

`hrms` 15.64 đổi lớp này nhiều so với 15.51 (gốc của fork). Cách ghép từng phương thức (thân chép từ 15.64, mã băm
ghim ở `test_attendance_request_override.UPSTREAM_METHODS`):

- `validate`: thứ tự của 15.64, chỉ đưa `validate_half_day` lên TRƯỚC `validate_shifts` (mới ở 15.64). Luật nửa ngày
  của fork tự điền `half_day_date` = Từ ngày, và `get_shifts_by_date` đọc ngày đó (qua `works_other_half_of_leave`).
- `validate_half_day`: bản fork (nửa ngày chỉ cho đơn một ngày, ngày nửa buổi = Từ ngày). Bản 15.64 bắt nhập
  `half_day_date`; form của Miyano ẩn ô đó (Property Setter, Task 5).
- `get_shifts_by_date` (mới ở 15.64): ngày không phải đi làm hỏi `work_schedule.is_working_day` thay `is_holiday` của
  `erpnext` (Holiday List trên production không có thứ Bảy, Chủ nhật — spec mục 5.8), và ngày có đơn nghỉ hỏi
  `blocked_by_leave` như khi chấm. Như vậy chỉ ngày sẽ thật sự có ngày công mới được dò ca.
- `should_mark_attendance`, `get_attendance_warnings`: bản fork (`is_working_day`, `works_other_half_of_leave`).
  `get_attendance_warnings` giữ `@frappe.whitelist()` (form gọi `frm.call`).
- `has_leave_record`: bản 15.51 mà fork dựa vào (mọi đơn nghỉ đã duyệt phủ ngày đó). 15.64 tự bỏ qua MỘT đơn nghỉ
  nửa ngày khi đơn này cũng nửa ngày, không xét buổi; fork xét buổi (`works_other_half_of_leave`): đơn trùng đúng
  buổi đã nghỉ, hoặc đơn nghỉ không ghi buổi, vẫn bị chặn như production hiện nay.
- `create_or_update_attendance`: bản fork (luôn gắn ngày công về đơn; nửa còn lại suy từ lượt chấm hoặc đơn nghỉ)
  cộng phần 15.64 thêm: ngày công chưa có ca nhận ca của đơn khi đơn đổi trạng thái hoặc nửa còn lại của nó. Nhánh
  "Half Day → nửa còn lại Present" của 15.64 nằm trong nhánh nửa còn lại của fork (fork suy nửa đó từ lượt chấm
  thay vì luôn ra Present).
- `status_unchanged`: bản fork. Điều kiện 15.64 thêm (ngày Half Day có nửa kia Absent thì không coi là không đổi)
  là trường hợp riêng của điều kiện fork (ngày Half Day chưa thuộc chính đơn này), trừ khi ngày đã thuộc đơn.
- `on_cancel`: bản fork (ngày của đơn nghỉ nửa ngày chỉ gỡ liên kết, không huỷ).
- `get_attendance_doc`: khớp của 15.64 (ca trống hoặc cùng ca với đơn, gọi `super()`), không có thì ngày công bất
  kỳ chưa huỷ của ngày đó như fork. 15.64 tự điền ca cho đơn nên chỉ khớp theo ca thì đơn không thấy ngày công
  thuộc ca khác và sinh ngày công thứ hai (C-T11-1, `docs/cho-nguoi-dung.md` Q-T11-1).
- `validate_request_overlap`: bản fork (15.51), đơn trùng bị chặn không xét ca. 15.64 chỉ chặn đơn cùng ca (C-T11-1).

Phương thức 15.64 thêm mà không đổi (`validate_shifts`, `get_active_shifts`, `get_unassigned_shift_message`,
`onload`, `validate_no_attendance_to_create`) dùng nguyên của `hrms`.
"""

import frappe
from frappe import N_, _
from frappe.utils import add_days, date_diff, format_date, get_link_to_form, getdate
from hrms.hr.doctype.attendance_request.attendance_request import AttendanceRequest
from hrms.hr.utils import validate_active_employee, validate_dates

from miyano_hrm.miyano_timekeeping.attendance_request_miyano import (
	other_half_status,
	release_leave_day,
	works_other_half_of_leave,
)
from miyano_hrm.miyano_timekeeping.work_schedule import is_working_day


class MiyanoAttendanceRequest(AttendanceRequest):
	def validate(self):
		validate_active_employee(self.employee)
		validate_dates(self, self.from_date, self.to_date, False)
		# Miyano: chuẩn hoá nửa ngày (điền `half_day_date`) TRƯỚC khi 15.64 dò ca theo từng ngày
		self.validate_half_day()
		self.validate_shifts()
		self.validate_request_overlap()
		self.validate_no_attendance_to_create()

	def validate_half_day(self):
		"""Nửa ngày chỉ dành cho đơn ĐÚNG MỘT ngày, và ngày nửa buổi chính là ngày đó.

		Miyano: Từ ngày / Đến ngày đã chỉ ra ngày nào, bắt nhập thêm "Half Day Date" là nhập trùng —
		và đơn nhiều ngày có một ngày nửa buổi thì không ai nói rõ ngày nào, buổi nào. Buổi Sáng /
		Chiều chọn ở `custom_half_day_session`."""
		if not self.half_day:
			self.half_day_date = None
			return
		if getdate(self.from_date) != getdate(self.to_date):
			frappe.throw(
				_(
					"Half day only applies to a single-day request: From Date and To Date must be the same day."
				),
				title=_("Half Day Not Allowed"),
			)
		self.half_day_date = self.from_date

	def get_shifts_by_date(self) -> tuple[dict, set]:
		"""Returns the shift to fill in for each requested date, and all shifts the employee has in this period"""
		# Attendance requests are typically posted after the shift period for corrections.
		# Expired shift assignments are auto-marked Inactive, but should still be considered
		# here so that the shift is auto-fetched for backdated requests.
		assignments = frappe.get_all(
			"Shift Assignment",
			filters={
				"docstatus": 1,
				"employee": self.employee,
				"start_date": ("<=", self.to_date),
			},
			or_filters=[["end_date", ">=", self.from_date], ["end_date", "is", "not set"]],
			fields=["shift_type", "start_date", "end_date", "status"],
		)
		# auto attendance falls back to the default shift on dates without a shift assignment
		default_shift = frappe.db.get_value("Employee", self.employee, "default_shift")
		today = getdate()

		shifts_by_date = {}
		allowed_shifts = {default_shift} if default_shift else set()
		for day in range(date_diff(self.to_date, self.from_date) + 1):
			date = getdate(add_days(self.from_date, day))
			# attendance is not marked on these dates, so their shift does not matter
			# Miyano: ngày không phải đi làm = ngoài lịch tuần + ngày lễ (`work_schedule`), không hỏi Holiday List;
			# ngày có đơn nghỉ theo luật của fork (`blocked_by_leave`), đúng như khi chấm
			if (
				not self.include_holidays and not is_working_day(self.employee, date)
			) or self.blocked_by_leave(date):
				continue

			assigned = [
				assignment
				for assignment in assignments
				if getdate(assignment.start_date) <= date
				and (not assignment.end_date or date <= getdate(assignment.end_date))
			]
			# an assignment set to Inactive before its end date has been stopped, auto attendance ignores it too
			shifts = {
				assignment.shift_type
				for assignment in assigned
				if assignment.status == "Active"
				or (assignment.end_date and getdate(assignment.end_date) < today)
			}
			shifts_by_date[date] = shifts or ({default_shift} if default_shift else set())
			# the date it was stopped is not recorded, so a stopped shift may still have applied on this date
			allowed_shifts.update(assignment.shift_type for assignment in assigned)

		return shifts_by_date, allowed_shifts

	def on_cancel(self):
		attendance_list = frappe.get_all(
			"Attendance",
			{"employee": self.employee, "attendance_request": self.name, "docstatus": 1},
			["name", "leave_type", "shift", "in_time", "out_time", "attendance_date"],
		)
		for attendance in attendance_list:
			if attendance.leave_type:
				# ngày của đơn nghỉ nửa ngày — đơn nghỉ vẫn còn hiệu lực
				release_leave_day(attendance)
				continue
			attendance_obj = frappe.get_doc("Attendance", attendance["name"])
			attendance_obj.cancel()

	def create_or_update_attendance(self, date: str):
		doc = self.get_attendance_doc(date)
		status = self.get_attendance_status(date)

		if doc:
			# update existing attendance, change the status
			old_status = doc.status
			# attendance without a shift takes the request's shift, so a request for another shift does not match it again
			shift = {"shift": self.shift} if self.shift and not doc.shift else {}

			# Luôn gắn ngày công về đơn, kể cả khi status không đổi. Đơn on-duty / quên chấm công
			# đều quy ra `Present`; ngày công dựng lại từ lượt chấm cũng ra `Present`. Chỉ ghi khi
			# status khác nhau thì những ngày đó mất sạch dấu vết đơn đã duyệt — không biết ngày ấy
			# có đơn hay không, và mã hiển thị (CT) không bao giờ được ghi.
			if doc.attendance_request != self.name:
				doc.db_set("attendance_request", self.name)

			# Nửa còn lại của ngày nửa buổi: đã có lượt chấm công thì người đó CÓ làm nửa kia (sáng ra
			# ngoài gặp khách, chiều chấm 13:30-17:30) → Present, payroll không trừ. Upstream luôn ép
			# Absent, nên buổi chiều ngồi ở công ty bị ghi K và mất nửa ngày lương.
			# Ngày có đơn nghỉ nửa ngày: đơn nghỉ phủ một nửa, đơn này phủ nửa kia → không nửa nào vắng.
			other_half = None
			if status == "Half Day":
				other_half = "Present" if doc.leave_type else other_half_status(doc)

			if old_status != status:
				doc.db_set({"status": status, "attendance_request": self.name, **shift})
				if status == "Half Day":
					doc.db_set("half_day_status", other_half)
					text = _(
						"Changed the status from {0} to {1} and Status for Other Half to {2} via Attendance Request"
					).format(frappe.bold(_(old_status)), frappe.bold(_(status)), frappe.bold(_(other_half)))
				else:
					text = _("Changed the status from {0} to {1} via Attendance Request").format(
						frappe.bold(_(old_status)), frappe.bold(_(status))
					)
				doc.add_comment(comment_type="Info", text=text)

				frappe.msgprint(
					_("Updated status from {0} to {1} for date {2} in the attendance record {3}").format(
						frappe.bold(_(old_status)),
						frappe.bold(_(status)),
						frappe.bold(format_date(date)),
						get_link_to_form("Attendance", doc.name),
					),
					title=_("Attendance Updated"),
				)
			elif other_half and doc.half_day_status != other_half:
				# Half Day → Half Day: status đứng yên nhưng nửa kia đổi (`1/2X` chấm chiều → đủ ngày).
				doc.db_set({"half_day_status": other_half, **shift})
				doc.add_comment(
					comment_type="Info",
					text=_("Changed the Status for Other Half to {0} via Attendance Request").format(
						frappe.bold(_(other_half))
					),
				)
		else:
			# submit a new attendance record
			doc = frappe.new_doc("Attendance")
			doc.employee = self.employee
			doc.attendance_date = date
			doc.shift = self.shift
			doc.company = self.company
			doc.attendance_request = self.name
			doc.status = status
			doc.half_day_status = "Absent" if status == "Half Day" else None
			doc.insert(ignore_permissions=True)
			doc.submit()

	def should_mark_attendance(self, attendance_date: str) -> bool:
		# Ngày không phải đi làm (ngoài lịch tuần hoặc ngày lễ)
		if not self.include_holidays and not is_working_day(self.employee, attendance_date):
			frappe.msgprint(
				_("Attendance not submitted for {0} as it is a Holiday.").format(
					frappe.bold(format_date(attendance_date))
				)
			)
			return False

		# Check if employee is on leave
		if self.blocked_by_leave(attendance_date):
			frappe.msgprint(
				_("Attendance not submitted for {0} as {1} is on leave.").format(
					frappe.bold(format_date(attendance_date)), frappe.bold(self.employee)
				)
			)
			return False

		return True

	def has_leave_record(self, attendance_date: str) -> str | None:
		"""Đơn nghỉ đã duyệt phủ ngày này (bản 15.51 mà fork dựa vào). Đơn nửa ngày cho buổi còn lại của ngày nghỉ
		nửa ngày do `blocked_by_leave` quyết, theo buổi."""
		return frappe.db.exists(
			"Leave Application",
			{
				"employee": self.employee,
				"docstatus": 1,
				"from_date": ("<=", attendance_date),
				"to_date": (">=", attendance_date),
				"status": "Approved",
			},
		)

	def blocked_by_leave(self, attendance_date) -> bool:
		"""Ngày có đơn nghỉ đã duyệt mà đơn này KHÔNG được chấm (fork): mọi ngày có đơn nghỉ, trừ khi đơn này là nửa
		ngày rơi vào buổi còn lại của đơn nghỉ nửa ngày (`works_other_half_of_leave`)."""
		return bool(self.has_leave_record(attendance_date)) and not works_other_half_of_leave(
			self, attendance_date
		)

	def validate_request_overlap(self):
		"""Bản 15.51 (fork): đơn trùng ngày của cùng nhân viên bị chặn, KHÔNG xét ca.

		15.64 chỉ chặn đơn cùng ca (`Request.shift == self.shift`), mà đơn mới luôn được tự điền ca → đơn cũ không ghi
		ca (15.51 không tự điền, đa số đơn trên production) hay khác ca không còn chặn, hai đơn duyệt cùng phủ một
		ngày. Miyano một người một ngày công (C-T11-1, `docs/cho-nguoi-dung.md` Q-T11-1). Thông báo vẫn của
		`throw_overlap_error` gốc."""
		if not self.name:
			self.name = "New Attendance Request"

		Request = frappe.qb.DocType("Attendance Request")
		overlapping_request = (
			frappe.qb.from_(Request)
			.select(Request.name)
			.where(
				(Request.employee == self.employee)
				& (Request.docstatus < 2)
				& (Request.name != self.name)
				& (self.to_date >= Request.from_date)
				& (self.from_date <= Request.to_date)
			)
		).run(as_dict=True)

		if overlapping_request:
			self.throw_overlap_error(overlapping_request[0].name)

	def get_attendance_doc(self, attendance_date: str):
		"""Ngày công của ngày này: khớp của 15.64 trước (ca trống hoặc cùng ca với đơn), không có thì ngày công bất kỳ
		chưa huỷ của ngày đó (bản 15.51 mà fork dựa vào).

		Miyano một người một ngày công, không xét ca (`attendance_exempt.existing_day`, `approved_request_for`, Bảng
		Công Tháng). Ngày công theo ca khác (ngày tự sinh của người miễn chấm công theo ca mặc định trong khi phân ca
		là ca khác, ngày chấm theo ca cũ) mà đơn không thấy thì không có cảnh báo ghi đè, và lúc duyệt đơn sinh ngày
		công thứ hai (hoặc lỗi trùng ca, không duyệt được). C-T11-1, `docs/cho-nguoi-dung.md` Q-T11-1."""
		doc = super().get_attendance_doc(attendance_date)
		if doc:
			return doc
		attendance = frappe.db.exists(
			"Attendance",
			{
				"employee": self.employee,
				"attendance_date": attendance_date,
				"docstatus": ("!=", 2),
			},
		)
		return frappe.get_doc("Attendance", attendance) if attendance else None

	def status_unchanged(self, attendance_date):
		new_status = self.get_attendance_status(attendance_date)
		attendance_doc = self.get_attendance_doc(attendance_date)
		if attendance_doc and attendance_doc.status == new_status:
			# Miyano: ngày TỰ SINH của nhân viên miễn chấm công luôn là Present, mà đơn on-duty /
			# quên chấm / đi muộn cũng quy ra Present → upstream kết luận "không có gì để tạo" và
			# chặn nộp đơn. Với họ thì mọi ngày đều Present, nghĩa là không bao giờ nộp được đơn.
			# Đơn VẪN đổi thứ khác: mã công hiển thị (CT / X) và liên kết `attendance_request`.
			# Coi ngày tự sinh là ghi đè được; status không đổi nên lương bất biến.
			if attendance_doc.get("custom_auto_filled"):
				return False
			# Ngày `1/2X` sinh từ lượt chấm nửa buổi cũng là Half Day — đúng status đơn nửa ngày quy
			# ra — nên upstream chặn luôn đơn "sáng ra ngoài, chiều về công ty". Đơn vẫn đổi nửa kia
			# sang Present và ghi mã buổi; chỉ coi là không đổi khi ngày đã thuộc chính đơn này.
			if new_status == "Half Day" and attendance_doc.attendance_request != self.name:
				return False
			return True
		return False

	@frappe.whitelist()
	def get_attendance_warnings(self) -> list:
		attendance_warnings = []
		request_days = date_diff(self.to_date, self.from_date) + 1

		for day in range(request_days):
			attendance_date = add_days(self.from_date, day)

			if not self.include_holidays and not is_working_day(self.employee, attendance_date):
				attendance_warnings.append(
					{"date": attendance_date, "reason": N_("Holiday"), "action": N_("Skip")}
				)
			elif self.blocked_by_leave(attendance_date):
				attendance_warnings.append(
					{"date": attendance_date, "reason": N_("On Leave"), "action": N_("Skip")}
				)
			elif self.status_unchanged(attendance_date):
				attendance_warnings.append(
					{
						"date": attendance_date,
						"reason": N_("Attendance status unchanged"),
						"action": N_("Skip"),
					}
				)
			else:
				attendance = self.get_attendance_doc(attendance_date)
				if attendance:
					attendance_warnings.append(
						{
							"date": attendance_date,
							"reason": N_("Attendance already marked"),
							"record": attendance.name,
							"action": N_("Overwrite"),
						}
					)

		return attendance_warnings

# Copyright (c) 2026, Miyano Việt Nam.
import frappe
from frappe import _
from frappe.model.document import Document


class AttendanceCode(Document):
	"""Mã công — NEO của toàn bộ tuyến chấm công VN.

	Mã quyết định ngày đó hiện ký hiệu gì, tính mấy công, và rơi vào cột nào của bảng công tháng.
	Loại nghỉ thì HR tạo bao nhiêu tuỳ ý, nhưng mỗi loại nghỉ phải có mã trỏ tới thì ngày nghỉ mới
	ra đúng công — xem spec `docs/spec/attendance-code-as-anchor.md` của fork.

	Chuyển nguyên từ `hrms/hr/doctype/attendance_code/` của fork `0c2e5de` sang module `Miyano
	Timekeeping` (Task 7). `_pick_reverse_code` và `CANONICAL_REVERSE_CODE` nay ở
	`miyano_hrm/overrides/attendance.py`.
	"""

	def validate(self):
		self.validate_unique_leave_mapping()

	def validate_unique_leave_mapping(self):
		"""Một cặp (trạng thái, loại nghỉ) chỉ được đúng MỘT mã.

		Đây là bất biến HR yêu cầu ("1 code ứng 1 loại nghỉ"), và cũng là thứ khiến reverse-derive
		không bao giờ phải đoán: `_pick_reverse_code` nhận nhiều mã cùng khớp thì buộc phải chọn
		bừa, mà `W` (làm tại nhà) với `CT` (đi công tác) là ví dụ sống của hai mã KHÔNG thay thế
		được cho nhau.

		Mã KHÔNG có loại nghỉ (X, CT, W, V, 1/2X) nằm ngoài luật này — chúng phân biệt nhau bằng
		`CANONICAL_REVERSE_CODE` chứ không bằng loại nghỉ. Mã nghỉ CHƯA gắn loại nghỉ cũng hợp lệ:
		ô "Mã công cả ngày" trên form Loại nghỉ chọn một mã đã tồn tại, nên mã phải tạo được trước
		khi có ai trỏ tới nó.
		"""
		if not self.leave_type:
			return
		clash = frappe.db.exists(
			"Attendance Code",
			{
				"name": ("!=", self.name),
				"leave_type": self.leave_type,
				"maps_to_status": self.maps_to_status,
			},
		)
		if clash:
			frappe.throw(
				_(
					"Attendance code {0} is already mapped to leave type {1} with status {2}. A (status, leave type) pair can have only one code: edit or unlink the other code first."
				).format(
					frappe.bold(clash), frappe.bold(self.leave_type), frappe.bold(_(self.maps_to_status))
				),
				title=_("Duplicate Code for a Leave Type"),
			)

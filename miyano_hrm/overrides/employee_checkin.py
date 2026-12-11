# Copyright (c) 2026, Miyano Việt Nam.
"""Lớp `Employee Checkin` của Miyano: cờ "ngoài lịch làm việc" (nền cho OT).

Chuyển phần fork `0c2e5de` sửa TRONG lớp `EmployeeCheckin` (`hrms/hr/doctype/employee_checkin/
employee_checkin.py`, Task 8) sang lớp con, gắn bằng `override_doctype_class`. 15.64 không đổi `validate`
so với 15.51; fork chèn `set_outside_schedule_flag()` vào CUỐI nó, nên lớp con gọi `super().validate()` rồi
nối bước đó (mã băm `validate` gốc ghim ở `test_employee_checkin_override`).

Phần fork sửa ở hàm cấp module của cùng file đi đường khác:
- `mark_attendance_and_link_log`, `get_existing_half_day_attendance`: `CorePatch` trong
  `miyano_hrm/core_patches.py` (đoạn sửa giữa hàm, `shift_type.py` gọi thẳng tên hàm);
- `get_checkin_geofence` (hàm mới, whitelisted): `miyano_hrm/miyano_timekeeping/geofence.py`.
"""

import frappe
from frappe.utils import get_datetime
from hrms.hr.doctype.employee_checkin.employee_checkin import EmployeeCheckin


class MiyanoEmployeeCheckin(EmployeeCheckin):
	def validate(self):
		super().validate()
		self.set_outside_schedule_flag()

	def set_outside_schedule_flag(self):
		"""Đánh dấu dấu chấm rơi ngoài lịch làm việc — nền cho tính năng OT sau này.

		Thuần GHI NHẬN. Không một nhánh nào của đường sinh công đọc cờ này: việc bỏ qua ngày nghỉ
		vẫn làm theo NGÀY như trước (xem `MiyanoAttendance.falls_on_non_working_day` và
		`MiyanoShiftType.should_mark_attendance`). Nhờ vậy cờ không thể làm lệch mã công hay lương — có
		test chứng minh bằng cách bật cờ rồi chấm lại.

		Hai lý do tách bạch:
		- `Ngày nghỉ` — ngày đó ngoài lịch tuần, hoặc là ngày lễ;
		- `Ngoài giờ` — ngày làm việc nhưng dấu chấm nằm ngoài khung ca (ở lại muộn, tới sớm). Ca
		  trượt thì khung ca là khung ĐÃ TRƯỢT theo dấu chấm đầu tiên của ngày, không phải giờ danh
		  nghĩa: tới 07:00 khi ca cho trượt 3h là trong giờ.

		Khi làm OT chỉ việc quét `custom_outside_schedule = 1`, dữ liệu đã tích sẵn từ hôm nay nên
		không phải backfill. Cố ý KHÔNG mượn `skip_auto_attendance`: cờ đó đang là đối tượng chẩn
		đoán của `miyano_hrm/miyano_timekeeping/skip_attendance_diag.py`, dùng chung vào là làm nhiễu
		công cụ đó.

		Nuốt mọi lỗi cấu hình lịch: một lượt chấm công KHÔNG BAO GIỜ được fail chỉ vì lịch chưa khai.
		"""
		if not self.meta.has_field("custom_outside_schedule"):
			return  # site chưa migrate custom field -> bỏ qua, hành vi y hệt trước đây

		from miyano_hrm.miyano_timekeeping.work_schedule import (
			WorkScheduleNotConfigured,
			is_working_day,
			shift_window,
		)

		self.custom_outside_schedule = 0
		self.custom_outside_reason = None
		if not (self.employee and self.time):
			return

		when = get_datetime(self.time)
		try:
			if not is_working_day(self.employee, when.date()):
				self.custom_outside_schedule = 1
				self.custom_outside_reason = "Ngày nghỉ"
				return
			window = shift_window(self.employee, when.date(), first_punch=self.first_punch_of_day(when))
		except WorkScheduleNotConfigured:
			return

		if window and not (window[0] <= when <= window[1]):
			self.custom_outside_schedule = 1
			self.custom_outside_reason = "Ngoài giờ"

	def first_punch_of_day(self, when):
		"""Dấu chấm sớm nhất của nhân viên trong ngày, tính cả dấu đang lưu — mốc để ca trượt.

		Cờ được tính MỘT LẦN lúc dấu chấm được lưu. Dấu về muộn hơn mà giờ lại sớm hơn (máy chấm
		đồng bộ lệch thứ tự) sẽ đổi mốc trượt của cả ngày nhưng không tính lại cờ của các dấu đã
		lưu — chấp nhận được vì cờ chỉ để ghi nhận, bước tính OT phải tự đọc lại cả ngày."""
		# v16 chặn hàm SQL dạng chuỗi ("min(time)") trong get_value: lấy dòng sớm nhất theo thứ tự.
		earliest = frappe.get_all(
			"Employee Checkin",
			filters={
				"employee": self.employee,
				"time": ["between", [f"{when.date()} 00:00:00", f"{when.date()} 23:59:59"]],
				"name": ["!=", self.name or ""],
			},
			order_by="time asc",
			limit=1,
			pluck="time",
		)
		return min(get_datetime(earliest[0]), when) if earliest else when

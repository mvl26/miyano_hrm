# Copyright (c) 2026, Miyano Việt Nam.
"""Lớp `Shift Type` của Miyano: chấm công tự động theo lịch tuần của ca, người miễn chấm công, chỉ chấm
người đang làm việc, nửa còn lại của ngày nghỉ nửa buổi.

Chuyển phần fork `0c2e5de` sửa TRONG lớp `ShiftType` (`hrms/hr/doctype/shift_type/shift_type.py`, Task 8)
sang lớp con, gắn bằng `override_doctype_class`. `hrms` 15.64 đổi lớp này so với 15.51 (gốc của fork); cách
ghép từng phần:

- `process_auto_attendance` của 15.51 được 15.64 tách thành `process_auto_attendance` (kiểm quyền, chạy nền
  khi bấm tay) + `_process` (vòng xử lý). Fork chèn hai bước vào vòng xử lý; lớp con KHÔNG chép `_process`
  mà đặt hai bước ở hai phương thức `_process` gọi đúng chỗ:
  - người miễn chấm công có lượt chấm thì luôn `Present` (ngưỡng giờ của ca không áp): cuối `get_attendance`,
    ngay trước khi `_process` gọi `mark_attendance_and_link_log`, như fork;
  - `ensure_exempt_days` cho từng nhân viên: đầu `mark_absent_for_dates_with_no_attendance`, ngay chỗ fork
    gọi nó (trước bước chấm vắng).
  Mã băm `_process` được ghim (`test_shift_type_override.UPSTREAM_METHODS`) để thấy khi thứ tự gọi đổi.
- `get_dates_for_attendance`, `should_mark_attendance`: ngày không phải đi làm lấy từ lịch tuần của ca
  (`work_schedule`), không từ Holiday List (spec mục 5.8; inventory mục 4). `get_holiday_list` không còn ai
  gọi trong lớp này (fork xoá hẳn).
- `get_assigned_employees`: trừ mọi nhân viên không `Active` (gốc chỉ trừ `Inactive`).
- `mark_absent_for_half_day_dates`: giữ hai điều kiện 15.64 thêm (ngày không sau `last_sync_of_checkin`, ca đã
  hết trước mốc đó) và nối ba nhánh bỏ qua của fork.

Khoá kỳ (`period_lock`, Task 10) ở ba chỗ như fork: `get_dates_for_attendance` (không chấm vắng ngày của kỳ
đã chốt), `should_mark_attendance` (lượt chấm của kỳ đã chốt không sinh ngày công), `mark_absent_for_half_day_dates`
(không ép nửa còn lại `Absent`); import tại chỗ như fork. Dựng lại ngày theo Yêu cầu chấm công đã duyệt
(`attendance_request_miyano.reapply_attendance_request`, Task 11) ở đầu vòng chấm vắng, trước nhánh miễn chấm công,
như fork.

`process_exempt_employees` (`hourly_long` của `miyano_hrm`) và `process_auto_attendance_for_all_shifts`
(`hourly_long` của `hrms`) là hai Scheduled Job Type; Frappe xáo thứ tự rồi đẩy từng job vào hàng đợi `long`,
nên không job nào chắc chạy trước. Kết quả không phụ thuộc thứ tự: lớp này tự xử lý người miễn chấm công
trước khi chấm vắng, còn lượt quét sửa ngày sai (`attendance_exempt.plan_day`, hành động `repair`).
"""

from datetime import datetime

import frappe
from frappe.utils import get_datetime, get_time, getdate
from hrms.hr.doctype.attendance.attendance import mark_attendance
from hrms.hr.doctype.shift_assignment.shift_assignment import get_employee_shift
from hrms.hr.doctype.shift_type.shift_type import ShiftType
from hrms.utils import get_date_range

from miyano_hrm.miyano_timekeeping.attendance_exempt import (
	ensure_exempt_days,
	ensure_full_day,
	is_exempt,
	is_exempt_working_day,
)
from miyano_hrm.miyano_timekeeping.work_schedule import is_working_day, non_working_days_between


class MiyanoShiftType(ShiftType):
	def get_attendance(self, logs, *args, **kwargs):
		"""Gốc, rồi luật miễn chấm công: ngưỡng giờ của ca không áp cho người miễn chấm công.

		Fork đặt bước này trong vòng xử lý (`_process` ở 15.64), ngay sau `get_attendance`. `_process` nhóm
		lượt chấm theo `(employee, shift_start)` và lấy ngày công là `shift_start.date()`, nên nhân viên và
		ngày ở đây lấy đúng từ lượt chấm đầu của nhóm.

		hrms v16 truyền thêm hai ngưỡng giờ (vắng, nửa ngày) mà `_process` đã tính, chia đôi khi là ngày lễ nửa
		buổi. Nhận rồi chuyển nguyên xuống gốc."""
		result = super().get_attendance(logs, *args, **kwargs)
		if is_exempt_working_day(logs[0].employee, getdate(logs[0].shift_start)):
			# ngưỡng giờ của ca không áp cho người miễn chấm công
			return ("Present", *result[1:])
		return result

	def mark_absent_for_dates_with_no_attendance(self, employee: str):
		"""Marks Absents for the given employee on working days in this shift that have no attendance marked.
		The Absent status is marked starting from 'process_attendance_after' or employee creation date.
		"""
		# Người MIỄN CHẤM CÔNG đi nhánh riêng TRƯỚC: mỗi ngày làm việc phải là đủ công, kể cả ngày đã có bản
		# ghi sai sẵn (V / nửa công do lượt chấm lỗi, hoặc dữ liệu ghi trước khi bật cờ). Chỉ "chấm khi
		# trống" thì những ngày đó không đường nào sửa. (Fork gọi ngay trước hàm này trong vòng xử lý.)
		ensure_exempt_days(employee, *self.get_start_and_end_dates(employee))

		from miyano_hrm.miyano_timekeeping.attendance_request_miyano import reapply_attendance_request

		start_time = get_time(self.start_time)
		dates = self.get_dates_for_attendance(employee)

		for date in dates:
			timestamp = datetime.combine(date, start_time)
			shift_details = get_employee_shift(employee, timestamp, True)

			if shift_details and shift_details.shift_type.name == self.name:
				# Có Yêu cầu chấm công đã duyệt phủ ngày này thì dựng lại ngày công theo đơn (WFH / on-duty / quên
				# chấm) rồi thôi — chấm vắng đè lên đơn đã duyệt là sai. Đơn chỉ ghi Attendance đúng một lần lúc
				# submit, nên mỗi lần dựng lại dữ liệu phải hỏi lại nó.
				if reapply_attendance_request(employee, date):
					continue

				# Người MIỄN CHẤM CÔNG: không quẹt thẻ là bình thường, không phải vắng. Phải chặn ở ĐÂY chứ
				# không chỉ ở lượt quét riêng (`process_exempt_employees`): hai job chạy không theo thứ tự nào,
				# job này ghi V trước thì người có phân ca vắng tới lượt quét sau.
				if is_exempt(employee, date):
					ensure_full_day(employee, date)
					continue

				attendance = mark_attendance(employee, date, "Absent", self.name)

				if not attendance:
					continue

				frappe.get_doc(
					{
						"doctype": "Comment",
						"comment_type": "Comment",
						"reference_doctype": "Attendance",
						"reference_name": attendance,
						"content": frappe._("Employee was marked Absent due to missing Employee Checkins."),
					}
				).insert(ignore_permissions=True)

	def get_dates_for_attendance(self, employee: str) -> list[str]:
		start_date, end_date = self.get_start_and_end_dates(employee)

		# no shift assignment found, no need to process absent attendance records
		if start_date is None:
			return []

		date_range = get_date_range(start_date, end_date)

		# Ngày không phải đi làm (ngoài lịch tuần + ngày lễ) thì không chấm vắng. Nguồn là lịch tuần của ca,
		# KHÔNG phải Holiday List: sau khi tách, danh sách đó chỉ còn ngày lễ và hỏi nó về thứ Bảy sẽ ra
		# 'ngày làm việc' -> chấm V cho cả công ty mỗi cuối tuần.
		holiday_dates = non_working_days_between(employee, start_date, end_date)
		# skip dates with attendance
		marked_attendance_dates = self.get_marked_attendance_dates_between(employee, start_date, end_date)

		from miyano_hrm.miyano_timekeeping.period_lock import is_period_locked

		dates = sorted(set(date_range) - set(holiday_dates) - set(marked_attendance_dates))
		# ngày thuộc kỳ đã chốt công thì không chấm vắng nữa — kỳ đã đóng băng (xem should_mark_attendance)
		return [d for d in dates if not is_period_locked(employee, d)]

	def get_assigned_employees(self, from_date: datetime.date, consider_default_shift=False) -> list[str]:
		"""Get all such employees who either have this shift assigned that hasn't ended or have this shift as default shift.
		This may fetch some redundant employees who have another shift assigned that may have started or ended before or after the
		attendance processing date. But this is done to avoid missing any employee who may have this shift as active shift."""
		filters = {"shift_type": self.name, "docstatus": "1", "status": "Active"}

		or_filters = [["end_date", ">=", from_date], ["end_date", "is", "not set"]]

		assigned_employees = frappe.get_all(
			"Shift Assignment", filters=filters, or_filters=or_filters, pluck="employee"
		)

		if consider_default_shift:
			default_shift_employees = frappe.get_all(
				"Employee", filters={"default_shift": self.name, "status": "Active"}, pluck="name"
			)
			assigned_employees = set(assigned_employees + default_shift_employees)

		# Chỉ chấm công cho người ĐANG làm việc. Bản gốc chỉ trừ `Inactive`, mà `status` trong bộ lọc
		# Shift Assignment ở trên là trạng thái của PHÂN CA chứ không phải của nhân viên — nên người
		# đã `Left` (nghỉ việc) hay `Suspended` (đình chỉ) mà phân ca chưa đóng vẫn bị chấm công, và
		# bị chấm Vắng mỗi giờ. Trừ theo trạng thái NHÂN VIÊN, mọi trạng thái không phải Active.
		not_working = frappe.db.get_all(
			"Employee", {"name": ["in", list(assigned_employees)], "status": ["!=", "Active"]}, pluck="name"
		)

		return list(set(assigned_employees) - set(not_working))

	def should_mark_attendance(self, employee: str, attendance_date: str) -> bool:
		"""Determines whether attendance should be marked on holidays or not"""
		from miyano_hrm.miyano_timekeeping.period_lock import is_period_locked

		if is_period_locked(employee, attendance_date):
			# Kỳ đã chốt công thì ĐÓNG BĂNG: auto-attendance lặng lẽ bỏ qua thay vì ném lỗi. Ném ở
			# đây là giết cả job `process_auto_attendance_for_all_shifts` cho mọi nhân viên còn lại,
			# chỉ vì một kỳ đã khoá — mà khoá vốn có nghĩa là "không đụng nữa", không phải "hỏng".
			return False

		if self.mark_auto_attendance_on_holidays:
			# no need to check if date is a holiday or not
			# since attendance should be marked on all days
			return True

		# Hỏi LỊCH TUẦN của ca, không hỏi Holiday List: sau khi tách, danh sách đó chỉ còn ngày lễ.
		return is_working_day(employee, attendance_date)

	def mark_absent_for_half_day_dates(self, employee):
		from miyano_hrm.miyano_timekeeping.period_lock import is_period_locked

		half_day_attendances = frappe.get_all(
			"Attendance",
			filters={
				"employee": employee,
				"status": "Half Day",
				"modify_half_day_status": 1,
				"attendance_date": ["<=", getdate(self.last_sync_of_checkin)],
			},
			fields=["name", "attendance_date", "leave_type"],
		)
		start_time = get_time(self.start_time)
		last_sync_of_checkin = get_datetime(self.last_sync_of_checkin)
		for attendance in half_day_attendances:
			timestamp = datetime.combine(attendance.attendance_date, start_time)
			shift_details = get_employee_shift(employee, timestamp, True)
			if (
				shift_details
				and shift_details.shift_type.name == self.name
				and shift_details.actual_end < last_sync_of_checkin
			):
				if is_period_locked(employee, attendance.attendance_date):
					# Kỳ đã chốt: `half_day_status` là thứ payroll đọc để trừ 0,5 ngày. Ép Absent ở
					# đây là đổi lương của một kỳ đã ký bằng `set_value`, không hook nào gác.
					continue

				if attendance.leave_type:
					# Nửa nghỉ theo đơn + nửa kia không lượt chấm = COI NHƯ ĐI LÀM (HR chốt 2026-07-28).
					# Ép Absent ở đây làm phiếu lương trừ thêm 0,5 ngày trong khi bảng công vẫn ghi đủ
					# công của mã 1/2P / 1/2K. Lượt chấm đến sau vẫn gộp vào nhờ cờ còn nguyên.
					continue

				if is_exempt_working_day(employee, attendance.attendance_date):
					# Nửa còn lại của người miễn chấm công là CÔNG, không phải vắng vì thiếu lượt
					# chấm. `get_half_absent_days` đọc `half_day_status` để trừ 0,5 → ép Absent ở đây
					# là trừ oan đúng nửa ngày.
					continue

				frappe.db.set_value(
					"Attendance",
					attendance.name,
					{"shift": self.name, "half_day_status": "Absent", "modify_half_day_status": 0},
				)
				frappe.get_doc(
					{
						"doctype": "Comment",
						"comment_type": "Comment",
						"reference_doctype": "Attendance",
						"reference_name": attendance.name,
						"content": frappe._(
							"Employee was marked Absent for other half due to missing Employee Checkins."
						),
					}
				).insert(ignore_permissions=True)

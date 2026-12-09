# Copyright (c) 2026, Miyano Việt Nam.
"""Lớp `Leave Application` của Miyano: ngày không phải đi làm theo lịch tuần, ngày công tự sinh không chặn đơn nghỉ.

Chuyển phần fork `0c2e5de` sửa TRONG lớp `LeaveApplication` (`hrms/hr/doctype/leave_application/leave_application.py`,
Task 11) sang lớp con, gắn bằng `override_doctype_class`. Hai phương thức này 15.64 không đổi so với 15.51, nên thân là
bản 15.64 cộng đúng chỗ fork sửa (mã băm ghim ở `test_leave_application_override.UPSTREAM_METHODS`):

- `update_attendance`: ngày không phải đi làm = ngoài lịch tuần + ngày lễ (`work_schedule.non_working_days_between`),
  không phải `get_holiday_dates_for_employee` (Holiday List trên production không có thứ Bảy, Chủ nhật — spec mục
  5.8). Đơn nghỉ không sinh ngày công cho ngày nghỉ tuần;
- `validate_attendance`: ngày công TỰ SINH của người miễn chấm công (`custom_auto_filled`) không chặn đơn nghỉ.

Hàm cấp module của file đó (`get_holidays`, `add_holidays`) vá ở `miyano_hrm/core_patches.py` (Task 6). Mã công ghi
lên ngày nghỉ và hai chốt của đơn nghỉ là `doc_events` (`miyano_timekeeping/leave_attendance_code.py`).
"""

import frappe
from frappe import _
from frappe.utils import formatdate, get_link_to_form, getdate
from hrms.hr.doctype.leave_application.leave_application import (
	AttendanceAlreadyMarkedError,
	LeaveApplication,
	daterange,
)

from miyano_hrm.miyano_timekeeping.work_schedule import non_working_days_between


class MiyanoLeaveApplication(LeaveApplication):
	def update_attendance(self):
		if self.status != "Approved":
			return

		holiday_dates = []
		if not frappe.db.get_value("Leave Type", self.leave_type, "include_holiday"):
			# Ngày không phải đi làm = ngoài lịch tuần + ngày lễ. Đơn nghỉ không sinh công cho T7/CN.
			holiday_dates = [
				str(d) for d in non_working_days_between(self.employee, self.from_date, self.to_date)
			]

		for dt in daterange(getdate(self.from_date), getdate(self.to_date)):
			date = dt.strftime("%Y-%m-%d")
			# check for existing attenadnce absent or if half day with half day status absent,
			attendance_name = frappe.db.exists(
				"Attendance",
				dict(
					employee=self.employee,
					attendance_date=date,
					docstatus=("!=", 2),
				),
			)
			# don't mark attendance for holidays
			# if leave type does not include holidays within leaves as leaves
			if date in holiday_dates:
				if attendance_name:
					# cancel and delete existing attendance for holidays
					attendance = frappe.get_doc("Attendance", attendance_name)
					attendance.flags.ignore_permissions = True
					if attendance.docstatus == 1:
						attendance.cancel()
					frappe.delete_doc("Attendance", attendance_name, force=1)
				continue

			self.create_or_update_attendance(attendance_name, date)

	def validate_attendance(self):
		filters = {
			"employee": self.employee,
			"attendance_date": ("between", [self.from_date, self.to_date]),
			"status": ("in", ["Present", "Work From Home"]),
			"docstatus": 1,
			"half_day_status": ("!=", "Absent"),
		}
		# Miyano: ngày công TỰ SINH của nhân viên miễn chấm công không phải bằng chứng đi làm — nó
		# là giá trị mặc định do máy điền. Chặn ở đây thì giám đốc không bao giờ xin nghỉ được, vì
		# ngày nào của họ cũng đã là Present. `update_attendance` sẽ ghi đè ngày đó theo đơn.
		if frappe.get_meta("Attendance").has_field("custom_auto_filled"):
			filters["custom_auto_filled"] = 0
		attendance_dates = frappe.get_all(
			"Attendance",
			filters=filters,
			fields=["name", "attendance_date"],
			order_by="attendance_date",
		)
		if attendance_dates:
			frappe.throw(
				_("Attendance for employee {0} is already marked for the following dates: {1}").format(
					self.employee,
					(
						"<br><ul><li>"
						+ "</li><li>".join(
							get_link_to_form("Attendance", a.name, label=formatdate(a.attendance_date))
							for a in attendance_dates
						)
						+ "</li></ul>"
					),
				),
				AttendanceAlreadyMarkedError,
			)

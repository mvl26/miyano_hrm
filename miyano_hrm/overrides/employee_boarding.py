# Copyright (c) 2026, Miyano Việt Nam.
"""Onboarding / Separation của Miyano: task theo lịch tuần, hoạt động không mô tả vẫn tạo được task.

Chuyển phần fork `0c2e5de` sửa `EmployeeBoardingController` (`hrms/controllers/employee_boarding_controller.py`,
Task 15). Lớp gốc là cha chung của `Employee Onboarding` và `Employee Separation`, nên hai lớp con
`MiyanoEmployeeOnboarding`, `MiyanoEmployeeSeparation` dùng chung mixin này. Upstream 15.64 không đổi file đó so
với 15.51.

- `update_if_holiday`: ngày của task đẩy sang NGÀY LÀM VIỆC kế tiếp theo lịch tuần (`work_schedule.is_working_day`),
  không hỏi Holiday List. Sau khi tách, Holiday List chỉ còn ngày lễ nên task sẽ rơi vào thứ Bảy (spec mục 5.8).
  Đơn chưa gắn nhân viên (onboarding: người chưa thành nhân viên) thì giữ cách cũ theo `holiday_list`; chưa khai
  lịch tuần thì giữ ngày đã tính, không chặn onboarding;
- `create_task_and_notify_user`: `Task.description` bắt buộc ở Miyano, nên hoạt động bỏ trống mô tả làm vỡ cả quy
  trình. Lấy tên hoạt động làm mô tả thay thế.
"""

import frappe
from erpnext.setup.doctype.holiday_list.holiday_list import is_holiday
from frappe.utils import add_days
from hrms.hr.doctype.employee_onboarding.employee_onboarding import EmployeeOnboarding
from hrms.hr.doctype.employee_separation.employee_separation import EmployeeSeparation

from miyano_hrm.miyano_timekeeping.work_schedule import WorkScheduleNotConfigured, is_working_day

# Chặn vòng lặp vô hạn nếu lịch khai sai thành không có ngày làm việc nào.
MAX_SKIPPED_DAYS = 14


class MiyanoEmployeeBoardingMixin:
	def update_if_holiday(self, date, holiday_list):
		employee = self.get("employee")
		if not employee:
			while is_holiday(holiday_list, date):
				date = add_days(date, 1)
			return date

		try:
			skipped = 0
			while not is_working_day(employee, date) and skipped < MAX_SKIPPED_DAYS:
				date = add_days(date, 1)
				skipped += 1
		except WorkScheduleNotConfigured:
			pass  # chưa khai lịch -> đừng chặn onboarding, cứ giữ ngày đã tính
		return date

	def create_task_and_notify_user(self):
		# Thân hàm gốc nằm giữa vòng lặp nên không chen vào được: điền mô tả thay thế lên dòng hoạt động trước khi gọi,
		# trả lại ngay sau đó. Dòng hoạt động không được lưu trong hàm gốc (chỉ `db_set("task")`), nên mô tả tạm không
		# lọt xuống DB.
		filled = []  # (dòng hoạt động, mô tả gốc)
		for activity in self.activities:
			if not activity.task and not activity.description:
				filled.append((activity, activity.description))
				activity.description = activity.activity_name
		try:
			return super().create_task_and_notify_user()
		finally:
			for activity, original in filled:
				activity.description = original


class MiyanoEmployeeOnboarding(MiyanoEmployeeBoardingMixin, EmployeeOnboarding):
	pass


class MiyanoEmployeeSeparation(MiyanoEmployeeBoardingMixin, EmployeeSeparation):
	pass

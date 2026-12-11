# Copyright (c) 2026, Miyano Việt Nam.
"""Endpoint lịch của `hrms` thay bằng `override_whitelisted_methods` (Task 6, spec mục 5.4 và 5.8).

Hai endpoint dưới đây chỉ được gọi qua HTTP (`/api/method/...`), không hàm Python nào của `hrms` hay
`erpnext` gọi chúng, nên dùng hook (bậc 2) thay cho `CorePatch` (bậc 3):

- `hrms.api.get_holidays_for_employee`: mục *Upcoming Holidays* của PWA (`Holidays.vue`);
- `hrms.hr.doctype.attendance.attendance.get_unmarked_days`: hộp thoại *Mark Attendance*
  (`attendance_list.js`).

Mỗi hàm chép NGUYÊN thân hàm của `hrms` v15.64.12, kể cả kiểm quyền, rồi áp đúng phần fork `0c2e5de`
sửa. hrms 16.60.3 thêm chú thích kiểu cho tham số của `get_unmarked_days` (frappe v16 kiểm kiểu tham số của
endpoint theo chú thích): đã chép sang. Phần đọc Holiday List v16 đổi thì không chép, vì endpoint đọc lịch tuần. Mã băm của hàm gốc được chụp trong
`miyano_hrm/miyano_timekeeping/tests/test_holiday_list_readers.py::OVERRIDDEN_UPSTREAM`: nâng `hrms` mà
hàm gốc đổi thì test đỏ, phải chép phần mới sang đây.
"""

from datetime import date

import frappe
from frappe.query_builder import Order
from frappe.utils import add_days, cint, getdate, strip_html

from miyano_hrm.miyano_timekeeping.work_schedule import holiday_list_for, non_working_days_between


@frappe.whitelist()
def get_holidays_for_employee(employee: str) -> list[dict]:
	"""Ngày NGHỈ LỄ sắp tới cho mục *Upcoming Holidays* của PWA.

	Ngữ nghĩa GIỮ NGUYÊN: đây là "ngày lễ", không phải "ngày nghỉ", nên vẫn lọc `weekly_off = 0`.
	Chỉ đổi cách tìm danh sách (fork `0c2e5de`): đi qua `holiday_list_for` để lấy đúng lịch của năm
	đang hỏi, vì mỗi năm một Holiday List.
	"""
	frappe.has_permission("Employee", "read", employee, throw=True)

	holiday_list = holiday_list_for(employee, frappe.utils.today())
	if not holiday_list:
		return []

	Holiday = frappe.qb.DocType("Holiday")
	holidays = (
		frappe.qb.from_(Holiday)
		.select(Holiday.name, Holiday.holiday_date, Holiday.description)
		.where((Holiday.parent == holiday_list) & (Holiday.weekly_off == 0))
		.orderby(Holiday.holiday_date, order=Order.asc)
	).run(as_dict=True)

	for holiday in holidays:
		holiday["description"] = strip_html(holiday["description"] or "").strip()

	return holidays


@frappe.whitelist()
def get_unmarked_days(
	employee: str, from_date: str | date, to_date: str | date, exclude_holidays: str | int = 0
) -> list:
	"""Ngày chưa chấm công của nhân viên, cho hộp thoại *Mark Attendance*.

	Fork `0c2e5de`: `exclude_holidays` loại ngày KHÔNG phải đi làm (nghỉ tuần + lễ) chứ không phải
	"dòng trong Holiday List". Holiday List chỉ còn ngày lễ, nên đọc nó thì hộp thoại CHỦ ĐỘNG gợi ý
	T7/CN là ngày chưa chấm và HR rất dễ chấm nhầm một ngày công vào cuối tuần. Ngày `Làm bù` vẫn xuất
	hiện: nó là ngày công, thiếu bản ghi là thiếu thật.
	"""
	frappe.has_permission("Employee", "read", employee, throw=True)
	joining_date, relieving_date = frappe.get_cached_value(
		"Employee", employee, ["date_of_joining", "relieving_date"]
	)

	from_date = max(getdate(from_date), joining_date or getdate(from_date))
	to_date = min(getdate(to_date), relieving_date or getdate(to_date))

	records = frappe.get_all(
		"Attendance",
		fields=["attendance_date", "employee"],
		filters=[
			["attendance_date", ">=", from_date],
			["attendance_date", "<=", to_date],
			["employee", "=", employee],
			["docstatus", "!=", 2],
		],
	)

	marked_days = [getdate(record.attendance_date) for record in records]

	if cint(exclude_holidays):
		marked_days.extend(non_working_days_between(employee, from_date, to_date))

	unmarked_days = []

	while from_date <= to_date:
		if from_date not in marked_days:
			unmarked_days.append(from_date)

		from_date = add_days(from_date, 1)

	return unmarked_days

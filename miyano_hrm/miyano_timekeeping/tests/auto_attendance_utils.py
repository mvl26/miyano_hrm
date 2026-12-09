# Copyright (c) 2026, Miyano Việt Nam.
"""Dựng cảnh chấm công tự động cho test của Task 8 (Shift Type, Employee Checkin, miễn chấm công).

Chỉ DỰNG DỮ LIỆU, không assert. Mọi mốc ở năm 2099 (không đụng dữ liệu thật, không nằm trong Holiday List
nào của site), tuần mẫu:

=========  ====  ====  ====  ====  ====  ====  ====
2099-06    T5    T6    T7    CN    T2    T3    T4
ngày       11    12    13    14    15    16    17
=========  ====  ====  ====  ====  ====  ====  ====

Lịch tuần khai thẳng trên ca (`custom_working_days`), nên test không phụ thuộc lịch mặc định của công ty
(`miyano2` chưa khai, xem `docs/cho-nguoi-dung.md` N5). Holiday List của nhân viên KHÔNG có dòng cuối tuần,
đúng như production sau patch `remove_weekly_off_from_holiday_list` (spec mục 5.8).
"""

import frappe
from frappe.utils import get_datetime, getdate

from miyano_hrm.tests.work_calendar_fixture import MON_TO_FRI, set_weekday_rows

THURSDAY, FRIDAY, SATURDAY, SUNDAY, MONDAY, TUESDAY, WEDNESDAY = (
	getdate(f"2099-06-{d}") for d in (11, 12, 13, 14, 15, 16, 17)
)
HOLIDAY_LIST = "_Test Lich Le Khong Cuoi Tuan 2099"


def holiday_list_2099(holidays=()) -> str:
	"""Holiday List cả năm 2099 chỉ có ngày lễ truyền vào, KHÔNG có thứ Bảy / Chủ nhật."""
	if frappe.db.exists("Holiday List", HOLIDAY_LIST):
		frappe.delete_doc("Holiday List", HOLIDAY_LIST, force=True, ignore_permissions=True)
	return (
		frappe.get_doc(
			{
				"doctype": "Holiday List",
				"holiday_list_name": HOLIDAY_LIST,
				"from_date": "2099-01-01",
				"to_date": "2099-12-31",
				"holidays": [
					{"holiday_date": getdate(d), "description": "Lễ test", "weekly_off": 0} for d in holidays
				],
			}
		)
		.insert(ignore_permissions=True)
		.name
	)


def auto_shift(name: str, working_days=MON_TO_FRI, **values):
	"""Ca bật chấm công tự động, 08:00-17:00, lịch tuần khai trên ca. `values` ghi đè cấu hình ca."""
	if not frappe.db.exists("Shift Type", name):
		frappe.get_doc(
			{"doctype": "Shift Type", "__newname": name, "start_time": "08:00:00", "end_time": "17:00:00"}
		).insert(ignore_permissions=True)
	set_weekday_rows(name, "Shift Type", "custom_working_days", working_days)
	config = {
		"enable_auto_attendance": 1,
		"determine_check_in_and_check_out": "Alternating entries as IN and OUT during the same shift",
		"working_hours_calculation_based_on": "First Check-in and Last Check-out",
		"begin_check_in_before_shift_start_time": 60,
		"allow_check_out_after_shift_end_time": 60,
		"mark_auto_attendance_on_holidays": 0,
		"working_hours_threshold_for_absent": 0,
		"working_hours_threshold_for_half_day": 0,
		"process_attendance_after": THURSDAY,
		"last_sync_of_checkin": get_datetime(f"{TUESDAY} 23:00:00"),
		**values,
	}
	frappe.db.set_value("Shift Type", name, config)
	frappe.clear_document_cache("Shift Type", name)
	return frappe.get_doc("Shift Type", name)


def assign_shift(employee: str, shift: str, start, end=None) -> str:
	doc = frappe.get_doc(
		{
			"doctype": "Shift Assignment",
			"employee": employee,
			"shift_type": shift,
			"start_date": getdate(start),
			"end_date": getdate(end) if end else None,
			"company": frappe.db.get_value("Employee", employee, "company"),
		}
	)
	doc.insert(ignore_permissions=True)
	doc.submit()
	return doc.name


def punch(employee: str, when, log_type=None):
	return frappe.get_doc(
		{
			"doctype": "Employee Checkin",
			"employee": employee,
			"time": get_datetime(when),
			"log_type": log_type,
		}
	).insert(ignore_permissions=True)


def statuses(employee: str) -> dict:
	"""{ngày: status} của mọi Attendance chưa huỷ của nhân viên."""
	return {
		getdate(r.attendance_date): r.status
		for r in frappe.get_all(
			"Attendance",
			filters={"employee": employee, "docstatus": ["<", 2]},
			fields=["attendance_date", "status"],
		)
	}

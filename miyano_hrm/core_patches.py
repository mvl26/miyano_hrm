# Copyright (c) 2026, Miyano Việt Nam.

"""Vá hàm lõi `hrms` bản gốc, bậc 3 của thang thay sửa lõi (xem CLAUDE.md).

Chỉ dùng khi cấu hình (bậc 1) và hook (bậc 2) không làm được. Mỗi bản vá CHÈN đúng các dòng cần
thiết vào mã nguồn hàm gốc:

1. lấy mã nguồn hàm gốc (``inspect.getsource``) và so sha256 với mã băm đã xem lại trên `hrms` của nhánh
   (`develop`: v15.64.12; `fix/loi-v16`: 16.60.3). Khác mã băm (nâng `hrms`, ai đó sửa lõi) thì KHÔNG vá
   và ghi lỗi: người nâng cấp phải đọc lại hàm gốc, sửa đoạn neo rồi cập nhật mã băm;
2. thay từng đoạn neo, mỗi đoạn phải có đúng một lần trong hàm, bằng đoạn mới;
3. biên dịch lại trong không gian tên của module gốc (cùng import, cùng hằng) rồi gắn đè lên
   module hoặc lớp, và lên các module đã import thẳng tên hàm (``also_bound_in``).

Mỗi bản vá phải có test khẳng định hành vi sau khi vá (đặt cạnh nghiệp vụ của nó, ví dụ
``miyano_hrm/miyano_timekeeping/tests/``). ``test_registered_patches_match_upstream_hash`` kiểm mã băm của
mọi bản vá. Bản vá của một task nằm chung một khối, có dòng chú thích đầu khối.

Hàm có ``@frappe.whitelist()`` cũng vá được: mã nguồn gồm cả decorator nên bản biên dịch lại được đăng
ký whitelist như hàm gốc.

``apply()`` chạy lại nhiều lần không sao. Hook ``before_request``, ``before_job`` và
``before_tests`` của app gọi nó. Lệnh chạy tay (``bench execute``, ``bench console``) không qua
các hook đó: gọi ``miyano_hrm.core_patches.apply()`` trước.

**Hàm được xếp hàng làm job RQ phải vá tại chỗ** (``in_place=True``). Ở worker, ``execute_job`` của frappe
có hàm trong tay TRƯỚC khi chạy hook ``before_job``: đối tượng hàm được bỏ pickle theo tên module, chuỗi
đường dẫn được ``frappe.get_attr``. Gắn đè tên trên module lúc đó không tới được tham chiếu job đang giữ,
nên job chạy mã gốc (ví dụ ``frappe.enqueue(create_salary_slips_for_employees, ...)`` của Payroll Entry
hơn 30 nhân viên). Bản vá tại chỗ còn thay ``__code__`` của chính hàm gốc (cùng globals, hàm cấp module
không có closure), nên mọi tham chiếu lấy trước ``apply()`` cũng chạy mã đã vá. Mã băm vẫn đo trên mã nguồn
gốc trong tệp. Gỡ bản vá (test) bằng ``restore()``, đừng chỉ gán lại tên: mã của hàm gốc cũng phải trả lại.
``test_job_entry_points_are_patched_in_place`` dò các chỗ ``enqueue`` trong ``hrms`` và app để nhắc cờ này.

**Bản vá không áp được phải lộ ra sau ``migrate``.** ``apply()`` chỉ chạy trong request và job, lỗi của nó chỉ ghi
``FAILED`` và stderr của tiến trình web/worker. Hook ``after_migrate`` ``check_after_migrate()`` kiểm lại mọi bản vá
trên mã đang cài (mã băm, đoạn neo, hàm còn không): có bản vá hỏng thì ghi một Error Log (tiêu đề
``CHECK_ERROR_TITLE``) và in một dòng cảnh báo to, nhưng KHÔNG raise, để không làm hỏng ``migrate`` của production.
"""

import ast
import hashlib
import importlib
import inspect
import sys
import textwrap
from dataclasses import dataclass, field

from frappe import N_

# Chữ người xem thấy trong mã thay của các bản vá dưới đây: nằm trong chuỗi nguồn nên bộ trích không đọc được. Đánh dấu ở
# đây để `bench generate-pot-file` đưa vào `main.pot` (`test_messages_in_patched_code_are_marked` giữ danh sách đủ).
PATCHED_CODE_MESSAGES = (
	N_("Day Off"),
	N_("Day Type"),
	N_("Public Holiday"),
	N_("Weekend Off"),
)


@dataclass(frozen=True)
class CorePatch:
	key: str
	module: str
	attr: str  # "ham" hoặc "Lop.phuong_thuc"
	sha256: str  # mã nguồn hàm gốc, hrms 16.60.3 (nhánh fix/loi-v16)
	edits: tuple[tuple[str, str], ...]  # (đoạn neo, đoạn thay), đoạn neo có đúng một lần
	reason: str
	also_bound_in: tuple[str, ...] = field(default_factory=tuple)
	in_place: bool = False  # hàm là đích job RQ: thay cả mã của hàm gốc (docstring module)


PATCHES: tuple[CorePatch, ...] = (
	# --- Task 6: lịch làm việc tách khỏi Holiday List (spec mục 5.8, inventory mục 4) ---
	CorePatch(
		key="api_get_holidays_for_calendar",
		module="hrms.api",
		attr="get_holidays_for_calendar",
		sha256="b102d87ef0fff09f0f47b7e357c50448fad645d4cb866c130c8acba8f1d2599d",
		edits=(
			(
				"""\
	from hrms.utils.holiday_list import get_holiday_dates_between_range

	return get_holiday_dates_between_range(
		employee, from_date, to_date, raise_exception_for_holiday_list=False
	)""",
				"""\
	# Miyano (fork 0c2e5de): Holiday List chỉ còn ngày lễ, nghỉ tuần đến từ lịch của ca
	from miyano_hrm.miyano_timekeeping.work_schedule import non_working_days_between

	return sorted(non_working_days_between(employee, from_date, to_date))""",
			),
		),
		reason="Lịch chấm công PWA tô ngày KHÔNG phải đi làm (nghỉ tuần + lễ), không chỉ dòng Holiday (fork 0c2e5de).",
	),
	CorePatch(
		key="attendance_add_holidays",
		module="hrms.hr.doctype.attendance.attendance",
		attr="add_holidays",
		sha256="78e845ae0a981dcd406e8ca33ff44a8efa552e449faa211c5899df767f367a3c",
		edits=(
			(
				"""\
	holidays = get_holidays_for_employee(employee, start, end)
	if not holidays:
		return

	for holiday in holidays:
		events.append(
			{
				"doctype": "Holiday",
				"attendance_date": holiday.holiday_date,
				"title": _("Holiday") + ": " + cstr(holiday.description),
				"name": holiday.name,
				"allDay": 1,
			}
		)""",
				"""\
	# Miyano (fork 0c2e5de): ngày KHÔNG phải đi làm = nghỉ tuần CỘNG ngày lễ. Đọc dòng `Holiday`
	# là chỉ còn ngày lễ, calendar mất sạch cuối tuần. Ngày lễ vẫn gọi tên riêng vì có lương.
	from miyano_hrm.miyano_timekeeping.work_schedule import non_working_days_between, public_holidays_between

	if not employee:
		return

	rest_and_holidays = non_working_days_between(employee, start, end)
	if not rest_and_holidays:
		return
	holidays = public_holidays_between(employee, start, end)

	for day in sorted(rest_and_holidays):
		is_holiday = day in holidays
		events.append(
			{
				"doctype": "Holiday",
				"attendance_date": day,
				"title": _("Public Holiday") if is_holiday else _("Day Off"),
				"name": f"work-schedule::{day}",
				"allDay": 1,
			}
		)""",
			),
		),
		reason="Calendar của Attendance phủ cả ngày nghỉ tuần, gọi tên riêng ngày lễ (fork 0c2e5de).",
	),
	CorePatch(
		key="leave_application_get_holidays",
		module="hrms.hr.doctype.leave_application.leave_application",
		attr="get_holidays",
		sha256="22ccfc2343bce50655f8c36724d879a43d6cefaa4f0a7e899067917c65106262",
		edits=(
			(
				"""\
	holidays = get_holiday_dates_between_range(employee, from_date, to_date)
	return len(holidays)""",
				"""\
	# Miyano (fork 0c2e5de): số ngày KHÔNG phải đi làm giữa hai mốc, ngoài lịch tuần CỘNG ngày lễ. Con số này bị
	# trừ khỏi số ngày phép của đơn nên phải gồm cả ngày nghỉ tuần. Holiday List chỉ còn ngày lễ, đếm dòng Holiday
	# thì đơn nghỉ từ thứ Sáu tới thứ Hai ăn 4 ngày phép thay vì 2. Lịch được phân giải THEO NGÀY trong
	# `work_schedule` (mỗi năm một Holiday List). Bước kiểm quyền của v16 ở trên giữ nguyên.
	from miyano_hrm.miyano_timekeeping.work_schedule import non_working_days_between

	return len(non_working_days_between(employee, from_date, to_date))""",
			),
		),
		reason="Số ngày trừ khỏi đơn nghỉ gồm cả ngày nghỉ tuần: đơn T6→T2 tính 2 ngày, không phải 4 (fork 0c2e5de).",
	),
	CorePatch(
		key="leave_application_add_holidays",
		module="hrms.hr.doctype.leave_application.leave_application",
		attr="add_holidays",
		sha256="d09dc14b0acbe6db23f7989064a3ee16f0d3dcc1bb37b2c478fe19a6ab9ba993",
		edits=(
			(
				"""\
	from hrms.hr.utils import get_holidays_for_employee

	for holiday in get_holidays_for_employee(employee, start, end, raise_exception=False):
		events.append(
			{
				"doctype": "Holiday",
				"from_date": holiday.holiday_date,
				"to_date": holiday.holiday_date,
				"title": _("Holiday") + ": " + cstr(holiday.description),
				"name": holiday.name,
				"allDay": 1,
			}
		)""",
				"""\
	# Miyano (fork 0c2e5de): ngày KHÔNG phải đi làm = nghỉ tuần CỘNG ngày lễ. Không thấy cuối tuần
	# trên lịch thì người xin nghỉ dễ chọn nhầm khoảng. Ngày lễ vẫn gọi tên riêng vì có lương.
	from miyano_hrm.miyano_timekeeping.work_schedule import non_working_days_between, public_holidays_between

	off_days = non_working_days_between(employee, start, end)
	if not off_days:
		return
	holidays = public_holidays_between(employee, start, end)

	for day in sorted(off_days):
		events.append(
			{
				"doctype": "Holiday",
				"from_date": day,
				"to_date": day,
				"title": _("Public Holiday") if day in holidays else _("Day Off"),
				"name": f"work-schedule::{day}",
				"allDay": 1,
			}
		)""",
			),
		),
		reason="Calendar của Đơn nghỉ phủ cả ngày nghỉ tuần, gọi tên riêng ngày lễ (fork 0c2e5de).",
	),
	CorePatch(
		key="employees_working_on_a_holiday_get_columns",
		module="hrms.hr.report.employees_working_on_a_holiday.employees_working_on_a_holiday",
		attr="get_columns",
		sha256="969c8af680b316c22e4f90b8827de51ade723fd9060cb6a8d3c65195579c8c70",
		edits=(
			(
				"""\
			"label": _("Holiday"),
""",
				"""\
			"label": _("Day Type"),
""",
			),
		),
		reason="Cột cuối của báo cáo gọi tên loại ngày (nghỉ cuối tuần / nghỉ lễ), không phải mô tả ngày lễ (fork 0c2e5de).",
	),
	CorePatch(
		key="employees_working_on_a_holiday_get_data",
		module="hrms.hr.report.employees_working_on_a_holiday.employees_working_on_a_holiday",
		attr="get_data",
		sha256="27f6decc793eb579250f4e21267f3fe406b419d36a95d8fca12780ab353749ee",
		edits=(
			(
				"""\
	employees = frappe.get_list("Employee", filters=employee_filters, fields=["name", "company"])
	holiday_list_ranges = get_holiday_list_ranges_for_employees(
		{employee.name: employee.company for employee in employees}, filters.from_date, filters.to_date
	)
	holiday_map = {
		(employee, getdate(holiday.holiday_date)): holiday
		for employee, holidays in get_holidays_in_ranges_map(holiday_list_ranges).items()
		for holiday in holidays
		if not filters.holiday_list or holiday.parent == filters.holiday_list
	}
	if not holiday_map:
		return []

	Attendance = frappe.qb.DocType("Attendance")
	attendance = (
		frappe.qb.from_(Attendance)
		.select(Attendance.employee, Attendance.employee_name, Attendance.attendance_date, Attendance.status)
		.where(Attendance.employee.isin(list({employee for employee, _ in holiday_map})))
		.where(Attendance.attendance_date[filters.from_date : filters.to_date])
		.where(Attendance.status.notin(["Absent", "On Leave"]))
		.where(Attendance.docstatus == 1)
		.orderby(Attendance.employee)
		.orderby(Attendance.attendance_date)
	).run(as_dict=True)

	return [
		[row.employee, row.employee_name, row.attendance_date, row.status, holiday.description]
		for row in attendance
		if (holiday := holiday_map.get((row.employee, getdate(row.attendance_date))))
	]""",
				"""\
	# Miyano (fork 0c2e5de): ai đã đi làm vào ngày KHÔNG phải đi làm, nghỉ cuối tuần lẫn ngày lễ. Bản gốc nối
	# Attendance với dòng `Holiday`. Holiday List chỉ còn ngày lễ, nối như vậy là chỉ còn thấy người đi làm NGÀY LỄ,
	# mà công dụng chính của báo cáo là trả lời "ai đang đi làm cuối tuần". Hỏi `work_schedule` và gọi tên rõ từng
	# loại ngày. Bộ lọc `holiday_list` không còn tác dụng, như ở fork. Thứ tự dòng như v16: theo nhân viên, rồi ngày.
	from miyano_hrm.miyano_timekeeping.work_schedule import non_working_days_between, public_holidays_between

	data = []
	for employee in frappe.get_list("Employee", filters=employee_filters, pluck="name", order_by="name asc"):
		off_days = non_working_days_between(employee, filters.from_date, filters.to_date)
		if not off_days:
			continue
		holidays = public_holidays_between(employee, filters.from_date, filters.to_date)

		rows = frappe.get_all(
			"Attendance",
			filters=[
				["employee", "=", employee],
				["attendance_date", "between", [filters.from_date, filters.to_date]],
				["status", "not in", ["Absent", "On Leave"]],
				["docstatus", "=", 1],
			],
			fields=["employee", "employee_name", "attendance_date", "status"],
			order_by="attendance_date asc",
		)
		for r in rows:
			day = getdate(r.attendance_date)
			if day not in off_days:
				continue
			kind = _("Public Holiday") if day in holidays else _("Weekend Off")
			data.append([r.employee, r.employee_name, r.attendance_date, _(r.status), kind])

	return data""",
			),
		),
		reason="Báo cáo tìm người đi làm vào ngày KHÔNG phải đi làm: nghỉ tuần theo ca lẫn ngày lễ (fork 0c2e5de).",
	),
	# --- Task 8: chấm công tự động, hàm cấp module của `employee_checkin.py` (lớp ở `overrides/`) ---
	# Đoạn thứ hai của `mark_attendance_and_link_log` (Task 11): sau `frappe.db.set_value` của nhánh gộp nửa ngày,
	# ngày có `attendance_request` thì `set_attendance_request_code` dựng lại mã buổi, số công, ăn trưa, giờ làm.
	CorePatch(
		key="employee_checkin_mark_attendance_and_link_log",
		module="hrms.hr.doctype.employee_checkin.employee_checkin",
		attr="mark_attendance_and_link_log",
		sha256="8ff6b6599e1763798817fe4299a5624f3907b8ea39a11e5c7636253ba75ff188",
		edits=(
			(
				"""\
		attendance = create_or_update_attendance(""",
				"""\
		# Miyano (fork 0c2e5de): v16 dời nhánh gộp nửa ngày sang `create_or_update_attendance`; luật Miyano đặt ở đây để
		# trạng thái đổi trước cả bước ghi lẫn bước ghi chú "marked Absent" bên dưới, như v15.
		half_day = get_existing_half_day_attendance(employee, attendance_date)
		if half_day and half_day.leave_type and attendance_status == "Absent":
			# Nửa còn lại của ngày nghỉ theo đơn. Ngưỡng VẮNG của ca đặt cho CẢ ngày (nửa buổi tối đa ~4h), nên
			# chấm muộn / về sớm ở nửa này không được lật thành Absent: phiếu lương sẽ trừ 0,5 trong khi mã 1/2P
			# vẫn ghi đủ công (HR chốt 2026-11-03: mã công là chuẩn). Thiếu giờ để bước soát công bắt.
			attendance_status = "Present"

		attendance = create_or_update_attendance(""",
			),
			(
				"""\
		update_attendance_in_checkins(log_names, attendance.name)""",
				"""\
		if half_day and half_day.attendance_request:
			# Miyano (fork 0c2e5de): nửa kia vừa đổi → mã buổi, số công, ăn trưa, giờ làm phải dựng lại
			# theo Yêu cầu chấm công của ngày đó (Task 11).
			from miyano_hrm.miyano_timekeeping.attendance_request_miyano import (
				set_attendance_request_code,
			)

			set_attendance_request_code(frappe.get_doc("Attendance Request", half_day.attendance_request))

		update_attendance_in_checkins(log_names, attendance.name)""",
			),
		),
		reason=(
			"Lượt chấm thiếu giờ ở nửa đi làm của ngày nghỉ nửa buổi không lật nửa đó thành Absent; lượt chấm gộp vào "
			"ngày của Yêu cầu chấm công thì dựng lại mã công theo đơn (fork 0c2e5de)."
		),
		also_bound_in=("hrms.hr.doctype.shift_type.shift_type",),
	),
	CorePatch(
		key="employee_checkin_get_existing_half_day_attendance",
		module="hrms.hr.doctype.employee_checkin.employee_checkin",
		attr="get_existing_half_day_attendance",
		sha256="e5a692912b9fc3695cc38328a94a9f3444c5c99b351d8ed703ffd9c4f91851e2",
		edits=(
			(
				"""\
	if attendance_name:
		attendance_doc = frappe.get_doc("Attendance", attendance_name)""",
				"""\
	# Miyano (fork 0c2e5de): ngày nửa buổi do Yêu cầu chấm công sinh ra (sáng ra ngoài) mà chưa có lượt
	# chấm. Lượt chấm chiều về sau phải GỘP vào đúng ngày đó như nửa ngày nghỉ phép ở trên — không thì nó
	# đâm vào bản ghi đã có, bị bỏ qua, và buổi chiều đã làm mãi mãi là `K` không lương.
	attendance_name = attendance_name or frappe.db.exists(
		"Attendance",
		{
			"employee": employee,
			"attendance_date": attendance_date,
			"status": "Half Day",
			"docstatus": 1,
			"attendance_request": ("is", "set"),
			"in_time": ("is", "not set"),
		},
	)

	if attendance_name:
		attendance_doc = frappe.get_doc("Attendance", attendance_name)""",
			),
		),
		reason="Lượt chấm về sau gộp vào ngày nửa buổi do Yêu cầu chấm công sinh (fork 0c2e5de).",
	),
	# --- Task 9: report chuẩn `Monthly Attendance Sheet` — cột giờ làm net, định mức, chênh lệch ---
	# Phần tính nằm ở `miyano_timekeeping/monthly_attendance_sheet_hours.py`; bộ lọc "Working Hours By" do
	# `public/js/monthly_attendance_sheet.js` chèn. Hai hàm chỉ được gọi qua module (Frappe tra `execute` lúc
	# chạy report, `set_defaults_for_summarized_view` gọi `get_columns` qua globals) nên không cần `also_bound_in`.
	CorePatch(
		key="monthly_attendance_sheet_get_columns",
		module="hrms.hr.report.monthly_attendance_sheet.monthly_attendance_sheet",
		attr="get_columns",
		sha256="3aa8e5b72ca8f8705910a1f295d9f5da242b237cdfc7ddbbc0d17e28b1eb5500",
		edits=(
			(
				"""\
		columns.extend(get_columns_for_days(filters))

	return columns""",
				"""\
		columns.extend(get_columns_for_days(filters))

	# Miyano (fork 0c2e5de): cột tổng giờ làm net (từng tuần nếu xem theo tuần), giờ định mức, chênh lệch
	from miyano_hrm.miyano_timekeeping.monthly_attendance_sheet_hours import get_working_hours_columns

	columns.extend(get_working_hours_columns(filters))

	return columns""",
			),
		),
		reason="Report chuẩn có thêm cột giờ làm net, giờ định mức, chênh lệch ở cuối (fork 0c2e5de).",
	),
	CorePatch(
		key="monthly_attendance_sheet_execute",
		module="hrms.hr.report.monthly_attendance_sheet.monthly_attendance_sheet",
		attr="execute",
		sha256="c3ad6780a5c0224cba86c845c7b508ec071b3b05ee216664d58cbe3f7c36cd99",
		edits=(
			(
				"""\
	data = get_data(filters, attendance_map)
""",
				"""\
	data = get_data(filters, attendance_map)
	# Miyano (fork 0c2e5de): giờ làm net, giờ định mức theo ca + lịch làm việc, chênh lệch trên từng dòng
	# nhân viên (xem chi tiết lẫn tổng hợp)
	from miyano_hrm.miyano_timekeeping.monthly_attendance_sheet_hours import set_working_hours

	set_working_hours(filters, data)
""",
			),
		),
		reason="Report chuẩn điền giờ làm net, giờ định mức, chênh lệch cho từng dòng nhân viên (fork 0c2e5de).",
	),
	# --- Task 13: lương MVL (Payroll Entry, báo cáo Income Tax Deductions) ---
	CorePatch(
		key="payroll_entry_get_filtered_employees",
		module="hrms.payroll.doctype.payroll_entry.payroll_entry",
		attr="get_filtered_employees",
		sha256="baef1bb11cd4f384cd13726a69ed6bab2e9bbdd90e38ac8a00809ffa540f9595",
		edits=(
			(
				"""\
			& (Employee.status != "Inactive")
""",
				"""\
			# Miyano (fork 0c2e5de): chỉ lập lương cho người ĐANG làm việc. Bản gốc chỉ trừ `Inactive` nên
			# người đã `Left` (nghỉ việc) hoặc `Suspended` (đình chỉ) mà chưa điền ngày nghỉ việc vẫn được lập
			# phiếu. Nhánh `relieving_date` phải giữ: nghỉ việc giữa kỳ thì những ngày đã làm vẫn phải trả
			# (điều kiện `relieving_date >= start_date` ngay dưới lo phần giới hạn kỳ).
			& ((Employee.status == "Active") | (Employee.relieving_date.isnotnull()))
""",
			),
		),
		reason="Payroll Entry chỉ lấy người đang làm việc hoặc nghỉ việc trong kỳ, không lấy người Left/Suspended chưa có ngày nghỉ việc (fork 0c2e5de).",
	),
	CorePatch(
		key="payroll_entry_remove_payrolled_employees",
		module="hrms.payroll.doctype.payroll_entry.payroll_entry",
		attr="remove_payrolled_employees",
		sha256="3688c3cc26a3f7dfd5288818a6e9149ca35fd41a1025ea04061a2d0fe4d8b33e",
		edits=(
			(
				"""\
			& (SalarySlip.start_date == start_date)
			& (SalarySlip.end_date == end_date)
""",
				"""\
			# Miyano (fork 0c2e5de): phiếu nằm trong kỳ, kể cả 2 phiếu đoạn của tháng tách
			# (`MiyanoPayrollEntry.validate_existing_salary_slips`)
			& (SalarySlip.start_date >= start_date)
			& (SalarySlip.end_date <= end_date)
""",
			),
		),
		reason="Người đã có phiếu submit trong kỳ (kể cả 2 phiếu đoạn thử việc / chính thức) không được lấy lại vào Payroll Entry (fork 0c2e5de).",
	),
	CorePatch(
		key="payroll_entry_create_salary_slips_for_employees",
		module="hrms.payroll.doctype.payroll_entry.payroll_entry",
		attr="create_salary_slips_for_employees",
		sha256="0a0e39a261d1bf7e49e9d5f611c444f201251a514da4f097dadcd4ea34d3eadb",
		edits=(
			(
				"""\
			frappe.get_doc(slip_args).insert()
""",
				"""\
			from miyano_hrm.miyano_payroll.probation_split import segments

			# Miyano (fork 0c2e5de): tháng chuyển thử việc → chính thức giữa kỳ lập 2 phiếu thật, mỗi đoạn một
			# phiếu (`miyano_payroll/probation_split.py`). Mỗi phiếu một dict riêng, `slip_args` giữ ngày kỳ.
			start, end = slip_args["start_date"], slip_args["end_date"]
			for start_date, end_date in segments(emp, start, end) or [(start, end)]:
				frappe.get_doc({**slip_args, "start_date": start_date, "end_date": end_date}).insert()
""",
			),
		),
		reason="Payroll Entry lập 2 phiếu cho tháng chuyển thử việc → chính thức giữa kỳ (fork 0c2e5de).",
		# `PayrollEntry.create_salary_slips` xếp hàng chính hàm này (hơn 30 nhân viên hoặc cờ
		# `enqueue_payroll_entry`): job giữ hàm gốc từ trước `before_job`
		in_place=True,
	),
	CorePatch(
		key="income_tax_deductions_execute",
		module="hrms.payroll.report.income_tax_deductions.income_tax_deductions",
		attr="execute",
		sha256="70bb354463d3edcbdef30ce986ca4e7e41bd1d42784b7f7e542aef4897f8e6df",
		edits=(
			(
				"""\
	is_indian_company = erpnext.get_region(filters.get("company")) == "India"
""",
				"""\
	# Miyano (fork 0c2e5de): cột PAN chỉ dựng được khi Employee THỰC SỰ có trường `pan_number` (bộ regional
	# India tạo). Chỉ xét country là chưa đủ: công ty khai country=India mà Employee không có trường đó thì
	# truy vấn vỡ với OperationalError (1054, "Unknown column 'pan_number' in 'SELECT'").
	is_indian_company = erpnext.get_region(filters.get("company")) == "India" and frappe.get_meta(
		"Employee"
	).has_field("pan_number")
""",
			),
		),
		reason="Báo cáo Income Tax Deductions không vỡ khi công ty India mà Employee không có trường PAN (fork 0c2e5de).",
	),
)

APPLIED: dict[str, bool] = {}
FAILED: dict[str, str] = {}


def source_hash(func) -> str:
	return hashlib.sha256(inspect.getsource(func).encode()).hexdigest()


def patched_source(source: str, edits) -> str:
	"""Mã nguồn sau khi chèn các đoạn thay. Đoạn neo thiếu hoặc lặp thì báo lỗi, không đoán."""
	for old, new in edits:
		count = source.count(old)
		if count != 1:
			raise ValueError(f"đoạn neo có {count} lần (cần đúng 1): {old!r}")
		source = source.replace(old, new)
	return source


def apply():
	for patch in PATCHES:
		if patch.key in APPLIED or patch.key in FAILED:
			continue
		try:
			_apply(patch)
		except Exception as e:
			_fail(patch, f"lỗi khi vá: {e!r}")


def _resolve(patch: CorePatch):
	module = importlib.import_module(patch.module)
	*cls, name = patch.attr.split(".")
	owner = getattr(module, cls[0]) if cls else module
	return module, owner, name


def _apply(patch: CorePatch):
	module, owner, name = _resolve(patch)
	original = getattr(owner, name)
	if getattr(original, "_miyano_core_patch", None) == patch.key:
		APPLIED[patch.key] = True
		return

	actual = source_hash(original)
	if actual != patch.sha256:
		_fail(
			patch, f"hàm gốc {patch.module}.{patch.attr} đã đổi (sha256 {actual}), bản vá chưa được xem lại"
		)
		return

	replacement = _compile(original, module, patched_source(inspect.getsource(original), patch.edits))
	replacement._miyano_core_patch = patch.key
	replacement._miyano_original = original
	if patch.in_place:
		replacement._miyano_original_code = swap_code(inspect.unwrap(original), inspect.unwrap(replacement))
	setattr(owner, name, replacement)
	for other in patch.also_bound_in:
		other_module = importlib.import_module(other)
		if getattr(other_module, name, None) is original:
			setattr(other_module, name, replacement)
	APPLIED[patch.key] = True


def swap_code(target, source) -> tuple:
	"""Cho hàm ``target`` chạy mã của ``source``; trả về mã cũ để ``restore`` đặt lại."""
	if target.__code__.co_freevars or source.__code__.co_freevars:
		raise ValueError(f"vá tại chỗ chỉ làm được với hàm không có closure: {target.__qualname__}")
	previous = (target.__code__, target.__defaults__, target.__kwdefaults__)
	target.__code__ = source.__code__
	target.__defaults__, target.__kwdefaults__ = source.__defaults__, source.__kwdefaults__
	return previous


def restore(patch: CorePatch):
	"""Gỡ một bản vá đã áp (dùng trong test): trả tên về hàm gốc, và mã của hàm gốc nếu vá tại chỗ."""
	_module, owner, name = _resolve(patch)
	replacement = getattr(owner, name)
	if getattr(replacement, "_miyano_core_patch", None) == patch.key:
		original = replacement._miyano_original
		if patch.in_place:
			inner = inspect.unwrap(original)
			inner.__code__, inner.__defaults__, inner.__kwdefaults__ = replacement._miyano_original_code
		setattr(owner, name, original)
		for other in patch.also_bound_in:
			other_module = sys.modules.get(other)
			if other_module and getattr(other_module, name, None) is replacement:
				setattr(other_module, name, original)
	APPLIED.pop(patch.key, None)


def _compile(original, module, source: str):
	"""Biên dịch ``source`` (một ``def``, có thể kèm decorator) với globals của module gốc."""
	tree = ast.parse(textwrap.dedent(source))
	# Hàm whitelisted là lớp bọc của `frappe.whitelist` (`functools.wraps`): số dòng và tên tệp phải lấy
	# của hàm bên trong, nếu không traceback trỏ vào `frappe/utils/typing_validations.py`.
	inner = inspect.unwrap(original)
	# Số dòng trong traceback trỏ về tệp gốc (lệch vài dòng sau các dòng chèn).
	ast.increment_lineno(tree, inner.__code__.co_firstlineno - 1)
	namespace: dict = {}
	exec(compile(tree, inspect.getsourcefile(inner), "exec"), vars(module), namespace)
	func = namespace[original.__name__]
	func.__qualname__ = original.__qualname__
	return func


def _fail(patch: CorePatch, message: str):
	FAILED[patch.key] = message
	print(f"miyano_hrm.core_patches: KHÔNG vá {patch.key}: {message}", file=sys.stderr)


CHECK_ERROR_TITLE = "miyano_hrm: bản vá lõi không áp được trên hrms đang cài"


def patch_problem(patch: CorePatch) -> str | None:
	"""Lý do ``patch`` không áp được trên mã đang cài, hoặc ``None`` nếu áp được. Không vá gì."""
	try:
		_module, owner, name = _resolve(patch)
		current = getattr(owner, name)
		# tiến trình này đã vá rồi thì đo trên hàm gốc
		original = getattr(current, "_miyano_original", current)
		actual = source_hash(original)
		if actual != patch.sha256:
			return f"hàm gốc {patch.module}.{patch.attr} đã đổi (sha256 {actual}), bản vá chưa được xem lại"
		patched_source(inspect.getsource(original), patch.edits)
	except Exception as e:
		return f"không kiểm được {patch.module}.{patch.attr}: {e!r}"
	return None


def check_after_migrate() -> dict[str, str]:
	"""Hook ``after_migrate``: ``{key: lý do}`` của mọi bản vá không áp được; rỗng là sạch.

	Kiểm mọi bản vá trên mã đang cài, cộng các bản vá mà ``apply()`` của chính tiến trình này đã ghi ``FAILED`` (khi
	gọi trong job, ``before_job`` đã chạy ``apply()``; runbook Task 20 xếp hàng hàm này làm job để kiểm worker). Có bản
	vá hỏng thì ghi MỘT Error Log và in cảnh báo. Không raise (quyết định của review cuối: drift vẫn có thể xảy ra,
	nhưng phải nhìn thấy; chặn ``migrate`` của production thì hại hơn)."""
	problems = {}
	for patch in PATCHES:
		problem = patch_problem(patch)
		if problem:
			problems[patch.key] = problem
	for key, message in FAILED.items():
		problems.setdefault(key, message)
	if not problems:
		return problems

	lines = [f"- {key}: {message}" for key, message in problems.items()]
	message = (
		f"{len(problems)} bản vá lõi của miyano_hrm KHÔNG áp được: phần hành vi Miyano tương ứng đang chạy theo "
		"hrms gốc. Đọc lại hàm gốc, sửa đoạn neo và mã băm trong miyano_hrm/core_patches.py.\n"
		+ "\n".join(lines)
	)
	try:
		import frappe

		frappe.log_error(title=CHECK_ERROR_TITLE, message=message)
	except Exception as e:
		print(f"miyano_hrm.core_patches: không ghi được Error Log: {e!r}", file=sys.stderr)
	banner = "!" * 100
	print(f"{banner}\n{CHECK_ERROR_TITLE}\n{message}\n{banner}")
	return problems

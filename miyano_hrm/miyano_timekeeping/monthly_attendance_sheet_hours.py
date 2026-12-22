# Copyright (c) 2026, Miyano Việt Nam.
"""Giờ làm trên report chuẩn `Monthly Attendance Sheet` của `hrms` — phần Miyano thêm.

Fork `0c2e5de` sửa thẳng report chuẩn (`hrms/hr/report/monthly_attendance_sheet/`): bộ lọc "Working Hours By"
(Tháng / Tuần), cột tổng giờ làm net (chia từng tuần nếu chọn Tuần), giờ định mức theo ca + lịch làm việc của
chính nhân viên, và chênh lệch — trên mọi dòng nhân viên, cả xem chi tiết (mỗi ca một dòng) lẫn xem tổng hợp.

`miyano_hrm` giữ nguyên file của report chuẩn:

- `core_patches`: `monthly_attendance_sheet_get_columns` nối `get_working_hours_columns` vào cuối danh sách
  cột, `monthly_attendance_sheet_execute` gọi `set_working_hours` ngay sau khi report dựng xong dữ liệu;
- bộ lọc do `public/js/monthly_attendance_sheet.js` (`app_include_js`) chèn vào script của report.

Khác fork, có chủ ý:

- Fork gộp việc đọc giờ vào/ra vào lượt quét Attendance của report (đổi chữ ký `get_attendance_map`,
  `get_data`, `get_rows`). Ở đây đọc riêng một lượt với cùng điều kiện (`net_hours_by_day`), để chỉ phải vá hai
  hàm của một file upstream đổi nhiều (15.51 → 15.64 sửa 199 dòng). Số liệu như fork.
- 15.64 thêm chế độ "Date Range" (tối đa 90 ngày) mà fork chưa có. Kỳ tính là đúng khoảng ngày đó: tổng giờ,
  định mức trên khoảng; chọn Tuần thì chia theo tuần ISO (T2-CN) trong khoảng, cùng luật `get_week_buckets` của
  tháng. Chế độ "Month" ra đúng cột, nhãn, số liệu của fork.

Chỉ đọc: không ghi Attendance, không đụng `status`/`leave_type`/`half_day_status` → lương bất biến.
"""

from calendar import monthrange
from datetime import date, timedelta

import frappe
from frappe import _
from frappe.utils import cint, getdate

from miyano_hrm.miyano_timekeeping.work_schedule import standard_hours_between
from miyano_hrm.miyano_timekeeping.working_hours import compute_net_hours, get_week_buckets

WORKING_HOURS_BY_WEEK = "Week"
DATE_RANGE = "Date Range"


def period_bounds(filters) -> tuple[date, date]:
	"""(ngày đầu, ngày cuối) của kỳ report đang xem: cả tháng, hoặc khoảng ngày của chế độ "Date Range"."""
	if filters.get("filter_based_on") == DATE_RANGE:
		return getdate(filters.start_date), getdate(filters.end_date)
	year, month = cint(filters.year), cint(filters.month)
	return date(year, month, 1), date(year, month, monthrange(year, month)[1])


def week_buckets(filters) -> list[list[date]] | None:
	"""Các tuần dương lịch (T2-CN, ISO) của kỳ, mỗi tuần là danh sách ngày thuộc kỳ. None khi xem theo tháng.

	Theo tháng: đúng `working_hours.get_week_buckets` như fork. Theo khoảng ngày: cùng luật, trên khoảng ngày."""
	if filters.get("working_hours_period") != WORKING_HOURS_BY_WEEK:
		return None
	if filters.get("filter_based_on") != DATE_RANGE:
		year, month = cint(filters.year), cint(filters.month)
		return [[date(year, month, day) for day in b["days"]] for b in get_week_buckets(year, month)]

	start, end = period_bounds(filters)
	buckets: dict[tuple[int, int], list[date]] = {}
	day = start
	while day <= end:
		buckets.setdefault(day.isocalendar()[:2], []).append(day)
		day += timedelta(days=1)
	return list(buckets.values())


def get_working_hours_columns(filters) -> list[dict]:
	"""Cột giờ làm nối vào cuối report (fork: `get_working_hours_columns` của report chuẩn)."""
	columns = []
	buckets = week_buckets(filters)
	if buckets is not None:
		for idx in range(1, len(buckets) + 1):
			columns.append(
				{
					"label": _("Week {0}").format(idx),
					"fieldname": f"week_{idx}",
					"fieldtype": "Float",
					"width": 90,
				}
			)
		columns.append(
			{
				# "Total (Month)" như fork; khoảng ngày thì không phải "tháng"
				"label": _("Total Working Hours")
				if filters.get("filter_based_on") == DATE_RANGE
				else _("Total (Month)"),
				"fieldname": "total_working_hours",
				"fieldtype": "Float",
				"width": 110,
			}
		)
	else:
		columns.append(
			{
				"label": _("Total Working Hours"),
				"fieldname": "total_working_hours",
				"fieldtype": "Float",
				"width": 130,
			}
		)

	columns.append(
		{"label": _("Standard Hours"), "fieldname": "standard_hours", "fieldtype": "Float", "width": 110}
	)
	columns.append({"label": _("Variance"), "fieldname": "variance", "fieldtype": "Float", "width": 100})
	return columns


def net_hours_by_day(filters, employees) -> dict[str, dict[date, float]]:
	"""{nhân viên: {ngày: giờ làm net}} — gộp mọi ca của nhân viên trong ngày.

	Cùng điều kiện với lượt quét Attendance của report chuẩn (`get_attendance_records`): đã submit, thuộc các công
	ty đang xem (kể cả công ty con nếu chọn), trong kỳ, đúng nhân viên nếu lọc. Giờ net tính theo trạng thái GỐC
	của ngày (`compute_net_hours`, như fork), không theo nhãn "Half Day/Other Half ..." mà report tự ghép."""
	from hrms.hr.report.monthly_attendance_sheet.monthly_attendance_sheet import get_date_condition

	if not employees:
		return {}
	Attendance = frappe.qb.DocType("Attendance")
	query = (
		frappe.qb.from_(Attendance)
		.select(
			Attendance.employee,
			Attendance.attendance_date,
			Attendance.status,
			Attendance.in_time,
			Attendance.out_time,
			Attendance.working_hours,
		)
		.where(
			(Attendance.docstatus == 1)
			& (Attendance.company.isin(filters.companies))
			& (get_date_condition(Attendance.attendance_date, filters))
			& (Attendance.employee.isin(list(employees)))
		)
	)
	if filters.get("employee"):
		query = query.where(Attendance.employee == filters.employee)

	hours: dict[str, dict[date, float]] = {}
	for d in query.run(as_dict=True):
		day_hours = hours.setdefault(d.employee, {})
		day = getdate(d.attendance_date)
		day_hours[day] = day_hours.get(day, 0.0) + compute_net_hours(
			d.status, d.in_time, d.out_time, d.working_hours
		)
	return hours


def set_working_hours_on_row(row: dict, day_hours: dict, buckets) -> None:
	"""Tổng giờ net (và từng tuần) của nhân viên trên một dòng. Giờ là tổng theo NHÂN SỰ, gộp mọi ca, để định mức
	và chênh lệch nhất quán giữa các dòng ca của cùng một người (fork)."""
	if buckets:
		total = 0.0
		for idx, days in enumerate(buckets, start=1):
			week_total = round(sum(day_hours.get(day, 0.0) for day in days), 2)
			row[f"week_{idx}"] = week_total
			total += week_total
		row["total_working_hours"] = round(total, 2)
	else:
		row["total_working_hours"] = round(sum(day_hours.values()), 2)


def set_standard_and_variance(row: dict, employee: str, start, end) -> None:
	"""Giờ định mức + chênh lệch của một dòng — theo ca và lịch làm việc của CHÍNH nhân viên đó.

	Trước đây đếm (số ngày trong tháng - số dòng Holiday List) x 8h; từ khi Holiday List chỉ còn
	ngày lễ thì công thức đó tính cả thứ Bảy, Chủ nhật vào định mức."""
	standard = standard_hours_between(employee, start, end)
	row["standard_hours"] = standard
	row["variance"] = round(row.get("total_working_hours", 0.0) - standard, 2)


def set_working_hours(filters, data: list[dict]) -> None:
	"""Gắn giờ làm, định mức, chênh lệch lên mọi dòng nhân viên của report chuẩn.

	Dòng tiêu đề nhóm (xem theo phòng ban, chức danh…) không có `employee` nên giữ nguyên, như fork."""
	rows = [row for row in data if row.get("employee")]
	if not rows:
		return
	start, end = period_bounds(filters)
	buckets = week_buckets(filters)
	hours = net_hours_by_day(filters, {row["employee"] for row in rows})
	for row in rows:
		set_working_hours_on_row(row, hours.get(row["employee"], {}), buckets)
		set_standard_and_variance(row, row["employee"], start, end)

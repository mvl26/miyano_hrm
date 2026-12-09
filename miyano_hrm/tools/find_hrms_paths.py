# Copyright (c) 2026, Miyano Việt Nam.
"""Kiểm chuỗi `hrms.` còn sót trong cấu hình lưu ở DB sau khi tách fork (spec mục 3.3, 5.5).

Chỉ ĐỌC. Không có patch đổi chuỗi; hàm này chạy ở runbook (spec mục 5.5, 5.7) hai lần:

- **Trước `migrate`** (giai đoạn 2, code còn là fork): kỳ vọng ra ĐÚNG 3 Number Card chuẩn của báo cáo giờ làm,
  trường `method`, tiền tố `hrms.hr.working_hours`: "Total Working Hours (This Month)", "Employees Under Target",
  "Average Working Hours per Employee". Chính `migrate` sửa ba bản ghi này: patch `move_miyano_modules` đổi module,
  rồi `sync_all` / `sync_dashboards` nạp lại JSON của `miyano_hrm` vì `modified` của JSON mới hơn DB. Thấy thêm chỗ
  nào khác thì dừng, viết patch cho đúng chỗ đó.
- **Sau `migrate`**: phải ra rỗng.

Dùng được bằng `exec()` trên bench không có `miyano_hrm`, như `hr_snapshot`:

	bench --site <site> console
	>>> exec(open("<app>/miyano_hrm/tools/find_hrms_paths.py").read())
	>>> find_hrms_paths()  # [] là sạch; mỗi phần tử {doctype, name, field, match}

Vì vậy file này: chỉ `import frappe` bên trong hàm, không import gì của `miyano_hrm`. DocType hoặc trường không có
trên site (ví dụ Custom HTML Block ở bản cũ) thì bỏ qua, không lỗi.

`DEFAULT_PREFIXES` là đường dẫn `hrms.` của phần đã chuyển sang `miyano_hrm`: mọi file Python/JS "A" (fork thêm,
upstream không có) mà inventory (`docs/inventory-tach-hrms.md`) ghi đích trong `miyano_hrm/`, trừ test và patch.
File "M" (upstream có sẵn, fork sửa) không vào danh sách vì đường dẫn của chúng vẫn đúng ở `hrms` gốc. Test
`test_default_prefixes_match_inventory` giữ danh sách này khớp inventory.
"""

DEFAULT_PREFIXES = (
	"hrms.attendance_payroll_consistency",
	"hrms.db_utils",
	"hrms.employee_picker",
	"hrms.hr.attendance_category",
	"hrms.hr.attendance_code_sync",
	"hrms.hr.attendance_exempt",
	"hrms.hr.attendance_legend",
	"hrms.hr.attendance_review",
	"hrms.hr.attendance_xlsx",
	"hrms.hr.dashboard_chart_source.working_hours_by_department.working_hours_by_department",
	"hrms.hr.dashboard_chart_source.working_hours_by_week.working_hours_by_week",
	"hrms.hr.doctype.attendance.vn_day_classifier",
	"hrms.hr.doctype.attendance_code.attendance_code",
	"hrms.hr.doctype.attendance_correction_log.attendance_correction_log",
	"hrms.hr.doctype.attendance_request.attendance_request_miyano",
	"hrms.hr.doctype.business_trip.business_trip",
	"hrms.hr.doctype.business_trip_traveler.business_trip_traveler",
	"hrms.hr.doctype.expense_invoice.expense_invoice",
	"hrms.hr.doctype.leave_application.leave_attendance_code",
	"hrms.hr.doctype.monthly_attendance_sheet.monthly_attendance_sheet",
	"hrms.hr.doctype.monthly_attendance_sheet_detail.monthly_attendance_sheet_detail",
	"hrms.hr.doctype.mvl_grossup_bracket.mvl_grossup_bracket",
	"hrms.hr.doctype.mvl_tax_bracket.mvl_tax_bracket",
	"hrms.hr.doctype.work_calendar_day.work_calendar_day",
	"hrms.hr.doctype.work_calendar_settings.work_calendar_settings",
	"hrms.hr.employee_picker",
	"hrms.hr.leave_type_code",
	"hrms.hr.page.attendance_review.attendance_review",
	"hrms.hr.period_lock",
	"hrms.hr.report.employee_working_hours.employee_working_hours",
	"hrms.hr.report.monthly_attendance_report.monthly_attendance_report",
	"hrms.hr.work_schedule",
	"hrms.hr.working_hours",
	"hrms.miyano_xlsx",
	"hrms.payroll.report.mvl_salary_register.mvl_salary_register",
	"hrms.payroll_gate",
	"hrms.rebuild_attendance_from_checkin",
	"hrms.setup_vn_defaults",
	"hrms.setup_vn_holiday",
	"hrms.setup_vn_leave",
	"hrms.skip_attendance_diag",
	"hrms.vn_payroll.lunch",
	"hrms.vn_payroll.mvl",
	"hrms.vn_payroll.probation_split",
	"hrms.vn_payroll.salary_slip_hook",
	"hrms.vn_payroll.salary_xlsx",
	"hrms.vn_payroll.settings",
	"hrms.vn_payroll.setup_mvl",
	"hrms.vn_payroll.sheet_gate",
)

# DocType -> các trường văn bản cần quét
SCAN_FIELDS = {
	"Custom Field": ("options", "fetch_from", "default"),
	"Print Format": ("html",),
	"Report": ("query", "javascript", "report_script"),
	"Client Script": ("script",),
	"Server Script": ("script",),
	"Notification": ("subject", "condition", "message", "method"),
	"Workspace": ("content",),
	"Custom HTML Block": ("html", "script", "style"),
	"Number Card": ("method", "filters_json", "dynamic_filters_json", "filters_config"),
	"Dashboard Chart": ("filters_json", "dynamic_filters_json", "custom_options"),
}


def find_hrms_paths(prefixes=None, *, default_prefixes=DEFAULT_PREFIXES, scan_fields=SCAN_FIELDS):
	"""Danh sách `{doctype, name, field, match}`, mỗi chỗ thấy một tiền tố là một phần tử.

	Hai tham số sau chỉ để hàm tự đủ khi chạy bằng `exec()` trong console (hàm không thấy biến mức module do
	`exec` tạo ra trong namespace cục bộ), đừng truyền.
	"""
	import frappe

	prefixes = tuple(prefixes or default_prefixes)
	found = []
	for doctype, fields in scan_fields.items():
		if not frappe.db.exists("DocType", doctype):
			continue
		columns = set(frappe.db.get_table_columns(doctype))
		fields = [field for field in fields if field in columns]
		if not fields:
			continue
		for row in frappe.get_all(doctype, fields=["name", *fields], limit_page_length=0):
			for field in fields:
				text = row.get(field)
				if not text or not isinstance(text, str):
					continue
				for prefix in prefixes:
					if prefix in text:
						found.append({"doctype": doctype, "name": row.name, "field": field, "match": prefix})
	return found

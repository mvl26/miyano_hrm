"""Custom Field labels created by code switch to the English source text; Vietnamese now comes from vi.csv.

`hr_customizations.ensure_structure` and `setup_mvl.ensure_custom_fields` only create missing fields, so fields
already on the site keep the old Vietnamese text. Update a field only while it still holds exactly the old text,
so a label edited on the site is left alone. Vietnamese users see the same text (translated through vi.csv).
"""

import frappe

# (DocType or None = any DocType, fieldname, property, old Vietnamese value, new English value)
CHANGES = [
	("Department", "custom_truong_bo_phan", "label", "Trưởng bộ phận", "Department Head"),
	(
		"Department",
		"custom_truong_bo_phan",
		"description",
		"Trưởng bộ phận xem được lịch của mình và nhân viên trong bộ phận trên lưới Lịch tháng",
		"Department heads can see their own calendar and their department's employees on the Monthly Calendar grid",
	),
	("Employee", "so_nguoi_phu_thuoc", "label", "Số người phụ thuộc", "Number of Dependents"),
	("Employee", "luong_dong_bhxh", "label", "Lương đóng BHXH", "Social Insurance Salary"),
	("Employee", "ma_chinh_sach_bhxh", "label", "Mã chính sách BHXH", "Social Insurance Policy Code"),
	("Employee", "custom_employee_code", "label", "Mã nhân viên", "Employee ID"),
	(
		"Employee",
		"custom_employee_code",
		"description",
		"MVL-HR-xxxxx, tự cấp khi lưu nhân sự Active, loại hình không phải Part-time/KPI",
		"MVL-HR-xxxxx, assigned automatically when an Active employee is saved, for employment types other than Part-time/KPI",
	),
	(
		"Employee",
		"custom_exclude_from_attendance_sheet",
		"label",
		"Không đưa vào bảng công",
		"Exclude from Attendance Sheet",
	),
	(
		"Employee",
		"custom_exclude_from_attendance_sheet",
		"description",
		"Tick cho tài khoản phục vụ công việc, không chấm công: không xuất hiện trên Báo cáo chấm công tháng, file Excel và Bảng Công Tháng.",
		"Tick for service accounts that do not check in: they do not appear in the Monthly Attendance Report, the Excel file or the Monthly Attendance Sheet.",
	),
	("Expense Claim", "custom_nguoi_yeu_cau", "label", "Tài khoản yêu cầu", "Requesting Account"),
	("Expense Claim", "custom_ten_nguoi_yeu_cau", "label", "Tên người yêu cầu", "Requester Name"),
	("Travel Request", "custom_công_tác_tại_", "label", "Công tác tại ", "Business Trip Location "),
	(None, "custom_mvl_section", "label", "Chi tiết lương MVL", "MVL Salary Details"),
	(None, "custom_salary_type", "label", "Loại lương", "Salary Type"),
	(None, "custom_coefficient", "label", "Hệ số lương (E)", "Salary Coefficient (E)"),
	(None, "custom_dependents_slip", "label", "Số người phụ thuộc (M)", "Number of Dependents (M)"),
	(None, "custom_lunch_days", "label", "Số ngày ăn trưa", "Lunch Days"),
	(
		None,
		"custom_lunch_kept_days",
		"label",
		"Số buổi giữ lại tiền ăn",
		"Lunches Kept (not paid to canteen)",
	),
	(None, "custom_mvl_section", "label", "Cấu hình lương MVL", "MVL Salary Configuration"),
	(None, "custom_salary_type", "label", "Loại lương", "Salary Type"),
	(None, "custom_bhxh_salary", "label", "Lương đóng BHXH (G)", "Social Insurance Salary (G)"),
	(None, "custom_dependents", "label", "Số người phụ thuộc", "Number of Dependents"),
	(
		None,
		"custom_register_personal_deduction",
		"label",
		"Đăng ký giảm trừ bản thân",
		"Register Personal Deduction",
	),
	(
		None,
		"custom_lunch_days_override",
		"label",
		"Số ngày ăn (nếu khác số công)",
		"Lunch Days (if different from working days)",
	),
	(None, "custom_is_resident", "label", "Cá nhân cư trú", "Resident Individual"),
	# GROSS salary from 01/2027 (develop efa1825). Descriptions of Salary Slip / SSA fields are synced by
	# setup_mvl.sync_field_descriptions on every migrate; Payroll Settings descriptions are not, so they are here.
	(
		"Salary Slip",
		"custom_diligence_deduct_days",
		"label",
		"Số ngày trừ chuyên cần",
		"Diligence Deduction Days",
	),
	("Salary Slip", "custom_diligence_days", "label", "Số ngày tính chuyên cần", "Diligence Days"),
	(
		"Salary Structure Assignment",
		"custom_retired",
		"label",
		"Đã nghỉ hưu (không đóng BH)",
		"Retired (No Insurance)",
	),
	(
		"Salary Structure Assignment",
		"custom_tax_commitment",
		"label",
		"Có cam kết thuế",
		"Has Tax Commitment",
	),
	("Payroll Settings", "gross_section", "label", "Lương GROSS (từ 01/2027)", "GROSS Salary (from 01/2027)"),
	(
		"Payroll Settings",
		"diligence_rate_per_day",
		"label",
		"Thưởng chuyên cần/ngày",
		"Diligence Bonus per Day",
	),
	(
		"Payroll Settings",
		"diligence_rate_per_day",
		"description",
		"Nhân với số ngày tính chuyên cần trên phiếu lương.",
		"Multiplied by the diligence days on the salary slip.",
	),
	(
		"Payroll Settings",
		"lunch_tax_free_cap",
		"label",
		"Ăn trưa miễn thuế tối đa/tháng",
		"Tax-free Lunch Cap per Month",
	),
	(
		"Payroll Settings",
		"lunch_tax_free_cap",
		"description",
		"Phần tiền ăn trưa vượt mức này phải chịu thuế TNCN.",
		"Lunch money above this amount is subject to PIT.",
	),
	(
		"Payroll Settings",
		"health_company_rate",
		"label",
		"Trong đó BHYT - Công ty (%)",
		"Of which Health Insurance - Company (%)",
	),
	(
		"Payroll Settings",
		"health_company_rate",
		"description",
		"Nằm trong BH - Công ty (3%). BHXH = tổng trừ BHYT, BHTN.",
		"Included in Insurance - Company (3%). Social insurance = total minus health and unemployment insurance.",
	),
	(
		"Payroll Settings",
		"unemployment_company_rate",
		"label",
		"Trong đó BHTN - Công ty (%)",
		"Of which Unemployment Insurance - Company (%)",
	),
	(
		"Payroll Settings",
		"unemployment_company_rate",
		"description",
		"Nằm trong BH - Công ty (1%).",
		"Included in Insurance - Company (1%).",
	),
	(
		"Payroll Settings",
		"health_employee_rate",
		"label",
		"Trong đó BHYT - NLĐ (%)",
		"Of which Health Insurance - Employee (%)",
	),
	(
		"Payroll Settings",
		"health_employee_rate",
		"description",
		"Nằm trong BH - NLĐ (1,5%). BHXH = tổng trừ BHYT, BHTN.",
		"Included in Insurance - Employee (1.5%). Social insurance = total minus health and unemployment insurance.",
	),
	(
		"Payroll Settings",
		"unemployment_employee_rate",
		"label",
		"Trong đó BHTN - NLĐ (%)",
		"Of which Unemployment Insurance - Employee (%)",
	),
	(
		"Payroll Settings",
		"unemployment_employee_rate",
		"description",
		"Nằm trong BH - NLĐ (1%).",
		"Included in Insurance - Employee (1%).",
	),
]


def execute():
	changed = False
	for doctype, fieldname, prop, old, new in CHANGES:
		filters = {"fieldname": fieldname, prop: old}
		if doctype:
			filters["dt"] = doctype
		for name in frappe.get_all("Custom Field", filters=filters, pluck="name"):
			frappe.db.set_value("Custom Field", name, prop, new, update_modified=False)
			changed = True
	if changed:
		frappe.clear_cache()

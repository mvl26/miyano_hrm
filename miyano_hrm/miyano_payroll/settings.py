# Copyright (c) 2026, Miyano Việt Nam.
"""Đọc tab "Lương Miyano (VN)" của `Payroll Settings` (Single) thành MVLConfig cho engine.

Trước 2026-11-04 tham số nằm ở doctype riêng `MVL Payroll Settings`; patch
`merge_mvl_payroll_settings` đã chuyển sang đây để payroll chỉ còn MỘT trang cài đặt.

Chuyển từ `hrms/vn_payroll/settings.py` của fork `0c2e5de` (Task 13), chỉ đổi đường dẫn import.
"""

import frappe

from miyano_hrm.miyano_payroll.mvl import MVLConfig, default_config

# Tham số GROSS trên Payroll Settings → thuộc tính MVLConfig. Custom Field do `setup_mvl` dựng.
GROSS_SETTINGS = {
	"diligence_rate_per_day": "diligence_rate",
	"lunch_tax_free_cap": "lunch_tax_free_cap",
	"health_company_rate": "health_company",
	"unemployment_company_rate": "unemployment_company",
	"health_employee_rate": "health_employee",
	"unemployment_employee_rate": "unemployment_employee",
}


def config_from_settings() -> MVLConfig:
	s = frappe.get_single("Payroll Settings")
	default = default_config()
	saved = saved_fields()
	tax = [
		(b.threshold_upto or float("inf"), (b.rate or 0) / 100.0, b.subtract or 0)
		for b in sorted(s.tax_brackets, key=lambda b: b.threshold_upto or float("inf"))
	]
	grossup = [
		(b.threshold_upto or float("inf"), b.subtract or 0, b.divisor or 1)
		for b in sorted(s.grossup_brackets, key=lambda b: b.threshold_upto or float("inf"))
	]
	return MVLConfig(
		personal_deduction=s.personal_deduction,
		dependent_deduction=s.dependent_deduction,
		lunch_rate=s.lunch_rate_per_day,
		ins_company=s.insurance_company_rate,
		ins_employee=s.insurance_employee_rate,
		probation_coef=s.probation_coefficient,
		tax_brackets=tax,
		grossup_brackets=grossup,
		# Chưa từng lưu KPCĐ → mặc định, KHÔNG phải 0. Soi `tabSingles` chứ không `s.get(...) is None`:
		# trường Float có trong meta thì ô trống vẫn đọc ra 0.0 (= im lặng bỏ KPCĐ). Số 0 HR cố ý
		# lưu thì vẫn là 0.
		union_fee_rate=s.union_fee_rate if "union_fee_rate" in saved else default.union_fee_rate,
		**{
			attr: s.get(field) if field in saved else getattr(default, attr)
			for field, attr in GROSS_SETTINGS.items()
		},
	)


def saved_fields() -> set:
	"""Trường của Payroll Settings đã từng được lưu (kể cả lưu số 0)."""
	return set(frappe.db.sql_list("select field from `tabSingles` where doctype = 'Payroll Settings'"))

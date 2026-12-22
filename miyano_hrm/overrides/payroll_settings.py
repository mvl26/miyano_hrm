# Copyright (c) 2026, Miyano Việt Nam.
"""Lớp `PayrollSettings` của Miyano: kiểm tỷ lệ BHXH / KPCĐ của tab "Lương Miyano (VN)" (Task 13).

Fork `0c2e5de` thêm `validate_mvl_rates` vào `hrms/payroll/doctype/payroll_settings/payroll_settings.py`; ở đây là
lớp con gắn bằng `override_doctype_class`. `validate` gọi phương thức gốc rồi kiểm tỷ lệ: cùng kết quả với thứ tự
của fork (hai bước chỉ kiểm hoặc đặt giá trị mặc định trước khi lưu, không bước nào đọc kết quả của bước kia).
Mã băm `PayrollSettings.validate` của 15.64 được ghim ở `miyano_payroll/tests/test_salary_slip_override.py`.
"""

import frappe
from frappe import _
from frappe.utils import flt
from hrms.payroll.doctype.payroll_settings.payroll_settings import PayrollSettings

# Tab "Lương Miyano (VN)" (gộp từ MVL Payroll Settings 2026-11-04): lưu dạng TỶ LỆ (0,215 = 21,5%)
# dù nhãn ghi "(%)" — gõ nhầm 2 thay vì 0,02 là KPCĐ = 200% lương đóng BHXH.
MVL_RATE_FIELDS = (
	"insurance_company_rate",
	"insurance_employee_rate",
	"union_fee_rate",
	"health_company_rate",
	"unemployment_company_rate",
	"health_employee_rate",
	"unemployment_employee_rate",
)
# BHYT + BHTN nằm trong tổng tỷ lệ của mỗi bên; BHXH là phần còn lại (engine GROSS, `mvl._set_insurance`)
MVL_FUND_RATES = {
	"insurance_company_rate": ("health_company_rate", "unemployment_company_rate"),
	"insurance_employee_rate": ("health_employee_rate", "unemployment_employee_rate"),
}


class MiyanoPayrollSettings(PayrollSettings):
	def validate(self):
		super().validate()
		self.validate_mvl_rates()

	def validate_mvl_rates(self):
		for field in MVL_RATE_FIELDS:
			value = self.get(field)
			if value is not None and not 0 <= value < 1:
				frappe.throw(
					_("{0} must be a rate from 0 to less than 1 (e.g. 0.02 for 2%), not {1}.").format(
						_(self.meta.get_label(field)), value
					)
				)
		for total, funds in MVL_FUND_RATES.items():
			if flt(sum(flt(self.get(f)) for f in funds), 9) > flt(self.get(total), 9):
				frappe.throw(
					_(
						"Health insurance plus unemployment insurance rates cannot exceed {0}: the remainder is social insurance."
					).format(_(self.meta.get_label(total)))
				)

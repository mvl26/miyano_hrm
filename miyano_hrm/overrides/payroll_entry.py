# Copyright (c) 2026, Miyano Việt Nam.
"""Lớp `PayrollEntry` của Miyano (Task 13).

Fork `0c2e5de` sửa `hrms/payroll/doctype/payroll_entry/payroll_entry.py` ở bốn chỗ. Phương thức của lớp đi vào lớp
con này (`override_doctype_class`); ba hàm cấp module vá ở `miyano_hrm/core_patches.py`
(`payroll_entry_get_filtered_employees`, `payroll_entry_remove_payrolled_employees`,
`payroll_entry_create_salary_slips_for_employees`). Upstream 15.51 → 15.64 không đổi bốn chỗ đó.

- `validate_existing_salary_slips` (thân 15.64 chép, mã băm ghim ở
  `miyano_payroll/tests/test_salary_slip_override.UPSTREAM_PAYROLL_ENTRY_METHODS`): phiếu đã có là mọi phiếu NẰM
  TRONG kỳ, không chỉ phiếu đúng ngày cả kỳ. Tháng chuyển thử việc → chính thức là 2 phiếu đoạn
  (`miyano_payroll/probation_split.py`); so bằng ngày cả kỳ thì không thấy và Payroll Entry lập thêm 2 phiếu nữa.
"""

import frappe
from frappe import _
from frappe.utils import comma_and, get_link_to_form
from hrms.payroll.doctype.payroll_entry.payroll_entry import PayrollEntry


class MiyanoPayrollEntry(PayrollEntry):
	def validate_existing_salary_slips(self):
		if not self.employees:
			return

		existing_salary_slips = []
		SalarySlip = frappe.qb.DocType("Salary Slip")

		existing_salary_slips = (
			frappe.qb.from_(SalarySlip)
			.select(SalarySlip.employee, SalarySlip.name)
			.where(
				(SalarySlip.employee.isin([emp.employee for emp in self.employees]))
				# Miyano: mọi phiếu NẰM TRONG kỳ, không chỉ phiếu đúng ngày cả kỳ — tháng chuyển thử
				# việc → chính thức là 2 phiếu đoạn (probation_split), so bằng ngày cả kỳ thì không thấy
				# và Payroll Entry lập thêm 2 phiếu nữa = trả lương 2 lần.
				& (SalarySlip.start_date >= self.start_date)
				& (SalarySlip.end_date <= self.end_date)
				& (SalarySlip.docstatus != 2)
			)
		).run(as_dict=True)

		if len(existing_salary_slips):
			msg = _("Salary Slip already exists for {0} for the given dates").format(
				comma_and([frappe.bold(d.employee) for d in existing_salary_slips])
			)
			msg += "<br><br>"
			msg += _("Reference: {0}").format(
				comma_and([get_link_to_form("Salary Slip", d.name) for d in existing_salary_slips])
			)
			frappe.throw(
				msg,
				title=_("Duplicate Entry"),
			)

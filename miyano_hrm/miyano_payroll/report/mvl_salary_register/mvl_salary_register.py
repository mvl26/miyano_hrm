# Copyright (c) 2026, Miyano Việt Nam.
"""Bảng lương MVL — CỘT GIỐNG HỆT mẫu `docs/Salary_template_clean.xlsx` (09/2026), hàng 8.

Đọc thẳng Salary Slip ĐÃ SUBMIT dùng MỘT trong các cấu trúc MVL (mỗi loại lương một cấu trúc) trong kỳ.
Mỗi cột tiền là một Salary Component → chỉ gom theo hàng (nhân viên) x cột. Read-only, có dòng TỔNG CỘNG.

Thứ tự và nhãn cột đúng như mẫu (A STT ↔ Mã NV trên màn hình, B…Z). Fieldname giữ chữ cột của bảng
06/2026 (`work_i`, `gross_k`, …) vì bộ xuất Excel và test đọc theo fieldname; chỉ nhãn theo mẫu mới.

Chuyển từ `hrms/payroll/report/mvl_salary_register/mvl_salary_register.py` của fork `0c2e5de` (Task 13), chỉ đổi đường dẫn import.
"""

import frappe
from frappe import N_, _
from frappe.utils import cint, flt, get_first_day, get_last_day, getdate

from miyano_hrm.miyano_payroll.mvl import TAX_WITHHELD_TYPES
from miyano_hrm.miyano_payroll.setup_mvl import STRUCTURE_NAMES

# Nhãn dòng cuối bảng. Hằng số vì bộ xuất Excel (`miyano_payroll/salary_xlsx.py`) in đậm đúng
# dòng này — hai nơi gõ tay hai chuỗi là sớm muộn lệch nhau.
TOTAL_LABEL = N_("TOTAL")

# (fieldname, nhãn, kiểu, tên Salary Component | None, width). Thứ tự = thứ tự cột Excel.
COLUMNS = [
	("employee", N_("Employee ID"), "Link", None, 110),
	("employee_name", N_("Full Name"), "Data", None, 150),
	("work_type", N_("Contract Type"), "Data", None, 100),
	("pay_mode", N_("Contract Type (Status)"), "Data", None, 80),
	("coefficient", N_("Salary Coefficient"), "Float", None, 65),
	("base_f", N_("Monthly Salary"), "Currency", "Lương ngày công", 120),
	("bhxh_g", N_("Social Insurance Salary"), "Currency", "Lương đóng BHXH", 120),
	("worked_days", N_("Working Days"), "Float", None, 75),
	("work_i", N_("Actual Salary"), "Currency", "Lương theo công", 120),
	("lunch_j", N_("Lunch Allowance"), "Currency", "Phụ cấp ăn trưa", 110),
	("phone", N_("Phone Allowance"), "Currency", "Hỗ trợ điện thoại", 110),
	("fuel", N_("Fuel & Travel Allowance"), "Currency", "Hỗ trợ xăng xe", 110),
	("kpi_bonus", N_("KPI Bonus"), "Currency", "Thưởng KPI", 110),
	("holiday_bonus", N_("Holiday Bonus (Holiday/Tet)"), "Currency", "Tiền thưởng", 110),
	("gross_k", N_("Net Pay before PIT and Social Insurance"), "Currency", "Tổng thu nhập", 130),
	("personal_l", N_("Personal Deduction"), "Currency", "Giảm trừ bản thân", 120),
	("dependents", N_("Number of Dependents"), "Int", None, 90),
	("deduction_n", N_("Total Family Deductions"), "Currency", "Tổng giảm trừ gia cảnh", 120),
	("converted_o", N_("Income Basis for Conversion"), "Currency", "Thu nhập quy đổi", 120),
	("taxable_p", N_("Taxable Income"), "Currency", "Thu nhập tính thuế", 120),
	("tax_q", N_("PIT"), "Currency", "Thuế TNCN (nộp thay)", 110),
	("ins_company_r", N_("Employer Insurance"), "Currency", "BHXH - Công ty", 110),
	("ins_employee_s", N_("Employee Insurance"), "Currency", "BHXH - NLĐ (nộp thay)", 110),
	("union_fee", N_("Trade Union Fee"), "Currency", "KPCĐ - Công ty", 100),
	("net_t", N_("Net Pay after PIT and Social Insurance"), "Currency", None, 130),
	("declared_u", N_("Assessable Income"), "Currency", "Thu nhập chịu thuế kê khai", 130),
]


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)


def get_columns():
	return [
		{
			"label": _(label, context="MVL Salary Register"),
			"fieldname": key,
			"fieldtype": ftype,
			"width": width,
		}
		| ({"options": "Employee"} if key == "employee" else {})
		| ({"precision": 2} if key == "coefficient" else {})
		for key, label, ftype, _comp, width in COLUMNS
	]


def work_type(salary_type: str) -> str:
	# hiện đúng loại lao động (Chính thức/Thử việc/Bán thời gian/Khoán/Chuyên gia); gộp 2 loại toàn thời gian.
	return _("Full-time") if salary_type in ("Chính thức", "Thử việc") else (salary_type or "")


def pay_mode(salary_type: str) -> str:
	# mã chính sách: thử việc tự chịu thuế khấu trừ → GROSS (bảng lương 11/2026); còn lại công ty nộp thay
	return "GROSS" if salary_type == "GROSS" or salary_type in TAX_WITHHELD_TYPES else "NET"


def get_data(filters):
	if not (filters.month and filters.year):
		return []
	start = get_first_day(getdate(f"{cint(filters.year)}-{cint(filters.month):02d}-01"))
	end = get_last_day(start)

	slip_filters = {
		# Mặc định CHỈ phiếu đã duyệt: bảng lương là chứng từ đem trình ký, lẫn phiếu chưa chốt vào
		# là ký lên số có thể còn đổi. Bật `include_drafts` để soát trước khi duyệt — khi đó bản
		# xuất Excel tự đóng dấu cảnh báo lên dòng kỳ (xem `salary_xlsx.period_line`).
		"docstatus": ["in", [0, 1]] if cint(filters.include_drafts) else 1,
		"salary_structure": ["in", list(STRUCTURE_NAMES)],
		"start_date": [">=", start],
		"end_date": ["<=", end],
	}
	if filters.company:
		slip_filters["company"] = filters.company
	if filters.department:
		slip_filters["department"] = filters.department

	slips = frappe.get_all(
		"Salary Slip",
		filters=slip_filters,
		fields=[
			"name",
			"employee",
			"employee_name",
			"custom_salary_type",
			"custom_coefficient",
			"custom_dependents_slip",
			"custom_lunch_days",
			*(
				["custom_lunch_kept_days"]
				if frappe.get_meta("Salary Slip").has_field("custom_lunch_kept_days")
				else []
			),
			"payment_days",
			"total_working_days",
			"net_pay",
		],
		# tháng tách 2 phiếu (probation_split): dòng thử việc trước, dòng chính thức sau
		order_by="employee, start_date",
	)
	if not slips:
		return []

	amounts = component_amounts([s.name for s in slips])
	money_cols = [(key, comp) for key, _l, ftype, comp, _w in COLUMNS if ftype == "Currency"]

	data, totals = [], frappe._dict()
	for s in slips:
		row = frappe._dict(
			# không phải cột: khoá của dòng. Màn hình gửi thứ tự dòng đang xem (đã lọc/xếp) bằng khoá
			# này để file xuất ra đúng danh sách đang xem (`salary_xlsx.apply_view`)
			salary_slip=s.name,
			employee=s.employee,
			employee_name=s.employee_name,
			work_type=work_type(s.custom_salary_type),
			pay_mode=pay_mode(s.custom_salary_type),
			coefficient=s.custom_coefficient,
			worked_days=s.payment_days,
			# không phải cột: bộ xuất Excel in dòng "Số công làm việc chuẩn" từ đây
			standard_days=s.total_working_days,
			# không phải cột: sheet "Ăn trưa" của file Excel in số buổi từ đây
			lunch_days=s.custom_lunch_days,
			lunch_kept_days=s.get("custom_lunch_kept_days") or 0,
			dependents=s.custom_dependents_slip,
			net_t=flt(s.net_pay),
		)
		for key, comp in money_cols:
			if comp:  # cột tiền lấy từ component; net_t lấy net_pay ở trên
				row[key] = flt(amounts.get(s.name, {}).get(comp))
		data.append(row)
		for key, _comp in money_cols:
			totals[key] = totals.get(key, 0.0) + flt(row.get(key))

	if data:
		data.append(frappe._dict(employee_name=_(TOTAL_LABEL), **totals))
	return data


def component_amounts(slip_names):
	"""{slip: {component: tổng amount}} cho mọi Salary Detail của các slip.

	Cộng dồn: một component có thể có nhiều row trên cùng phiếu (row gõ tay + row Additional Salary)."""
	rows = frappe.get_all(
		"Salary Detail",
		filters={"parent": ["in", slip_names], "parenttype": "Salary Slip"},
		fields=["parent", "salary_component", "amount"],
	)
	out = {}
	for r in rows:
		per_slip = out.setdefault(r.parent, {})
		per_slip[r.salary_component] = flt(per_slip.get(r.salary_component)) + flt(r.amount)
	return out

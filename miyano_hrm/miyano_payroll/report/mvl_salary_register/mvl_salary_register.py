# Copyright (c) 2026, Miyano Việt Nam.
"""Bảng lương MVL — CỘT GIỐNG HỆT mẫu `docs/Salary_template_clean.xlsx` (09/2026), hàng 8.

Đọc thẳng Salary Slip ĐÃ SUBMIT dùng MỘT trong các cấu trúc MVL (mỗi loại lương một cấu trúc) trong kỳ.
Mỗi cột tiền là một Salary Component → chỉ gom theo hàng (nhân viên) x cột. Read-only, có dòng TỔNG CỘNG.

Thứ tự và nhãn cột đúng như mẫu (A STT ↔ Mã NV trên màn hình, B…Z). Fieldname giữ chữ cột của bảng
06/2026 (`work_i`, `gross_k`, …) vì bộ xuất Excel và test đọc theo fieldname; chỉ nhãn theo mẫu mới.

Kỳ có phiếu lương GROSS (từ 01/2027) dùng bộ cột `GROSS_COLUMNS` theo mẫu bảng lương GROSS 12/2026; kỳ chỉ có
phiếu NET giữ nguyên bộ cột cũ.

Chuyển từ `hrms/payroll/report/mvl_salary_register/mvl_salary_register.py` của fork `0c2e5de` (Task 13), chỉ đổi đường dẫn import.
"""

import frappe
from frappe import _
from frappe.utils import cint, flt, get_first_day, get_last_day, getdate

from miyano_hrm.miyano_payroll.mvl import GROSS_OFFICIAL, GROSS_TYPES, TAX_WITHHELD_TYPES
from miyano_hrm.miyano_payroll.setup_mvl import STRUCTURE_NAMES

# Nhãn dòng cuối bảng. Hằng số vì bộ xuất Excel (`miyano_payroll/salary_xlsx.py`) in đậm đúng
# dòng này — hai nơi gõ tay hai chuỗi là sớm muộn lệch nhau.
TOTAL_LABEL = "TỔNG CỘNG"

# (fieldname, nhãn, kiểu, tên Salary Component | None, width). Thứ tự = thứ tự cột Excel.
COLUMNS = [
	("employee", "Mã NV", "Link", None, 110),
	("employee_name", "Họ tên", "Data", None, 150),
	("work_type", "Loại Hợp đồng", "Data", None, 100),
	("pay_mode", "Loại Hợp đồng (Status)", "Data", None, 80),
	("coefficient", "Hệ số lương", "Float", None, 65),
	("base_f", "Lương tháng", "Currency", "Lương ngày công", 120),
	("bhxh_g", "Lương đóng BHXH", "Currency", "Lương đóng BHXH", 120),
	("worked_days", "Số công làm việc", "Float", None, 75),
	("work_i", "Lương thực tế", "Currency", "Lương theo công", 120),
	("lunch_j", "Phụ cấp ăn trưa", "Currency", "Phụ cấp ăn trưa", 110),
	("phone", "Hỗ trợ điện thoại", "Currency", "Hỗ trợ điện thoại", 110),
	("fuel", "Hỗ trợ xăng xe, đi lại", "Currency", "Hỗ trợ xăng xe", 110),
	("kpi_bonus", "Thưởng KPI", "Currency", "Thưởng KPI", 110),
	("holiday_bonus", "Thưởng (Lễ/Tết)", "Currency", "Tiền thưởng", 110),
	("gross_k", "Lương thực lĩnh chưa trừ thuế TNCN, BHXH", "Currency", "Tổng thu nhập", 130),
	("personal_l", "Giảm trừ bản thân", "Currency", "Giảm trừ bản thân", 120),
	("dependents", "Số người phụ thuộc", "Int", None, 90),
	("deduction_n", "Tổng các khoản giảm trừ", "Currency", "Tổng giảm trừ gia cảnh", 120),
	("converted_o", "Thu nhập làm căn cứ quy đổi", "Currency", "Thu nhập quy đổi", 120),
	("taxable_p", "Thu nhập tính thuế", "Currency", "Thu nhập tính thuế", 120),
	("tax_q", "Thuế TNCN/PIT", "Currency", "Thuế TNCN (nộp thay)", 110),
	("ins_company_r", "Bảo hiểm công ty trả", "Currency", "BHXH - Công ty", 110),
	("ins_employee_s", "Bảo hiểm NLĐ trả", "Currency", "BHXH - NLĐ (nộp thay)", 110),
	("union_fee", "KPCĐ", "Currency", "KPCĐ - Công ty", 100),
	("net_t", "Thực lĩnh sau khi trừ TNCN, BHXH", "Currency", None, 130),
	("declared_u", "Thu nhập chịu thuế", "Currency", "Thu nhập chịu thuế kê khai", 130),
]

# Mẫu bảng lương GROSS 12/2026. Cột lấy từ nhiều component (tuple) là để kỳ có cả hai kiểu phiếu vẫn đủ số:
# chính thức sang GROSS nhưng thử việc, khoán, chuyên gia còn dùng cấu trúc cũ.
_EMPLOYEE_FUNDS = ("BHXH NLĐ đóng", "BHYT NLĐ đóng", "BHTN NLĐ đóng")
_COMPANY_FUNDS = ("BHXH công ty đóng", "BHYT công ty đóng", "BHTN công ty đóng")
GROSS_COLUMNS = [
	("employee", "Mã NV", "Link", None, 110),
	("employee_name", "Họ tên", "Data", None, 150),
	("work_type", "Loại Hợp đồng", "Data", None, 100),
	("pay_mode", "Loại Hợp đồng (Status)", "Data", None, 80),
	("coefficient", "Hệ số lương", "Float", None, 65),
	("base_f", "Lương tháng", "Currency", "Lương ngày công", 120),
	("bhxh_g", "Lương đóng BHXH", "Currency", "Lương đóng BHXH", 120),
	("worked_days", "Số công làm việc", "Float", None, 75),
	("diligence_days", "Đánh giá chuyên cần", "Float", None, 75),
	("work_i", "Lương thực tế", "Currency", "Lương theo công", 120),
	("lunch_j", "Phụ cấp ăn trưa", "Currency", "Phụ cấp ăn trưa", 110),
	("uniform", "Trang phục", "Currency", "Trang phục", 110),
	("phone", "Hỗ trợ điện thoại", "Currency", "Hỗ trợ điện thoại", 110),
	("fuel", "Hỗ trợ xăng xe, đi lại", "Currency", "Hỗ trợ xăng xe", 110),
	("kpi_bonus", "Thưởng KPI", "Currency", "Thưởng KPI", 110),
	("diligence_bonus", "Thưởng chuyên cần", "Currency", "Thưởng chuyên cần", 110),
	("duty", "Trực lãnh đạo/hotline", "Currency", "Trực lãnh đạo/hotline", 110),
	("holiday_bonus", "Thưởng (Lễ/Tết)", "Currency", "Tiền thưởng", 110),
	("ins_allowance", "Phụ cấp BH (NLĐ nghỉ hưu)", "Currency", "Phụ cấp BH (NLĐ nghỉ hưu)", 110),
	("gross_k", "Tổng thu nhập", "Currency", "Tổng thu nhập", 130),
	("declared_u", "TN chịu thuế", "Currency", "Thu nhập chịu thuế kê khai", 130),
	("exempt", "TN miễn thuế", "Currency", "Thu nhập miễn thuế", 120),
	("social_employee", "BHXH - NLĐ", "Currency", "BHXH NLĐ đóng", 110),
	("social_company", "BHXH - Công ty", "Currency", "BHXH công ty đóng", 110),
	("health_employee", "BHYT - NLĐ", "Currency", "BHYT NLĐ đóng", 110),
	("health_company", "BHYT - Công ty", "Currency", "BHYT công ty đóng", 110),
	("unemployment_employee", "BHTN - NLĐ", "Currency", "BHTN NLĐ đóng", 110),
	("unemployment_company", "BHTN - Công ty", "Currency", "BHTN công ty đóng", 110),
	("union_fee", "KPCĐ", "Currency", "KPCĐ - Công ty", 100),
	("ins_employee_s", "Tổng BH NLĐ đóng", "Currency", (*_EMPLOYEE_FUNDS, "BHXH - NLĐ (nộp thay)"), 110),
	("ins_company_r", "Tổng BH công ty đóng", "Currency", (*_COMPANY_FUNDS, "BHXH - Công ty"), 110),
	("personal_l", "Giảm trừ bản thân", "Currency", "Giảm trừ bản thân", 120),
	("dependents", "Số người phụ thuộc", "Int", None, 90),
	("deduction_n", "Tổng các khoản giảm trừ", "Currency", "Tổng giảm trừ gia cảnh", 120),
	("taxable_p", "Thu nhập tính thuế", "Currency", "Thu nhập tính thuế", 120),
	("tax_q", "Thuế TNCN/PIT", "Currency", ("Thuế TNCN NLĐ chịu", "Thuế TNCN (nộp thay)"), 110),
	("net_t", "Thực lĩnh", "Currency", None, 130),
]


def execute(filters=None):
	filters = frappe._dict(filters or {})
	slips = get_slips(filters)
	gross_period = any(s.custom_salary_type in GROSS_TYPES for s in slips)
	spec = GROSS_COLUMNS if gross_period else COLUMNS
	return get_columns(spec), get_data(slips, spec)


def get_columns(spec=None):
	return [
		{"label": _(label), "fieldname": key, "fieldtype": ftype, "width": width}
		| ({"options": "Employee"} if key == "employee" else {})
		| ({"precision": 2} if key == "coefficient" else {})
		for key, label, ftype, _comp, width in (spec or COLUMNS)
	]


def work_type(salary_type: str) -> str:
	# hiện đúng loại lao động (Chính thức/Thử việc/Bán thời gian/Khoán/Chuyên gia); gộp 2 loại toàn thời gian.
	if salary_type in ("Chính thức", "Thử việc", GROSS_OFFICIAL):
		return "Toàn thời gian"
	# "Bán thời gian GROSS" → "Bán thời gian": chữ GROSS đã nằm ở cột Status
	return (salary_type or "").removesuffix(" GROSS")


def pay_mode(salary_type: str) -> str:
	# mã chính sách: thử việc tự chịu thuế khấu trừ → GROSS (bảng lương 11/2026); còn lại công ty nộp thay
	return "GROSS" if salary_type in GROSS_TYPES or salary_type in TAX_WITHHELD_TYPES else "NET"


def get_slips(filters) -> list:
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

	meta = frappe.get_meta("Salary Slip")
	return frappe.get_all(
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
			*(f for f in ("custom_lunch_kept_days", "custom_diligence_days") if meta.has_field(f)),
			"payment_days",
			"total_working_days",
			"net_pay",
		],
		# tháng tách 2 phiếu (probation_split): dòng thử việc trước, dòng chính thức sau
		order_by="employee, start_date",
	)


def get_data(slips, spec):
	if not slips:
		return []

	amounts = component_amounts([s.name for s in slips])
	money_cols = [
		(key, (comp,) if isinstance(comp, str) else comp)
		for key, _l, ftype, comp, _w in spec
		if ftype == "Currency"
	]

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
			diligence_days=s.get("custom_diligence_days") or 0,
			dependents=s.custom_dependents_slip,
			net_t=flt(s.net_pay),
		)
		per_slip = amounts.get(s.name, {})
		for key, comps in money_cols:
			if comps:  # cột tiền lấy từ component; net_t lấy net_pay ở trên
				row[key] = sum(flt(per_slip.get(c)) for c in comps)
		if "exempt" in row and s.custom_salary_type not in GROSS_TYPES:
			row["exempt"] = row["lunch_j"]  # phiếu cấu trúc cũ không có component miễn thuế: chỉ ăn trưa
		data.append(row)
		for key, _comps in money_cols:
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

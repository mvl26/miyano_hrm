# Copyright (c) 2026, Miyano Việt Nam.
"""Phiếu lương GROSS (kỳ 01/2027 trở đi): component, thực lĩnh, bút toán, báo cáo, file Excel, mẫu in.

Dựng như `test_salary_slip_mvl`: tháng 6/2099 có 22 ngày công. Đặt sẵn ăn trưa 50.000 để không phụ thuộc site.
"""

import frappe
from erpnext.setup.doctype.employee.test_employee import make_employee
from frappe.tests.utils import FrappeTestCase, change_settings

from miyano_hrm.miyano_payroll.mvl import GROSS_OFFICIAL, GROSS_PARTTIME
from miyano_hrm.miyano_payroll.report.mvl_salary_register.mvl_salary_register import execute, get_columns
from miyano_hrm.miyano_payroll.salary_xlsx import CONSTANTS_ROW, HEADER_ROW, build_workbook
from miyano_hrm.miyano_payroll.settings import config_from_settings
from miyano_hrm.miyano_payroll.setup_mvl import (
	COMPONENT_ACCOUNT_NUMBERS,
	COMPONENTS,
	STRUCTURES,
	ensure_mvl_defaults,
)
from miyano_hrm.miyano_payroll.tests.test_salary_slip_mvl import (
	ensure_fiscal_year_2099,
	make_additional_salary,
	make_slip,
	make_ssa,
	mark_full_month,
	slip_amounts,
)
from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.vn_test_utils import default_company, print_like_print_view
from miyano_hrm.tests.work_calendar_fixture import set_company_weekdays

PAYROLL = {"payroll_based_on": "Attendance", "lunch_rate_per_day": 50_000}
PERIOD = {"month": 6, "year": 2099}


class GrossCase(PerTestRollback, FrappeTestCase):
	def setUp(self):
		super().setUp()
		# kỳ 2099 không có Bảng Công Tháng → tắt cổng đối soát trong test (như test_salary_slip_mvl)
		frappe.flags.skip_sheet_gate = True
		self.addCleanup(lambda: frappe.flags.pop("skip_sheet_gate", None))
		set_company_weekdays()
		ensure_fiscal_year_2099()
		ensure_mvl_defaults()

	def official(self, email, base=25_000_000, **kw):
		emp = make_employee(email, company=default_company())
		make_ssa(
			emp,
			**{
				"base": base,
				"custom_salary_type": GROSS_OFFICIAL,
				"custom_bhxh_salary": base,
				"custom_register_personal_deduction": 1,
				**kw,
			},
		)
		mark_full_month(emp)
		return emp

	def parttime(self, email, base, **kw):
		emp = make_employee(email, company=default_company())
		make_ssa(emp, base=base, custom_salary_type=GROSS_PARTTIME, **kw)
		mark_full_month(emp)
		return emp


class TestGrossSlip(GrossCase):
	@change_settings("Payroll Settings", PAYROLL)
	def test_insurance_and_tax_are_deducted_from_net(self):
		emp = self.official("gross_ft@codes.com", custom_dependents=1)
		for comp, amount in (
			("Trang phục", 400_000),
			("Hỗ trợ điện thoại", 500_000),
			("Hỗ trợ xăng xe", 1_300_000),
		):
			make_additional_salary(emp, comp, amount)
		ss = make_slip(emp, salary_type=GROSS_OFFICIAL)
		comp = slip_amounts(ss)

		self.assertEqual(comp["Phụ cấp ăn trưa"], 1_100_000)  # 22 x 50.000
		self.assertEqual(comp["Thưởng chuyên cần"], 660_000)  # 22 x 30.000
		self.assertEqual(comp["Tổng thu nhập"], 28_960_000)
		self.assertEqual(comp["Thu nhập miễn thuế"], 2_000_000)  # ăn + trang phục + điện thoại
		self.assertEqual(comp["Thu nhập chịu thuế kê khai"], 26_960_000)
		self.assertEqual(comp["Thu nhập tính thuế"], 2_635_000)
		self.assertEqual(comp["BHXH NLĐ đóng"], 2_000_000)
		self.assertEqual(comp["BHYT NLĐ đóng"], 375_000)
		self.assertEqual(comp["BHTN NLĐ đóng"], 250_000)
		self.assertEqual(comp["Thuế TNCN NLĐ chịu"], 131_750)
		self.assertEqual(ss.gross_pay, 28_960_000)
		self.assertEqual(ss.total_deduction, 2_625_000 + 131_750)
		self.assertEqual(ss.net_pay, 26_203_250)

	@change_settings("Payroll Settings", PAYROLL)
	def test_accrual_entry_balances_to_net_pay(self):
		# Nợ 6421 (thu nhập + BH, KPCĐ công ty) - Có (BH, thuế, KPCĐ) = phải trả người lao động = thực lĩnh
		emp = self.official("gross_jv@codes.com", custom_dependents=1)
		make_additional_salary(emp, "Hỗ trợ xăng xe", 5_000_000)
		ss = make_slip(emp, salary_type=GROSS_OFFICIAL)
		debit = sum(r.amount for r in ss.earnings if not r.do_not_include_in_accounts)
		credit = sum(r.amount for r in ss.deductions if not r.do_not_include_in_accounts)
		self.assertGreater(slip_amounts(ss)["Thuế TNCN NLĐ chịu"], 0)
		self.assertEqual(debit, ss.gross_pay + 25_000_000 * (0.215 + 0.02))
		self.assertEqual(debit - credit, ss.net_pay)

	@change_settings("Payroll Settings", PAYROLL)
	def test_hr_can_lower_assessed_diligence_days(self):
		emp = self.official("gross_diligence@codes.com", base=12_000_000)
		ss = make_slip(emp, salary_type=GROSS_OFFICIAL)
		self.assertEqual(ss.custom_diligence_days, 22)
		before = ss.net_pay
		ss.custom_diligence_deduct_days = 3
		ss.save()
		self.assertEqual(ss.custom_diligence_days, 19)
		self.assertEqual(slip_amounts(ss)["Thưởng chuyên cần"], 570_000)
		self.assertEqual(ss.net_pay, before - 90_000)
		ss.custom_diligence_deduct_days = 40  # trừ quá số công → 0, không âm
		ss.save()
		self.assertEqual(slip_amounts(ss)["Thưởng chuyên cần"], 0)

	@change_settings("Payroll Settings", PAYROLL)
	def test_retired_employee(self):
		emp = self.official("gross_retired@codes.com", base=5_800_000, custom_retired=1)
		ss = make_slip(emp, salary_type=GROSS_OFFICIAL)
		comp = slip_amounts(ss)
		self.assertEqual(comp["Phụ cấp BH (NLĐ nghỉ hưu)"], 1_247_000)
		for name in ("BHXH NLĐ đóng", "BHXH công ty đóng", "KPCĐ - Công ty", "Chi phí BH & KPCĐ công ty"):
			self.assertEqual(comp[name], 0, name)
		self.assertEqual(ss.net_pay, 5_800_000 + 1_100_000 + 660_000 + 1_247_000)

	@change_settings("Payroll Settings", PAYROLL)
	def test_parttime_withholding_and_commitment(self):
		ss = make_slip(self.parttime("gross_pt@codes.com", 5_555_556), salary_type=GROSS_PARTTIME)
		self.assertEqual((ss.gross_pay, ss.net_pay), (5_555_556, 5_000_000))
		ck = make_slip(
			self.parttime("gross_pt_ck@codes.com", 5_000_000, custom_tax_commitment=1),
			salary_type=GROSS_PARTTIME,
		)
		self.assertEqual((ck.total_deduction, ck.net_pay), (0, 5_000_000))

	@change_settings("Payroll Settings", PAYROLL)
	def test_phone_stays_taxable_on_net_slips(self):
		# miễn thuế điện thoại chỉ là luật của GROSS: phiếu NET kỳ cũ tính lại không được đổi số
		emp = make_employee("gross_net_phone@codes.com", company=default_company())
		make_ssa(emp, base=25_000_000, custom_salary_type="Chính thức")
		mark_full_month(emp)
		make_additional_salary(emp, "Hỗ trợ điện thoại", 500_000)
		comp = slip_amounts(make_slip(emp))
		self.assertEqual(comp["Thu nhập quy đổi"], 25_500_000)

	@change_settings("Payroll Settings", PAYROLL)
	def test_new_allowances_on_probation_slip_are_taxed(self):
		# thử việc giữ cấu trúc cũ: nhập trang phục / trực cho họ thì phải vào tổng thu nhập và chịu thuế,
		# không được cộng thẳng vào thực lĩnh mà tổng thu nhập và thuế không biết
		emp = make_employee("gross_tv_extra@codes.com", company=default_company())
		make_ssa(emp, base=20_000_000, custom_salary_type="Thử việc")
		mark_full_month(emp)
		make_additional_salary(emp, "Trang phục", 400_000)
		make_additional_salary(emp, "Trực lãnh đạo/hotline", 600_000)
		ss = make_slip(emp, salary_type="Thử việc")
		comp = slip_amounts(ss)
		self.assertEqual(comp["Tổng thu nhập"], ss.gross_pay)
		self.assertEqual(comp["Thu nhập tính thuế"], 18_000_000)  # 20tr x 0,85 + 1tr
		self.assertEqual(ss.net_pay, ss.gross_pay - 1_800_000)


class TestGrossSetup(GrossCase):
	def test_gross_structures_use_no_on_behalf_component(self):
		for name in (GROSS_OFFICIAL, GROSS_PARTTIME):
			_type, earnings, deductions = STRUCTURES[name]
			for comp in (*earnings, *deductions):
				self.assertNotIn("nộp thay", comp, name)
			doc = frappe.get_doc("Salary Structure", name)
			self.assertEqual(doc.docstatus, 1)

	def test_insurance_funds_post_to_their_own_accounts(self):
		expected = {"BHXH": "3383", "BHYT": "3384", "BHTN": "3386"}
		for fund, account in expected.items():
			for side in ("NLĐ đóng", "công ty đóng"):
				self.assertEqual(COMPONENT_ACCOUNT_NUMBERS[f"{fund} {side}"], account)
		self.assertEqual(COMPONENT_ACCOUNT_NUMBERS["Thuế TNCN NLĐ chịu"], "3335")

	def test_only_real_items_count_in_totals(self):
		excluded = {c[0]: c[3] for c in COMPONENTS}
		for comp in ("Thưởng chuyên cần", "Trang phục", "BHXH NLĐ đóng", "Thuế TNCN NLĐ chịu"):
			self.assertEqual(excluded[comp], 0, comp)
		for comp in ("Thu nhập miễn thuế", "BHXH công ty đóng", "Chi phí BH & KPCĐ công ty"):
			self.assertEqual(excluded[comp], 1, comp)

	def test_settings_seeded_once_and_read_by_engine(self):
		for field in ("diligence_rate_per_day", "lunch_tax_free_cap", "health_company_rate"):
			frappe.db.delete("Singles", {"doctype": "Payroll Settings", "field": field})
		frappe.clear_document_cache("Payroll Settings", "Payroll Settings")
		# chưa lưu bao giờ → mặc định, không phải 0
		self.assertEqual(config_from_settings().diligence_rate, 30_000)
		self.assertAlmostEqual(config_from_settings().health_company, 0.03)
		ensure_mvl_defaults()
		self.assertEqual(frappe.db.get_single_value("Payroll Settings", "lunch_tax_free_cap"), 1_200_000)
		# HR đặt 0 (bỏ thưởng chuyên cần) → migrate sau không ghi đè
		frappe.db.set_single_value("Payroll Settings", "diligence_rate_per_day", 0)
		ensure_mvl_defaults()
		self.assertEqual(config_from_settings().diligence_rate, 0)

	def test_fund_rates_cannot_exceed_the_total(self):
		s = frappe.get_single("Payroll Settings")
		s.health_employee_rate = 0.2  # tổng BH NLĐ chỉ 10,5% → BHXH sẽ âm
		with self.assertRaisesRegex(frappe.ValidationError, "Health insurance"):
			s.save()


class TestGrossRegister(GrossCase):
	def register(self):
		return execute(frappe._dict({"company": default_company(), **PERIOD}))

	@change_settings("Payroll Settings", PAYROLL)
	def test_gross_period_uses_gross_columns(self):
		emp = self.official("gross_reg@codes.com", custom_dependents=1)
		make_additional_salary(emp, "Trang phục", 400_000)
		ss = make_slip(emp, salary_type=GROSS_OFFICIAL)
		ss.submit()
		columns, data = self.register()
		row = next(r for r in data if r.get("employee") == emp)

		labels = [c["label"] for c in columns]
		for label in (
			"Diligence Rating",
			"Tax-exempt Income",
			"Health Insurance - Employee",
			"Unemployment Insurance - Employer",
			"Net Pay",
		):
			self.assertIn(label, labels)
		self.assertNotIn("Income Basis for Conversion", labels)
		self.assertEqual((row["work_type"], row["pay_mode"]), ("Full-time", "GROSS"))
		self.assertEqual(row["ins_employee_s"], 2_625_000)  # tổng ba quỹ
		self.assertEqual(row["ins_company_r"], 5_375_000)
		# tờ giấy phải tự cộng được: các khoản thu nhập = Tổng thu nhập; tổng - BH - thuế = thực lĩnh
		parts = "work_i lunch_j uniform phone fuel kpi_bonus diligence_bonus duty holiday_bonus ins_allowance".split()
		self.assertEqual(sum(row[p] for p in parts), row["gross_k"])
		self.assertEqual(row["gross_k"] - row["ins_employee_s"] - row["tax_q"], row["net_t"])
		self.assertEqual(row["net_t"], ss.net_pay)

	@change_settings("Payroll Settings", PAYROLL)
	def test_mixed_period_keeps_tax_of_old_structures(self):
		# 01/2027: chính thức sang GROSS, thử việc giữ cấu trúc cũ → thuế thử việc vẫn phải hiện
		self.official("gross_mix_ft@codes.com")
		ft = frappe.db.get_value("Employee", {"user_id": "gross_mix_ft@codes.com"})
		make_slip(ft, salary_type=GROSS_OFFICIAL).submit()
		tv = make_employee("gross_mix_tv@codes.com", company=default_company())
		make_ssa(tv, base=25_000_000, custom_salary_type="Thử việc")
		mark_full_month(tv)
		slip = make_slip(tv, salary_type="Thử việc")
		slip.submit()
		_columns, data = self.register()
		row = next(r for r in data if r.get("employee") == tv)
		self.assertEqual(row["tax_q"], 2_125_000)
		self.assertEqual(row["net_t"], slip.net_pay)

	@change_settings("Payroll Settings", PAYROLL)
	def test_net_period_keeps_the_old_template(self):
		emp = make_employee("gross_reg_net@codes.com", company=default_company())
		make_ssa(emp, base=25_000_000, custom_salary_type="Chính thức")
		mark_full_month(emp)
		make_slip(emp).submit()
		self.assertEqual(self.register()[0], get_columns())

	@change_settings("Payroll Settings", PAYROLL)
	def test_excel_has_rates_above_each_fund(self):
		make_slip(self.official("gross_xlsx@codes.com"), salary_type=GROSS_OFFICIAL).submit()
		columns, data = self.register()
		ws = build_workbook(columns, data, PERIOD, config=config_from_settings()).worksheets[0]
		at = {ws.cell(HEADER_ROW, c).value: c for c in range(1, ws.max_column + 1)}
		for label, value in (
			("Social Insurance - Employee", 0.08),
			("Social Insurance - Employer", 0.175),
			("Health Insurance - Employee", 0.015),
			("Health Insurance - Employer", 0.03),
			("Unemployment Insurance - Employee", 0.01),
			("Unemployment Insurance - Employer", 0.01),
			("Trade Union Fee", 0.02),
			("Diligence Bonus", 30_000),
		):
			self.assertAlmostEqual(ws.cell(CONSTANTS_ROW, at[label]).value, value, msg=label)


class TestGrossPrintAndSplit(GrossCase):
	@change_settings("Payroll Settings", PAYROLL)
	def test_payslip_prints_deductions_and_never_says_on_behalf(self):
		frappe.reload_doc("miyano_payroll", "print_format", "phieu_luong_mvl", force=True)
		ss = make_slip(self.official("gross_print@codes.com"), salary_type=GROSS_OFFICIAL)
		ss.submit()
		html = print_like_print_view("Salary Slip", ss.name, "Phiếu lương MVL")
		for text in ("GROSS", "Thưởng chuyên cần", "BHXH", "BHYT", "BHTN", "Thu nhập miễn thuế", "THỰC LĨNH"):
			self.assertIn(text, html)
		self.assertNotIn("nộp thay", html)

	@change_settings("Payroll Settings", PAYROLL)
	def test_month_turning_official_on_gross_still_splits(self):
		# thử việc → chính thức GROSS giữa kỳ: vẫn phải lập 2 phiếu như cấu trúc Chính thức NET
		from frappe.utils import getdate

		from miyano_hrm.miyano_payroll import probation_split

		emp = make_employee("gross_split@codes.com", company=default_company())
		frappe.db.set_value(
			"Employee", emp, {"date_of_joining": "2099-05-01", "final_confirmation_date": "2099-06-16"}
		)
		make_ssa(emp, base=20_000_000, custom_salary_type=GROSS_OFFICIAL, from_date="2099-06-16")
		self.assertEqual(
			probation_split.split_date(emp, getdate("2099-06-01"), getdate("2099-06-30")),
			getdate("2099-06-16"),
		)
		# phiếu GROSS cho kỳ nằm trọn trước ngày chính thức → chặn, như NET
		slip = frappe._dict(
			salary_structure=GROSS_OFFICIAL, employee=emp, start_date="2099-06-01", end_date="2099-06-15"
		)
		with self.assertRaises(frappe.ValidationError):
			probation_split.check_official_before_confirmation(slip)

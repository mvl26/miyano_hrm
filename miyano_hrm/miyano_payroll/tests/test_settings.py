# Copyright (c) 2026, Miyano Việt Nam.
"""Tham số lương MVL ở tab "Lương Miyano (VN)" của Payroll Settings.

Chuyển từ `hrms/vn_payroll/tests/test_settings.py` của fork `0c2e5de`, đổi import. Khác fork:
- fork nạp lại JSON chuẩn của Payroll Settings (`reload_doc`) vì trường MVL nằm trong JSON đó; ở `miyano_hrm`
  chúng là Custom Field (fixtures, Task 5 + Task 13), `migrate` đã tạo, nên bỏ;
- không chuyển `test_hr_manager_can_edit_payroll_settings`: quyền trong JSON fork không chuyển (spec mục 5.3),
  quyền trên site do ma trận RBAC ghi (inventory mục 7.4, `cho-nguoi-dung.md` Q-T5-2);
- không chuyển `tests/test_merge_mvl_payroll_settings.py` (patch `merge_mvl_payroll_settings` đã chạy trên
  production, không chuyển). Thay bằng `TestPayrollSettingsReadsMvlFields`;
- `test_rates_must_be_fractions` gieo tham số trước và đòi đúng lỗi tỷ lệ: không gieo thì lỗi thiếu trường bắt
  buộc cũng là `ValidationError`, test qua mà không kiểm gì.
"""

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.miyano_payroll.settings import config_from_settings
from miyano_hrm.miyano_payroll.setup_mvl import ensure_mvl_defaults
from miyano_hrm.tests.isolation import PerTestRollback


class TestMVLSettings(PerTestRollback, FrappeTestCase):
	def tearDown(self):
		super().tearDown()
		frappe.clear_cache(doctype="Payroll Settings")

	def test_mvl_parameters_live_in_payroll_settings(self):
		# MỘT trang cài đặt lương: không còn doctype riêng cho tham số MVL
		meta = frappe.get_meta("Payroll Settings")
		for field in (
			"personal_deduction",
			"dependent_deduction",
			"lunch_rate_per_day",
			"probation_coefficient",
			"insurance_company_rate",
			"insurance_employee_rate",
			"union_fee_rate",
			"tax_brackets",
			"grossup_brackets",
		):
			self.assertTrue(meta.has_field(field), field)

	def test_config_from_settings_matches_defaults(self):
		ensure_mvl_defaults()
		cfg = config_from_settings()
		self.assertEqual(cfg.personal_deduction, 15_500_000)
		self.assertEqual(cfg.dependent_deduction, 6_200_000)
		self.assertEqual(cfg.lunch_rate, 35_000)
		self.assertAlmostEqual(cfg.ins_company, 0.215)
		self.assertAlmostEqual(cfg.ins_employee, 0.105)
		self.assertEqual(len(cfg.tax_brackets), 5)
		self.assertEqual(len(cfg.grossup_brackets), 5)
		self.assertEqual(cfg.tax_brackets[-1][0], float("inf"))  # bậc cuối = vô cực
		self.assertEqual(cfg.grossup_brackets[-1][0], float("inf"))

	def test_config_drives_the_same_engine_numbers(self):
		# đọc settings → chạy engine → khớp đúng oracle Tạ Trường Xuân của doc
		from miyano_hrm.miyano_payroll.mvl import MVLInput, compute_mvl

		ensure_mvl_defaults()
		cfg = config_from_settings()
		r = compute_mvl(MVLInput("Chính thức", 25_000_000, 25_000_000, 1, True, 21, 22, 22), cfg)
		self.assertEqual(r.Q, 173_684)
		self.assertEqual(r.T, 25_735_000)


class TestUnionFeeRate(PerTestRollback, FrappeTestCase):
	def tearDown(self):
		super().tearDown()
		frappe.clear_cache(doctype="Payroll Settings")

	def test_union_fee_rate_read_from_settings(self):
		ensure_mvl_defaults()
		frappe.db.set_single_value("Payroll Settings", "union_fee_rate", 0.02)
		self.assertAlmostEqual(config_from_settings().union_fee_rate, 0.02)

	def test_seed_when_missing_keeps_hr_zero(self):
		frappe.db.delete("Singles", {"doctype": "Payroll Settings", "field": "union_fee_rate"})
		ensure_mvl_defaults()
		self.assertAlmostEqual(frappe.db.get_single_value("Payroll Settings", "union_fee_rate"), 0.02)
		# HR cố ý đặt 0 (không thu KPCĐ) → migrate sau không được ghi đè
		frappe.db.set_single_value("Payroll Settings", "union_fee_rate", 0)
		ensure_mvl_defaults()
		self.assertEqual(frappe.db.get_single_value("Payroll Settings", "union_fee_rate"), 0)
		self.assertEqual(config_from_settings().union_fee_rate, 0)

	def test_rates_must_be_fractions(self):
		# nhãn ghi "(%)" nhưng giá trị là tỷ lệ (0,02): HR gõ 2 sẽ thành KPCĐ = 200% lương đóng BHXH
		ensure_mvl_defaults()
		s = frappe.get_single("Payroll Settings")
		for field in ("union_fee_rate", "insurance_company_rate", "insurance_employee_rate"):
			s.reload()
			s.set(field, 2)
			with self.assertRaisesRegex(frappe.ValidationError, "tỷ lệ", msg=field):
				s.save()

	def test_a_fraction_saves(self):
		ensure_mvl_defaults()
		s = frappe.get_single("Payroll Settings")
		s.union_fee_rate = 0.02
		s.save()
		self.assertAlmostEqual(frappe.db.get_single_value("Payroll Settings", "union_fee_rate"), 0.02)


class TestPayrollSettingsReadsMvlFields(PerTestRollback, FrappeTestCase):
	"""Thay `test_merge_mvl_payroll_settings` của fork: engine đọc tham số và hai bảng bậc từ chính Payroll
	Settings (Custom Field + DocType con MVL của `miyano_hrm`), không từ hằng trong code."""

	def tearDown(self):
		super().tearDown()
		frappe.clear_cache(doctype="Payroll Settings")

	def test_engine_reads_what_hr_saved(self):
		ensure_mvl_defaults()
		s = frappe.get_single("Payroll Settings")
		s.personal_deduction = 11_000_000
		s.dependent_deduction = 4_400_000
		s.lunch_rate_per_day = 40_000
		s.probation_coefficient = 0.9
		s.insurance_company_rate = 0.2
		s.insurance_employee_rate = 0.1
		s.union_fee_rate = 0.01
		s.set("tax_brackets", [])
		s.append("tax_brackets", {"threshold_upto": 5_000_000, "rate": 5, "subtract": 0})
		s.append("tax_brackets", {"threshold_upto": None, "rate": 10, "subtract": 250_000})
		s.set("grossup_brackets", [])
		s.append("grossup_brackets", {"threshold_upto": None, "subtract": 250_000, "divisor": 0.9})
		s.save()

		cfg = config_from_settings()
		self.assertEqual(
			(cfg.personal_deduction, cfg.dependent_deduction, cfg.lunch_rate, cfg.probation_coef),
			(11_000_000, 4_400_000, 40_000, 0.9),
		)
		self.assertAlmostEqual(cfg.ins_company, 0.2)
		self.assertAlmostEqual(cfg.ins_employee, 0.1)
		self.assertAlmostEqual(cfg.union_fee_rate, 0.01)
		# phần trăm trên bảng → tỷ lệ; bậc cuối trống = vô cực; xếp theo ngưỡng
		self.assertEqual(cfg.tax_brackets, [(5_000_000, 0.05, 0), (float("inf"), 0.10, 250_000)])
		self.assertEqual(cfg.grossup_brackets, [(float("inf"), 250_000, 0.9)])

	def test_bracket_tables_are_child_doctypes_of_this_app(self):
		meta = frappe.get_meta("Payroll Settings")
		self.assertEqual(meta.get_field("tax_brackets").options, "Mvl Tax Bracket")
		self.assertEqual(meta.get_field("grossup_brackets").options, "Mvl Grossup Bracket")
		for child in ("Mvl Tax Bracket", "Mvl Grossup Bracket"):
			self.assertEqual(frappe.db.get_value("DocType", child, "module"), "Miyano Payroll", child)

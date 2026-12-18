# Copyright (c) 2026, Miyano Việt Nam.
"""Engine lương GROSS (áp dụng từ kỳ 01/2027): BHXH + thuế TNCN trừ vào lương, công ty không nộp thay.

Số đối chiếu là các dòng của bảng lương mẫu GROSS (sheet `Salary 12.2026` và `Salary 1.2026 (2)`), gọi theo STT.
Mẫu dùng công chuẩn 23, ăn trưa 50.000/buổi. Engine thuần nên là plain unittest.
"""

import unittest
from dataclasses import replace

from miyano_hrm.miyano_payroll.mvl import (
	GROSS_OFFICIAL,
	GROSS_PARTTIME,
	MVLInput,
	compute_mvl,
	default_config,
)


def official(base, dependents=0, taxable=0, exempt=0, lunch_days=23, **kw):
	"""Một dòng "Toàn thời gian" của mẫu: đủ 23 công, lương BHXH = lương tháng, có giảm trừ bản thân."""
	return MVLInput(
		GROSS_OFFICIAL,
		base,
		base,
		dependents,
		True,
		lunch_days,
		23,
		23,
		taxable,
		exempt_allowance=exempt,
		**kw,
	)


class TestGrossOfficial(unittest.TestCase):
	def setUp(self):
		self.cfg = replace(default_config(), lunch_rate=50_000)

	def test_row1_lunch_fixed_uniform_and_duty(self):
		# STT 1: ăn khoán 1tr (20 buổi), trang phục 400k + điện thoại 500k miễn thuế, xăng 2tr + trực 1,6tr
		r = compute_mvl(official(25_000_000, 2, 2_000_000 + 1_600_000, 900_000, lunch_days=20), self.cfg)
		self.assertEqual(r.diligence, 690_000)  # 23 công x 30.000
		self.assertEqual(r.K, 31_190_000)
		self.assertEqual(r.exempt, 1_900_000)
		self.assertEqual(r.U, 29_290_000)
		self.assertEqual(r.N, 27_900_000)
		self.assertEqual(r.Q, 0)
		self.assertEqual(r.T, 28_565_000)

	def test_row2_progressive_tax_is_withheld_without_gross_up(self):
		r = compute_mvl(official(25_000_000, 1, 1_300_000, 900_000), self.cfg)
		self.assertEqual(r.K, 29_040_000)
		self.assertEqual(r.P, 2_665_000)  # TN chịu thuế - BH NLĐ - giảm trừ, không quy đổi
		self.assertEqual(r.Q, 133_250)
		self.assertEqual(r.T, 26_281_750)  # K - S - Q

	def test_row3_matches_net_salary_after_insurance(self):
		r = compute_mvl(official(12_000_000, 0, 350_000, 300_000), self.cfg)
		self.assertEqual((r.K, r.S, r.Q, r.T), (14_490_000, 1_260_000, 0, 13_230_000))

	def test_row7_insurance_is_split_by_fund(self):
		r = compute_mvl(official(13_500_000, 0, 300_000, 500_000), self.cfg)
		self.assertEqual(
			(r.social_employee, r.health_employee, r.unemployment_employee), (1_080_000, 202_500, 135_000)
		)
		self.assertEqual(
			(r.social_company, r.health_company, r.unemployment_company), (2_362_500, 405_000, 135_000)
		)
		self.assertEqual((r.S, r.R, r.X), (1_417_500, 2_902_500, 270_000))

	def test_split_always_adds_up_to_the_total(self):
		# lương lẻ: làm tròn từng quỹ riêng thì lệch tổng 1 đồng → bút toán lệch phiếu
		for base in (13_333_333, 7_777_777, 5_555_555):
			r = compute_mvl(official(base), self.cfg)
			self.assertEqual(r.social_employee + r.health_employee + r.unemployment_employee, r.S, base)
			self.assertEqual(r.social_company + r.health_company + r.unemployment_company, r.R, base)

	def test_month_salary_bonus_reaches_second_bracket(self):
		# sheet `Salary 1.2026 (2)` STT 1: thưởng = 1 tháng lương → bậc 10%
		r = compute_mvl(
			official(25_000_000, 2, 25_000_000 + 2_000_000 + 1_600_000, 900_000, lunch_days=20), self.cfg
		)
		self.assertEqual((r.P, r.Q, r.T), (23_765_000, 1_876_500, 51_688_500))

	def test_row12_retired_gets_company_insurance_in_salary(self):
		# STT 12 đã nghỉ hưu: không đóng BH/KPCĐ, 21,5% lương BH trả vào lương. Mẫu: thực lĩnh 9.237.000
		r = compute_mvl(official(5_800_000, 0, 150_000, 200_000, retired=True), self.cfg)
		self.assertEqual(r.insurance_allowance, 1_247_000)
		self.assertEqual((r.S, r.R, r.X), (0, 0, 0))
		self.assertEqual(r.K, 7_990_000 + 1_247_000)
		self.assertEqual(r.T, 9_237_000)

	def test_lunch_above_the_cap_is_taxable(self):
		# trần miễn thuế 1,2tr: 30 buổi = 1,5tr → 300k chịu thuế
		r = compute_mvl(official(25_000_000, lunch_days=30), self.cfg)
		self.assertEqual(r.J, 1_500_000)
		self.assertEqual(r.exempt, 1_200_000)

	def test_diligence_follows_assessed_days(self):
		# cột "Đánh giá chuyên cần": HR hạ số ngày thì chỉ thưởng chuyên cần giảm, lương theo công giữ nguyên
		r = compute_mvl(official(12_000_000, diligence_days=20), self.cfg)
		self.assertEqual((r.I, r.diligence), (12_000_000, 600_000))

	def test_diligence_defaults_to_worked_days(self):
		inp = replace(official(23_000_000), worked_days=20.5)
		r = compute_mvl(inp, self.cfg)
		self.assertEqual((r.I, r.diligence), (20_500_000, 615_000))


class TestGrossParttime(unittest.TestCase):
	def setUp(self):
		self.cfg = replace(default_config(), lunch_rate=50_000)

	def parttime(self, base, **kw):
		return compute_mvl(MVLInput(GROSS_PARTTIME, base, 0, 0, False, 10, 23, 23, **kw), self.cfg)

	def test_row13_resident_withholds_10pct_of_gross(self):
		r = self.parttime(5_555_556)
		self.assertEqual((r.K, r.P, r.Q, r.T), (5_555_556, 5_555_556, 555_556, 5_000_000))
		self.assertEqual((r.J, r.diligence), (0, 0))  # bán thời gian không ăn trưa, không chuyên cần

	def test_row14_non_resident_withholds_20pct(self):
		r = self.parttime(3_750_000, is_resident=False)
		self.assertEqual((r.Q, r.T), (750_000, 3_000_000))

	def test_row15_tax_commitment_withholds_nothing(self):
		r = self.parttime(5_000_000, tax_commitment=True)
		self.assertEqual((r.P, r.Q, r.T), (0, 0, 5_000_000))

	def test_registered_resident_uses_family_deduction_like_net(self):
		# cùng luật đã chốt 30/10/2026 cho bán thời gian NET: có đăng ký giảm trừ → lũy tiến
		r = compute_mvl(MVLInput(GROSS_PARTTIME, 20_000_000, 0, 0, True, 0, 23, 23), self.cfg)
		self.assertEqual((r.N, r.P, r.Q), (15_500_000, 4_500_000, 225_000))

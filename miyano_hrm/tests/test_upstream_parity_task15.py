# Copyright (c) 2026, Miyano Việt Nam.
"""Phần fork xoá khỏi `hrms` mà ta bỏ, theo upstream (Task 15): với công ty Việt Nam hành vi không đổi.

Fork xoá mã regional India/UAE (`hrms/regional/*`, nhánh `run_regional_setup` trong `hrms/overrides/company.py`).
Mã đó chỉ chạy với công ty India/UAE; Miyano là công ty VN, nên hrms gốc phải cho kết quả như fork.
"""

import json

import frappe
from frappe.tests.utils import FrappeTestCase
from hrms.overrides import company as hrms_company

from miyano_hrm.tests.isolation import PerTestRollback


class TestRegionalCodeIsInertForVietnam(PerTestRollback, FrappeTestCase):
	def test_there_is_no_regional_setup_for_vietnam(self):
		self.assertEqual(frappe.scrub("Vietnam"), "vietnam")
		with self.assertRaises(ImportError):
			frappe.get_attr("hrms.regional.vietnam.setup.setup")
		# `run_regional_setup` nuốt ImportError: không làm gì, không nổ
		self.assertIsNone(hrms_company.run_regional_setup("Vietnam"))

	def test_no_regional_salary_components_for_vietnam(self):
		path = frappe.get_app_path("hrms", "regional", "vietnam", "data", "salary_components.json")
		self.assertEqual(json.loads(hrms_company.read_data_file(path)), {})

	def test_making_company_fixtures_adds_nothing_regional(self):
		# Gieo mặc định có sẵn thì chạy lại là no-op: số Salary Component không đổi.
		if not frappe.db.exists("Salary Component", "Basic"):
			self.skipTest("site chưa có Salary Component mặc định của hrms")
		before = frappe.db.count("Salary Component")
		hrms_company.make_salary_components("Vietnam")
		self.assertEqual(frappe.db.count("Salary Component"), before)

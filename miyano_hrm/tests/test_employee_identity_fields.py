# Copyright (c) 2026, Miyano Việt Nam.
"""Trường định danh VN trên Employee (spec fork `employee-vn-identity-fields.md`), chuyển ở Task 5.

Chỉ kiểm ở mức fixture: tạo Custom Field lúc chạy test là DDL (implicit commit). Áp lên site là bước
`bench migrate`. Test bản dịch "Tax ID" → "Mã số thuế" của fork đi cùng bản dịch ở Task 17.
"""

import json

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm import hooks
from miyano_hrm.tests.isolation import PerTestRollback

CCCD = "Employee-custom_citizen_id"
BHXH = "Employee-custom_social_insurance_no"


def load_fixture_fields():
	path = frappe.get_app_path("miyano_hrm", "fixtures", "custom_field.json")
	with open(path, encoding="utf-8") as f:
		return {row["name"]: row for row in json.load(f)}


class TestEmployeeIdentityFixtures(PerTestRollback, FrappeTestCase):
	def test_fixture_json_has_identity_fields(self):
		rows = load_fixture_fields()

		cccd = rows[CCCD]
		self.assertEqual(cccd["dt"], "Employee")
		self.assertEqual(cccd["fieldtype"], "Data")
		self.assertEqual(cccd["label"], "Citizen ID No.")
		self.assertEqual(cccd["insert_after"], "marital_status")
		self.assertEqual(cccd["unique"], 0)
		self.assertEqual(cccd["reqd"], 0)

		bhxh = rows[BHXH]
		self.assertEqual(bhxh["dt"], "Employee")
		self.assertEqual(bhxh["fieldtype"], "Data")
		self.assertEqual(bhxh["label"], "Social Insurance Book No.")
		self.assertEqual(bhxh["insert_after"], "custom_citizen_id")

	def test_hooks_filter_includes_identity_fields(self):
		for entry in hooks.fixtures:
			if isinstance(entry, dict) and entry.get("dt") == "Custom Field":
				names = set(entry["filters"]["name"][1])
				self.assertIn(CCCD, names)
				self.assertIn(BHXH, names)
				return
		self.fail("hooks.py không có mục fixtures cho Custom Field")

	def test_insert_anchor_exists_on_employee(self):
		# marital_status phải có trên Employee để insert_after có hiệu lực
		self.assertTrue(frappe.get_meta("Employee").has_field("marital_status"))

	def test_identity_fields_on_employee_meta(self):
		meta = frappe.get_meta("Employee")
		self.assertEqual(meta.get_field("custom_citizen_id").fieldtype, "Data")
		self.assertEqual(meta.get_field("custom_social_insurance_no").fieldtype, "Data")

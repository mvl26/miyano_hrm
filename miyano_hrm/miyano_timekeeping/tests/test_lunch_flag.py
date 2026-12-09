# Copyright (c) 2026, Miyano Việt Nam.
"""Miyano — số buổi ăn trưa ghi nhận per-Attendance (nguồn duy nhất).

Cờ `custom_lunch` tính từ checkin (đúng luật cũ), report/Bảng Công Tháng/phiếu lương đều đếm từ cờ.

Chuyển từ `hrms/hr/doctype/attendance/test_lunch_flag.py` của fork `0c2e5de`. Task 7 chuyển phần fixtures
(trường cờ ăn trưa trên Attendance đi cùng fixtures mã công). Phần còn lại cần `vn_payroll/lunch.py`
(`lunch_flag_for_attendance`, `count_lunch_days`, …) và `Attendance.set_lunch_flag`, chuyển ở Task 13.
"""

import json

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm import hooks
from miyano_hrm.tests.isolation import PerTestRollback


def custom_fields():
	path = frappe.get_app_path("miyano_hrm", "fixtures", "custom_field.json")
	with open(path, encoding="utf-8") as f:
		return {c["name"]: c for c in json.load(f)}


class TestLunchFlagFixture(PerTestRollback, FrappeTestCase):
	"""L1 — field cờ ăn trưa trên Attendance."""

	def test_custom_lunch_field_defined(self):
		cf = custom_fields().get("Attendance-custom_lunch")
		self.assertIsNotNone(cf, "thiếu Custom Field Attendance-custom_lunch")
		self.assertEqual(cf["dt"], "Attendance")
		self.assertEqual(cf["fieldtype"], "Check")

	def test_custom_lunch_in_hooks_filter(self):
		names = set()
		for entry in hooks.fixtures:
			if isinstance(entry, dict) and entry.get("dt") == "Custom Field":
				nf = (entry.get("filters") or {}).get("name")
				if isinstance(nf, list | tuple) and nf and nf[0] == "in":
					names |= set(nf[1])
		self.assertIn("Attendance-custom_lunch", names)

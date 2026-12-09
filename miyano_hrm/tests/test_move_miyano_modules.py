# Copyright (c) 2026, Miyano Việt Nam.
"""Test patch `move_miyano_modules` (Task 19).

Chạy bằng `bench --site miyano2 run-tests --app miyano_hrm --module miyano_hrm.tests.test_move_miyano_modules`.
"""

import json

import frappe
from frappe.modules.import_file import import_file_by_path
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.patches.v1_0 import move_miyano_modules as patch
from miyano_hrm.tests.isolation import PerTestRollback

DOCTYPE = "Business Trip"
REIMPORT_DOCTYPE = "Attendance Code"
REIMPORT_JSON = "miyano_timekeeping/doctype/attendance_code/attendance_code.json"


def read_json(path):
	with open(path, encoding="utf-8") as handle:
		return json.load(handle)


class TestMoveMiyanoModules(PerTestRollback, FrappeTestCase):
	def test_module_map_covers_every_json(self):
		table = patch.module_map()
		paths = list(patch.scan_json_files())
		self.assertTrue(paths)
		for path, module in paths:
			doc = read_json(path)
			self.assertEqual(table[(doc["doctype"], doc["name"])], doc["module"], path)
			self.assertEqual(doc["module"], module, path)
		self.assertEqual(len(table), len(paths))

	def test_module_map_covers_every_record_type(self):
		types = {doctype for doctype, _name in patch.module_map()}
		self.assertEqual(
			types,
			{
				"DocType",
				"Report",
				"Page",
				"Print Format",
				"Dashboard Chart Source",
				"Dashboard Chart",
				"Number Card",
				"Dashboard",
			},
		)
		self.assertIn(("Dashboard", "Working Hours"), patch.module_map())
		self.assertEqual(patch.module_map()[("Report", "MVL Salary Register")], "Miyano Payroll")

	def test_execute_moves_records(self):
		for (doctype, name), _module in patch.module_map().items():
			if frappe.db.exists(doctype, name):
				frappe.db.set_value(doctype, name, "module", "HR", update_modified=False)
		patch.execute()
		checked = 0
		for (doctype, name), module in patch.module_map().items():
			if frappe.db.exists(doctype, name):
				self.assertEqual(frappe.db.get_value(doctype, name, "module"), module, (doctype, name))
				checked += 1
		self.assertGreater(checked, 0)

	def test_execute_keeps_modified_and_is_idempotent(self):
		modified = frappe.db.get_value("DocType", DOCTYPE, "modified")
		frappe.db.set_value("DocType", DOCTYPE, "module", "HR", update_modified=False)
		patch.execute()
		patch.execute()
		self.assertEqual(frappe.db.get_value("DocType", DOCTYPE, "module"), "Miyano Business Trip")
		self.assertEqual(frappe.db.get_value("DocType", DOCTYPE, "modified"), modified)

	def test_execute_skips_custom_doctype(self):
		# DocType tạo trên giao diện (custom = 1) không phải code của fork: không đụng tới
		frappe.db.set_value("DocType", DOCTYPE, {"module": "HR", "custom": 1}, update_modified=False)
		patch.execute()
		self.assertEqual(frappe.db.get_value("DocType", DOCTYPE, "module"), "HR")

	def test_execute_creates_missing_module_defs(self):
		for module in patch.NEW_MODULES:
			frappe.db.delete("Module Def", {"name": module})
		patch.execute()
		for module in patch.NEW_MODULES:
			self.assertEqual(frappe.db.get_value("Module Def", module, "app_name"), "miyano_hrm")

	def test_execute_skips_records_missing_on_site(self):
		frappe.db.delete("Print Format", {"name": "Giay Di Duong"})
		patch.execute()  # không lỗi, không tạo bản ghi
		self.assertFalse(frappe.db.exists("Print Format", "Giay Di Duong"))

	def test_changed_module_json_is_reimported(self):
		"""Chứng minh lý do của patch với DocType: mã băm đổi thì `sync_all` nạp lại, module về như JSON."""
		path = frappe.get_app_path("miyano_hrm", REIMPORT_JSON)
		frappe.db.set_value(
			"DocType", REIMPORT_DOCTYPE, {"module": "HR", "migration_hash": "stale"}, update_modified=False
		)
		imported = import_file_by_path(path, force=False)
		self.assertTrue(imported)
		self.assertEqual(frappe.db.get_value("DocType", REIMPORT_DOCTYPE, "module"), "Miyano Timekeeping")

# Copyright (c) 2026, Miyano Việt Nam.
"""Chuyển Employment Contract và module `Miyano HR` của `miyano_erp` sang `Miyano HRM` (spec mục 5.9).

Test không tạo hay xoá Module Def bằng ORM (`ModuleDef.on_update/on_trash` có thể sửa modules.txt ở chế độ
developer) và không DDL, nên rollback cuối lớp thu hồi được mọi thay đổi.
"""

from unittest import mock

import frappe
from frappe.model.base_document import get_controller
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.miyano_hrm import hr_module_move as move


def ensure_old_module_def():
	"""Dựng Module Def `Miyano HR` (custom, không qua ORM) khi site chưa có."""
	if not frappe.db.exists("Module Def", move.OLD_MODULE):
		frappe.get_doc(
			{"doctype": "Module Def", "module_name": move.OLD_MODULE, "app_name": "miyano_erp", "custom": 1}
		).db_insert()


def make_property_setter(module):
	return frappe.get_doc(
		{
			"doctype": "Property Setter",
			"doctype_or_field": "DocType",
			"doc_type": move.DOCTYPE,
			"field_name": "",
			"property": "sort_order",
			"value": "ASC",
			"property_type": "Data",
			"module": module,
		}
	).insert(ignore_permissions=True)


class TestHrModuleMove(FrappeTestCase):
	def setUp(self):
		# FrappeTestCase chỉ hoàn lại database sau cả lớp: mỗi test tự hoàn lại phần mình sửa.
		frappe.db.savepoint("hr_move_test")
		self.addCleanup(frappe.clear_cache)
		self.addCleanup(frappe.db.rollback, save_point="hr_move_test")

	def test_employment_contract_is_standard_doctype_of_app(self):
		self.assertEqual(
			frappe.db.get_value("DocType", move.DOCTYPE, ["custom", "module"]), (0, move.NEW_MODULE)
		)
		self.assertEqual(
			get_controller(move.DOCTYPE).__module__,
			"miyano_hrm.miyano_hrm.doctype.employment_contract.employment_contract",
		)
		meta = frappe.get_meta(move.DOCTYPE)
		self.assertEqual(meta.autoname, "HDLD-.YYYY.-.###")
		# Phần lương ở mức quyền 1: chỉ vai trò ROLE có dòng quyền mức 1
		luong = {f.fieldname for f in meta.fields if f.permlevel == 1}
		self.assertTrue({"basic_salary", "insurance_salary", "allowance_total", "salary_note"} <= luong)
		self.assertEqual([p.role for p in meta.permissions if p.permlevel == 1], [move.ROLE])

	def test_convert_custom_doctype_like_production(self):
		frappe.db.set_value("DocType", move.DOCTYPE, {"custom": 1, "module": "HR"}, update_modified=False)
		self.assertTrue(move.convert_employment_contract())
		self.assertEqual(
			frappe.db.get_value("DocType", move.DOCTYPE, ["custom", "module"]), (0, move.NEW_MODULE)
		)
		self.assertFalse(move.convert_employment_contract())

	def test_rehome_and_drop_old_module_def(self):
		ensure_old_module_def()
		ps = make_property_setter(move.OLD_MODULE)
		result = move.rehome_module_records()
		self.assertGreaterEqual(result.get("Property Setter", 0), 1)
		self.assertEqual(frappe.db.get_value("Property Setter", ps.name, "module"), move.NEW_MODULE)
		self.assertTrue(move.drop_old_module_def())
		self.assertFalse(frappe.db.exists("Module Def", move.OLD_MODULE))

	def test_drop_keeps_module_def_still_referenced(self):
		ensure_old_module_def()
		make_property_setter(move.OLD_MODULE)
		self.assertFalse(move.drop_old_module_def())
		self.assertTrue(frappe.db.exists("Module Def", move.OLD_MODULE))

	def test_drop_keeps_module_def_of_foreign_app(self):
		ensure_old_module_def()
		frappe.db.set_value("Module Def", move.OLD_MODULE, "app_name", "frappe", update_modified=False)
		self.assertFalse(move.drop_old_module_def())
		self.assertTrue(frappe.db.exists("Module Def", move.OLD_MODULE))

	def test_drop_keeps_module_def_while_app_still_declares_module(self):
		ensure_old_module_def()
		with mock.patch.dict(frappe.local.module_app, {"miyano_hr": "miyano_erp"}):
			self.assertFalse(move.drop_old_module_def())
		self.assertTrue(frappe.db.exists("Module Def", move.OLD_MODULE))

	def test_convert_from_miyano_hr_module_like_miyano2(self):
		"""Đường thật trên miyano2 và production sau giai đoạn 1: chuẩn (custom = 0) nhưng module `Miyano HR`."""
		frappe.db.set_value(
			"DocType", move.DOCTYPE, {"custom": 0, "module": move.OLD_MODULE}, update_modified=False
		)
		modified = frappe.db.get_value("DocType", move.DOCTYPE, "modified")
		self.assertTrue(move.convert_employment_contract())
		self.assertEqual(
			frappe.db.get_value("DocType", move.DOCTYPE, ["custom", "module"]), (0, move.NEW_MODULE)
		)
		self.assertEqual(frappe.db.get_value("DocType", move.DOCTYPE, "modified"), modified)
		self.assertFalse(move.convert_employment_contract())

	def test_role_and_idempotent_before_migrate(self):
		move.before_migrate()
		move.before_migrate()
		self.assertTrue(frappe.db.exists("Role", move.ROLE))

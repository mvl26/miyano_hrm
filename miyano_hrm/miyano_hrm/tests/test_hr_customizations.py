# Copyright (c) 2026, Miyano Việt Nam.

"""Property Setter và List View Settings nhân sự của site chính (bản xuất 04/12/2026): có hiệu lực
sau migrate, chỉ tạo cái còn thiếu, không đè chỉnh sửa của người dùng, không lấn sang phần do RBAC
hay app hrms quản lý. Năm trường tạo tay được `test_cau_truc_nhu_site_chinh` kiểm cùng các trường
khác của module (`test_structure_like_main_site`).

Chuyển từ `miyano_erp/miyano_hr/tests/test_tuy_bien_con_lai.py` và `test_cham_cong_va_noi_day` (spec mục 5.9)."""

import json
import os

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.miyano_hrm import hr_customizations


def _ten(ps):
	return f"{ps['doc_type']}-{ps['field_name'] or 'main'}-{ps['property']}"


class TestHrCustomizations(FrappeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cls.du_lieu = hr_customizations.load_data()

	def _hoan_lai_sau_test(self):
		"""FrappeTestCase chỉ hoàn lại database sau cả lớp: test có xoá / sửa thì tự hoàn lại."""
		frappe.db.savepoint("tuy_bien_hr")
		self.addCleanup(frappe.clear_cache)
		self.addCleanup(frappe.db.rollback, save_point="tuy_bien_hr")

	@staticmethod
	def _co_tren_site(ps) -> bool:
		if not frappe.db.exists("DocType", ps["doc_type"]):
			return False
		return not ps["field_name"] or frappe.get_meta(ps["doc_type"]).has_field(ps["field_name"])

	@staticmethod
	def parse_value(value):
		"""Giá trị Property Setter: JSON (danh sách trường) hoặc chuỗi thường (`autoname`)."""
		try:
			return json.loads(value)
		except (TypeError, ValueError):
			return value

	def test_khong_lan_sang_phan_cua_noi_khac(self):
		khoa = {(ps["doc_type"], ps["field_name"], ps["property"]) for ps in self.du_lieu["property_setters"]}
		# permlevel, reqd / default của người duyệt: ma trận RBAC (access/permissions/schema.py) dựng.
		self.assertFalse([k for k in khoa if k[2] == "permlevel"])
		for k in (
			("Employee", "expense_approver", "reqd"),
			("Employee", "leave_approver", "reqd"),
			("Employee", "create_user_permission", "default"),
		):
			self.assertNotIn(k, khoa)
		# Mẫu in mặc định: `gieo_mau_in` đặt khi gieo mẫu.
		self.assertFalse([k for k in khoa if k[2] == "default_print_format"])
		# Của app hrms (bản đã sửa hoặc gốc): fixture lý do yêu cầu chấm công, Payroll Settings bật tắt
		# làm tròn phiếu lương, DocType Monthly Attendance Sheet.
		self.assertNotIn(("Attendance Request", "reason", "options"), khoa)
		self.assertNotIn(("Salary Slip", "rounded_total", "hidden"), khoa)
		self.assertNotIn("Monthly Attendance Sheet", {k[0] for k in khoa})
		# Hai trường nửa công của Shift Type đã bị bản hrms đã sửa bỏ (thay bằng luật giờ).
		self.assertNotIn("Shift Type", self.du_lieu["custom_fields"])

	def test_property_setter_co_hieu_luc(self):
		da_kiem = 0
		for ps in self.du_lieu["property_setters"]:
			if not self._co_tren_site(ps):
				continue
			if ps["field_name"]:
				df = frappe.get_meta(ps["doc_type"]).get_field(ps["field_name"])
				self.assertEqual(str(df.get(ps["property"]) or 0), str(ps["value"]), _ten(ps))
			else:
				self.assertEqual(
					self.parse_value(frappe.db.get_value("Property Setter", _ten(ps), "value")),
					self.parse_value(ps["value"]),
					_ten(ps),
				)
			da_kiem += 1
		self.assertGreater(da_kiem, 0)

	def test_chi_tao_cai_con_thieu_va_giu_chinh_sua_cua_nguoi_dung(self):
		self._hoan_lai_sau_test()
		cua_employee = [
			ps
			for ps in self.du_lieu["property_setters"]
			if ps["doc_type"] == "Employee" and self._co_tren_site(ps)
		]
		self.assertIn("designation", [ps["field_name"] for ps in cua_employee])
		for ps in cua_employee:
			frappe.db.delete(
				"Property Setter",
				{"doc_type": "Employee", "field_name": ps["field_name"], "property": ps["property"]},
			)
		# Người dùng hiện lại cột Chức danh (site chính ẩn): giữ nguyên lựa chọn đó.
		frappe.make_property_setter(
			{
				"doctype": "Employee",
				"fieldname": "designation",
				"property": "in_list_view",
				"value": "1",
				"property_type": "Check",
			},
			is_system_generated=False,
		)
		frappe.clear_cache(doctype="Employee")

		# Không tạo lại: cột Chức danh (người dùng đã chọn) và Property Setter mà trường đã mang đúng giá trị đó
		# (Lương đóng BHXH: `in_list_view` = 0, trùng mặc định của Custom Field).
		meta = frappe.get_meta("Employee")
		da_dung_gia_tri = [
			ps
			for ps in cua_employee
			if ps["field_name"]
			and str(meta.get_field(ps["field_name"]).get(ps["property"]) or 0) == str(ps["value"])
		]
		self.assertIn("luong_dong_bhxh", [ps["field_name"] for ps in da_dung_gia_tri])

		vua_tao = hr_customizations.ensure_property_setters()

		con_thieu = [
			ps for ps in cua_employee if ps["field_name"] != "designation" and ps not in da_dung_gia_tri
		]
		self.assertEqual(sorted(vua_tao), sorted(_ten(ps) for ps in con_thieu))
		self.assertEqual(
			frappe.db.get_value("Property Setter", "Employee-designation-in_list_view", "value"), "1"
		)
		self.assertEqual(
			{frappe.db.get_value("Property Setter", ten, "module") for ten in vua_tao}, {"Miyano HRM"}
		)
		self.assertEqual(hr_customizations.ensure_property_setters(), [])

	def test_bo_qua_truong_khong_co_tren_site(self):
		thieu = [ps for ps in self.du_lieu["property_setters"] if not self._co_tren_site(ps)]
		for ps in thieu:
			self.assertFalse(frappe.db.exists("Property Setter", _ten(ps)), _ten(ps))

	def test_list_view_settings(self):
		self._hoan_lai_sau_test()
		ds = {row["name"]: row for row in self.du_lieu["list_view_settings"]}
		self.assertEqual(
			sorted(ds),
			[
				"Attendance",
				"Department",
				"Employee",
				"Employee Checkin",
				"Expense Claim",
				"Leave Allocation",
				"Salary Slip",
			],
		)
		for ten, row in ds.items():
			if not frappe.db.exists("DocType", ten):
				self.assertFalse(frappe.db.exists("List View Settings", ten), ten)
				continue
			self.assertEqual(frappe.db.get_value("List View Settings", ten, "fields"), row["fields"], ten)
			self.assertIsInstance(json.loads(row["fields"]), list)

		frappe.delete_doc("List View Settings", "Employee", ignore_permissions=True)
		frappe.db.set_value("List View Settings", "Department", "disable_count", 1)

		self.assertEqual(hr_customizations.seed_list_view_settings(), ["Employee"])
		self.assertEqual(
			frappe.db.get_value("List View Settings", "Employee", "fields"), ds["Employee"]["fields"]
		)
		self.assertEqual(frappe.db.get_value("List View Settings", "Department", "disable_count"), 1)
		self.assertEqual(hr_customizations.seed_list_view_settings(), [])

	def test_structure_like_main_site(self):
		data = self.du_lieu
		for doctype, fields in data["custom_fields"].items():
			if not frappe.db.exists("DocType", doctype):
				continue
			for f in fields:
				df = frappe.get_meta(doctype).get_field(f["fieldname"])
				self.assertTrue(df, f"{doctype}.{f['fieldname']}")
				for prop, value in f.items():
					if prop not in ("insert_after", "is_system_generated"):
						self.assertEqual(str(df.get(prop)), str(value), f"{doctype}.{f['fieldname']}.{prop}")
		self.assertTrue(frappe.db.exists("Role", "HĐLĐ - Xem lương"))
		block = data["custom_html_block"]
		self.assertEqual(frappe.db.get_value("Custom HTML Block", block["name"], "script"), block["script"])
		self.assertIn("mg_lich_thang", block["script"])
		fmt = data["print_format"]
		self.assertEqual(
			frappe.db.get_value("Print Format", fmt["name"], ["doc_type", "html"]),
			("Employment Contract", fmt["html"]),
		)
		before = (
			frappe.db.count("Custom Field"),
			frappe.db.count("Custom HTML Block"),
			frappe.db.count("Print Format"),
		)
		hr_customizations.ensure_structure()
		hr_customizations.seed_initial_data()
		after = (
			frappe.db.count("Custom Field"),
			frappe.db.count("Custom HTML Block"),
			frappe.db.count("Print Format"),
		)
		self.assertEqual(before, after)

	def test_employee_fields_for_payroll(self):
		"""Site chỉ cài `miyano_hrm` (CI) cũng có hai trường Employee mà Salary Slip `fetch_from`.

		Không gọi `ensure_structure()`: đọc đúng trạng thái do install / migrate để lại, và hai hook phải được khai."""
		self.assertIn(
			"miyano_hrm.miyano_hrm.hr_customizations.after_install", frappe.get_hooks("after_install")
		)
		self.assertIn(
			"miyano_hrm.miyano_hrm.hr_customizations.after_migrate", frappe.get_hooks("after_migrate")
		)
		meta = frappe.get_meta("Employee")
		self.assertEqual(meta.get_field("so_nguoi_phu_thuoc").fieldtype, "Int")
		bhxh = meta.get_field("ma_chinh_sach_bhxh")
		self.assertEqual(bhxh.fieldtype, "Select")
		self.assertEqual(bhxh.options, "vn-standard-gross\nvn-net-to-gross")
		fixtures = os.path.join(frappe.get_app_path("miyano_hrm"), "fixtures", "custom_field.json")
		with open(fixtures, encoding="utf-8") as f:
			rows = {row["name"]: row for row in json.load(f)}
		for field in ("so_nguoi_phu_thuoc", "ma_chinh_sach_bhxh"):
			self.assertEqual(rows[f"Salary Slip-{field}"]["fetch_from"], f"employee.{field}")

	def test_rehome_core_records(self):
		self._hoan_lai_sau_test()
		frappe.db.set_value("Custom Field", "Employee-tax_id", "module", "Miyano Core")
		other = frappe.db.get_value(
			"Property Setter", {"doc_type": "Employee", "field_name": "marital_status", "property": "options"}
		)
		self.assertTrue(other)
		frappe.db.set_value("Property Setter", other, "module", None)
		changed = hr_customizations.rehome_core_records()
		self.assertGreaterEqual(changed, 1)
		self.assertEqual(frappe.db.get_value("Custom Field", "Employee-tax_id", "module"), "Miyano HRM")
		self.assertIsNone(frappe.db.get_value("Property Setter", other, "module"))
		self.assertEqual(hr_customizations.rehome_core_records(), 0)

	def test_approver_field_owned_by_fixtures_only(self):
		self.assertNotIn("Attendance Request", self.du_lieu["custom_fields"])
		names = {f["fieldname"] for fields in self.du_lieu["custom_fields"].values() for f in fields}
		self.assertNotIn("custom_approver", names)

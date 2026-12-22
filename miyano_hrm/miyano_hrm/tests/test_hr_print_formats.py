# Copyright (c) 2026, Miyano Việt Nam.

"""Bảy mẫu in trên chứng từ của hrms (tạm ứng, thanh toán tạm ứng, phiếu lương, công tác): nội
dung như bản xuất site chính, gieo cái còn thiếu, không ghi đè, và in được trên hrms gốc.

Chuyển từ `miyano_erp/miyano_hr/tests/test_mau_in.py` (spec mục 5.9)."""

import json
import re

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.miyano_hrm import hr_customizations
from miyano_hrm.miyano_hrm.tests.people import make_person
from miyano_hrm.tests.vn_test_utils import default_company

# "Mẫu in lương" in phiếu lương: chứng từ in thử cần tên kỳ lương, không có tên nhân viên trên mẫu
MAU_IN_TEN_CHUNG_TU = {"Mẫu in lương"}


class TestMauInNhanSu(FrappeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		if not frappe.db.exists("DocType", "Travel Request"):
			raise cls.skipTest(cls, "Các mẫu in này nằm trên DocType của app hrms.")
		cls.du_lieu = hr_customizations.load_data()

	def _hoan_lai_sau_test(self):
		"""FrappeTestCase chỉ hoàn lại database sau cả lớp: test có xoá / sửa thì tự hoàn lại."""
		frappe.db.savepoint("mau_in_hr")
		self.addCleanup(frappe.clear_cache)
		self.addCleanup(frappe.db.rollback, save_point="mau_in_hr")

	def test_du_7_mau_in_noi_dung_nhu_site_chinh(self):
		mau = self.du_lieu["print_formats"]
		self.assertEqual(len(mau), 7)
		for m in mau:
			db = frappe.db.get_value(
				"Print Format",
				m["name"],
				["doc_type", "html", "format_data", "css", "disabled"],
				as_dict=True,
			)
			self.assertTrue(db, m["name"])
			for k in ("doc_type", "html", "format_data", "css"):
				self.assertEqual(m.get(k) or None, db.get(k) or None, f"{m['name']}.{k}")
			self.assertEqual(m.get("disabled") or 0, db.disabled, m["name"])

	def test_mau_in_mac_dinh_nhu_site_chinh(self):
		mac_dinh = self.du_lieu["default_print_formats"]
		self.assertEqual(sorted(mac_dinh), ["Employee Advance", "Expense Claim", "Travel Request"])
		for doctype, ten in mac_dinh.items():
			self.assertEqual(frappe.get_meta(doctype).default_print_format, ten, doctype)

	def test_truong_cong_tac_nhu_site_chinh(self):
		meta = frappe.get_meta("Travel Request")
		for f in self.du_lieu["custom_fields"]["Travel Request"]:
			df = meta.get_field(f["fieldname"])
			self.assertTrue(df, f["fieldname"])
			self.assertEqual(
				(df.fieldtype, df.options, df.fetch_from),
				(f["fieldtype"], f.get("options"), f.get("fetch_from")),
			)

	def test_gieo_cai_con_thieu_khong_ghi_de(self):
		self._hoan_lai_sau_test()
		thieu, da_sua = "Giấy đề nghị tạm ứng", "Quyết định của ban giám đốc"
		frappe.delete_doc("Print Format", thieu, force=True)
		frappe.db.set_value("Print Format", da_sua, "css", "/* đã sửa */")
		# Người dùng đã chọn mẫu in mặc định khác: mẫu gieo lại không được giành lại chỗ đó.
		ps = frappe.db.get_value(
			"Property Setter", {"doc_type": "Employee Advance", "property": "default_print_format"}, "name"
		)
		frappe.db.set_value("Property Setter", ps, "value", "Standard")
		frappe.clear_cache(doctype="Employee Advance")
		self.assertEqual(hr_customizations.seed_print_formats(), [thieu])
		self.assertEqual(frappe.db.get_value("Print Format", da_sua, "css"), "/* đã sửa */")
		self.assertEqual(frappe.get_meta("Employee Advance").default_print_format, "Standard")
		self.assertEqual(hr_customizations.seed_print_formats(), [])

	def test_mau_vua_gieo_thanh_mac_dinh_khi_chua_co_mac_dinh(self):
		self._hoan_lai_sau_test()
		ten = "Giấy đề nghị tạm ứng"
		frappe.delete_doc("Print Format", ten, force=True)
		frappe.db.delete(
			"Property Setter", {"doc_type": "Employee Advance", "property": "default_print_format"}
		)
		frappe.clear_cache(doctype="Employee Advance")
		hr_customizations.seed_print_formats()
		self.assertEqual(frappe.get_meta("Employee Advance").default_print_format, ten)

	def test_mau_in_dang_bat_in_duoc_tren_hrms_goc(self):
		nv = make_person("MI Nhân viên in thử")
		cong_ty = default_company()
		chung_tu = {
			"Salary Slip": {"posting_date": frappe.utils.today()},
			"Travel Request": {"travel_type": "Domestic", "purpose_of_travel": None},
			"Employee Advance": {
				"advance_amount": 1500000,
				"purpose": "Tạm ứng in thử",
				"posting_date": frappe.utils.today(),
			},
			"Expense Claim": {"posting_date": frappe.utils.today()},
		}
		da_in = 0
		for m in self.du_lieu["print_formats"]:
			if m.get("disabled"):
				continue
			doc = frappe.get_doc(
				dict(
					chung_tu[m["doc_type"]],
					doctype=m["doc_type"],
					employee=nv,
					company=cong_ty,
					name="MI-IN-THU",
				)
			)
			doc.employee_name = "MI Nhân viên in thử"
			html = frappe.get_print(m["doc_type"], doc.name, print_format=m["name"], doc=doc)
			self.assertIn(
				"MI-IN-THU" if m["name"] in MAU_IN_TEN_CHUNG_TU else "MI Nhân viên in thử", html, m["name"]
			)
			da_in += 1
		self.assertEqual(da_in, 6)

	def test_mau_in_luong_lay_so_theo_thanh_phan_luong_mvl(self):
		"""Bản chép từ site chính gọi `doc.get_component_totals()` không tham số rồi `.get("BASE")`: hàm của hrms (fork,
		v15, v16) đòi `component_type` và trả về một số, nên mẫu lỗi khi in ở mọi bản; các mã BASE, THUONG, TNCT, PIT,
		GTGC cũng không có trên site. Mẫu nay lấy số theo tên thành phần lương MVL như "Phiếu lương MVL"."""
		mau = next(m for m in self.du_lieu["print_formats"] if m["name"] == "Mẫu in lương")
		khoi = [i["options"] for i in json.loads(mau["format_data"]) if i.get("fieldtype") == "HTML"]
		phieu = frappe.get_doc(
			{
				"doctype": "Salary Slip",
				"net_pay": 9200000,
				"earnings": [
					{"salary_component": "Lương ngày công", "amount": 10000000},
					{"salary_component": "Tiền thưởng", "amount": 500000},
					{"salary_component": "Thu nhập chịu thuế kê khai", "amount": 9800000},
				],
				"deductions": [
					{"salary_component": "Thuế TNCN (nộp thay)", "amount": 300000},
					{"salary_component": "Giảm trừ bản thân", "amount": 15500000},
					{"salary_component": "Tổng giảm trừ gia cảnh", "amount": 21700000},
				],
			}
		)
		self.addCleanup(setattr, frappe.local, "lang", frappe.local.lang)
		frappe.local.lang = "vi"
		html = "".join(frappe.render_template(k, {"doc": phieu}) for k in khoi)
		dong = dict(re.findall(r"<t[dh]>([^<]+)</t[dh]><t[dh][^>]*>([^<]*)</t[dh]>", html))
		self.assertEqual(
			dong,
			{
				"Lương cơ bản": "10000000",
				"Thưởng": "500000",
				"Thực lĩnh (Net Pay)": "9200000",
				"Tổng thu nhập chịu thuế (TNCT)": "9800000",
				"Thuế TNCN (Công ty đóng)": "300000",
				"Giảm trừ bản thân": "15500000",
				"Tổng giảm trừ gia cảnh": "21700000",
			},
		)

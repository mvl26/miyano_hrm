# Copyright (c) 2026, Miyano Việt Nam.
"""Mẫu in "Giấy đề nghị thanh toán" của Expense Claim: hai trường mới của dòng chi, số tiền bằng chữ, mã QR, ô ký trống.

Spec `docs/superpowers/specs/2026-12-30-de-nghi-thanh-toan-design.md` mục 4."""

import base64
import re
import unittest

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.translate import print_language
from frappe.utils.pdf import read_options_from_html

from miyano_hrm.miyano_hrm import hr_customizations
from miyano_hrm.miyano_hrm.payment_request_print import payment_request_qr, vnd_in_words
from miyano_hrm.miyano_hrm.vnd_words import read_vnd

PRINT_FORMAT = "Giấy đề nghị thanh toán"
NOT_APPROVED = "CHƯA ĐƯỢC DUYỆT"
REJECTED = "CHỨNG TỪ BỊ TỪ CHỐI"
CANCELLED = "CHỨNG TỪ ĐÃ HỦY"


class TestVndWords(unittest.TestCase):
	def test_amounts(self):
		for amount, words in {
			0: "Không đồng.",
			5: "Năm đồng.",
			10: "Mười đồng.",
			15: "Mười lăm đồng.",
			21: "Hai mươi mốt đồng.",
			105: "Một trăm linh năm đồng.",
			1000: "Một nghìn đồng.",
			1000005: "Một triệu không trăm linh năm đồng.",
			12067000: "Mười hai triệu không trăm sáu mươi bảy nghìn đồng.",
			1005000021: "Một tỷ không trăm linh năm triệu không trăm hai mươi mốt đồng.",
			2000000000000: "Hai nghìn tỷ đồng.",
			-5000: "Âm năm nghìn đồng.",
			None: "Không đồng.",
		}.items():
			with self.subTest(amount=amount):
				self.assertEqual(read_vnd(amount), words)


class TestPaymentRequestPrint(FrappeTestCase):
	def claim(self, rows=None, **values):
		"""Expense Claim chưa lưu, số tổng như `hrms` tính. Mẫu chỉ đọc chứng từ nên không cần nhân viên thật."""
		rows = rows or [{"description": "<p>Máy in thử</p>", "sanctioned_amount": 12067000}]
		taxes, advance = values.pop("taxes_total", 0), values.pop("advance", 0)
		total = sum(row["sanctioned_amount"] for row in rows)
		doc = frappe.get_doc(
			{
				"doctype": "Expense Claim",
				"name": "MI-DNTT-THU",
				"employee_name": "MI Người đề nghị",
				"posting_date": "2026-12-28",
				"currency": "VND",
				"remark": "Mua máy in",
				"docstatus": 1,
				"approval_status": "Approved",
				"total_sanctioned_amount": total,
				"total_taxes_and_charges": taxes,
				"total_advance_amount": advance,
				"grand_total": total + taxes - advance,
				"expenses": [{"expense_type": "Travel", "expense_date": "2026-12-21", **row} for row in rows],
				**values,
			}
		)
		return doc

	def printed(self, doc, lang="vi") -> str:
		with print_language(lang):
			return frappe.get_print(doc.doctype, doc.name, print_format=PRINT_FORMAT, doc=doc)

	def text(self, doc, lang="vi") -> str:
		html = re.sub(r"<style.*?</style>", " ", self.printed(doc, lang), flags=re.S)
		return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html).replace("&nbsp;", " "))

	def test_new_fields_on_the_expense_row(self):
		meta = frappe.get_meta("Expense Claim Detail")
		for fieldname, label in (("custom_invoice_number", "Invoice Number"), ("custom_note", "Note")):
			field = meta.get_field(fieldname)
			self.assertTrue(field, fieldname)
			self.assertEqual((field.fieldtype, field.label, field.reqd), ("Data", label, 0))

	def test_print_format_is_the_default(self):
		row = frappe.db.get_value(
			"Print Format", PRINT_FORMAT, ["doc_type", "module", "standard", "disabled"], as_dict=True
		)
		self.assertEqual(
			row, {"doc_type": "Expense Claim", "module": "Miyano HRM", "standard": "Yes", "disabled": 0}
		)
		self.assertEqual(frappe.get_meta("Expense Claim").default_print_format, PRINT_FORMAT)

	def test_default_replaces_only_the_one_this_app_seeded(self):
		filters = {"doc_type": "Expense Claim", "property": "default_print_format"}
		frappe.db.savepoint("mau_mac_dinh")
		self.addCleanup(frappe.clear_cache, doctype="Expense Claim")
		self.addCleanup(frappe.db.rollback, save_point="mau_mac_dinh")
		for current, expected in (
			(hr_customizations.OLD_EXPENSE_CLAIM_PRINT_FORMAT, PRINT_FORMAT),
			("Standard", "Standard"),
		):
			with self.subTest(current=current):
				frappe.db.set_value("Property Setter", filters, "value", current)
				hr_customizations.use_payment_request_print_format()
				self.assertEqual(frappe.db.get_value("Property Setter", filters, "value"), expected)
		frappe.db.delete("Property Setter", filters)
		self.assertTrue(hr_customizations.use_payment_request_print_format())
		self.assertEqual(frappe.db.get_value("Property Setter", filters, "value"), PRINT_FORMAT)

	def test_approved_claim(self):
		text = self.text(
			self.claim(
				[
					{
						"description": "<p>Máy in thử</p>",
						"sanctioned_amount": 5165000,
						"custom_invoice_number": "0000123",
						"custom_note": "Có danh sách",
					}
				],
				taxes_total=413200,
				advance=3000000,
			)
		)
		for expected in (
			"Hà Nội, ngày 28 tháng 12 năm 2026",
			"MI Người đề nghị",
			"Mua máy in",
			"1 Máy in thử 5.165.000 21/12/2026 0000123 Có danh sách",
			"Thuế GTGT (nhập riêng) 413.200",
			"Tổng số tiền (VND) 5.578.200",
			"Số tiền đã tạm ứng (nếu có) 3.000.000",
			"Số cần thanh toán (VND) 2.578.200",
			"Hai triệu năm trăm bảy mươi tám nghìn hai trăm đồng.",
			"Số chứng từ ERP: MI-DNTT-THU",
		):
			self.assertIn(expected, text)
		for banner in (NOT_APPROVED, REJECTED, CANCELLED):
			self.assertNotIn(banner, text)

	def test_page_margins_reach_the_pdf(self):
		"""Frappe lấy lề giấy từ CSS `.print-format`, bỏ qua ô lề của Print Format khi mẫu là HTML tự viết."""
		html, options = read_options_from_html(self.printed(self.claim()))
		self.assertEqual(
			[options.get(f"margin-{side}") for side in ("top", "right", "bottom", "left")],
			["15mm", "20mm", "15mm", "25mm"],
		)
		# lề đã đặt cho tờ giấy: khối nội dung không được cộng thêm lần nữa
		self.assertIn("@media print { .print-format { margin: 0; } }", html)

	def test_signature_boxes_are_empty(self):
		"""Chưa có kho chữ ký: ảnh duy nhất trên giấy là mã QR; tên Giám đốc để trống."""
		html = self.printed(self.claim())
		boxes = re.findall(r'<div class="box">(.*?)</div>\s*<b>(.*?)</b>', html, flags=re.S)
		self.assertEqual(
			[(box.strip(), name.strip()) for box, name in boxes],
			[("", "MI Người đề nghị"), ("", ""), ("", "")],
		)
		self.assertEqual(html.count("data:image"), 1)
		self.assertRegex(self.text(self.claim()), "NGƯỜI ĐỀ NGHỊ.*KẾ TOÁN.*GIÁM ĐỐC")

	def test_banner_follows_the_approval(self):
		for values, banner in (
			({"docstatus": 0, "approval_status": "Draft"}, NOT_APPROVED),
			({"docstatus": 0, "approval_status": "Approved"}, NOT_APPROVED),
			({"docstatus": 1, "approval_status": "Rejected"}, REJECTED),
			({"docstatus": 2, "approval_status": "Approved"}, CANCELLED),
		):
			with self.subTest(**values):
				template = frappe.db.get_value("Print Format", PRINT_FORMAT, "html")
				# Print Settings có thể chặn in phiếu nháp hoặc hủy: kết xuất thẳng mẫu
				with print_language("vi"):
					html = frappe.render_template(template, {"doc": self.claim(**values)})
				self.assertEqual([b for b in (NOT_APPROVED, REJECTED, CANCELLED) if b in html], [banner])

	def test_only_real_rows_are_printed(self):
		"""TCKT chốt: không thêm dòng trống, và nhiều hơn 6 dòng thì in hết."""
		self.assertIn("1 Máy in thử 12.067.000 21/12/2026 Tổng số tiền (VND)", self.text(self.claim()))
		rows = [{"description": f"Dòng {i}", "sanctioned_amount": 1000} for i in range(1, 9)]
		text = self.text(self.claim(rows))
		self.assertIn("8 Dòng 8 1.000 21/12/2026 Tổng số tiền (VND) 8.000", text)
		self.assertNotIn("Thuế GTGT (nhập riêng)", text)

	def test_typed_text_is_escaped(self):
		html = self.printed(
			self.claim(
				[{"description": "x", "sanctioned_amount": 1, "custom_note": "<b>đậm</b>"}],
				remark="<script>alert(1)</script>",
			)
		)
		self.assertNotIn("<script>alert(1)", html)
		self.assertIn("&lt;b&gt;đậm&lt;/b&gt;", html)

	def test_foreign_currency_is_refused(self):
		with self.assertRaisesRegex(frappe.ValidationError, "VND"):
			frappe.render_template(
				frappe.db.get_value("Print Format", PRINT_FORMAT, "html"), {"doc": self.claim(currency="USD")}
			)

	def test_other_print_languages(self):
		doc = self.claim()
		self.assertIn("PAYMENT REQUEST", self.text(doc, "en"))
		with print_language("en"):
			self.assertNotIn("đồng", vnd_in_words(12067000))
		with print_language("vi"):
			self.assertEqual(vnd_in_words(12067000), read_vnd(12067000))

	def test_qr_is_an_inline_picture(self):
		uri = payment_request_qr(self.claim())
		prefix = "data:image/svg+xml;base64,"
		self.assertTrue(uri.startswith(prefix))
		self.assertIn(b"<svg", base64.b64decode(uri[len(prefix) :]))

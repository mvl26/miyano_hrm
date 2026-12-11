# Copyright (c) 2026, Miyano Việt Nam.

"""Sửa dữ liệu gieo cho v16 và ba patch `miyano_hrm/patches/v16/` áp lên site có sẵn.

Mã lỗi theo `docs/loi-v16-miyano-hrm.md`:
- HRM-01: Property Setter `in_list_view` trên trường ảnh `Attach Image` của Employee Checkin;
- HRM-08: report "khoản tạm ứng" (Custom Report) thiếu `reference_report`;
- HRM-09: khối HTML tìm Employee theo `{ user: user }`, v16 chặn ("Field not permitted in query: user");
- HRM-10: workspace còn link tới DocType / Report / Page v16 đã bỏ."""

import copy
import json

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.miyano_hrm import hr_customizations, hr_reports, hr_workspaces
from miyano_hrm.patches.v16 import (
	clean_hr_workspaces,
	remove_checkin_image_in_list_view,
	set_advance_report_reference,
)

REPORT = "khoản tạm ứng"
CHECKIN_IMAGE_PS = remove_checkin_image_in_list_view.FILTERS
DEAD_DOCTYPE = "Daily Work Summary Group"  # hrms v16 đã bỏ


def card(label, count):
	return {"type": "Card Break", "label": label, "link_count": count}


def link(link_type, link_to):
	return {"type": "Link", "label": link_to, "link_type": link_type, "link_to": link_to}


def card_block(name):
	return {"id": name, "type": "card", "data": {"card_name": name, "col": 4}}


class TestV16SeedFixes(FrappeTestCase):
	def setUp(self):
		# FrappeTestCase chỉ hoàn lại database sau cả lớp: mỗi test tự hoàn lại phần mình sửa.
		frappe.db.savepoint("v16_seed_test")
		self.addCleanup(frappe.clear_cache)
		self.addCleanup(frappe.db.rollback, save_point="v16_seed_test")

	# --- HRM-01 -------------------------------------------------------------------------------------

	def test_seed_does_not_carry_the_checkin_image_property_setter(self):
		for ps in hr_customizations.load_data()["property_setters"]:
			self.assertNotEqual(
				(ps["doc_type"], ps["field_name"], ps["property"]),
				("Employee Checkin", "verification_image", "in_list_view"),
			)

	def test_the_image_column_stays_in_the_checkin_list_view_settings(self):
		settings = next(
			s for s in hr_customizations.load_data()["list_view_settings"] if s["name"] == "Employee Checkin"
		)
		self.assertIn("verification_image", [f["fieldname"] for f in json.loads(settings["fields"])])

	def test_patch_removes_the_checkin_image_property_setter(self):
		frappe.get_doc(
			{
				# db_insert, không insert: lưu bình thường thì frappe chặn đúng cờ này (HRM-01)
				"doctype": "Property Setter",
				"name": "Employee Checkin-verification_image-in_list_view",
				"doctype_or_field": "DocField",
				**CHECKIN_IMAGE_PS,
				"property_type": "Check",
				"value": "1",
			}
		).db_insert()
		remove_checkin_image_in_list_view.execute()
		self.assertFalse(frappe.db.exists("Property Setter", CHECKIN_IMAGE_PS))
		remove_checkin_image_in_list_view.execute()  # chạy lại không lỗi
		# Lưu Customize Form của Employee Checkin không còn bị chặn vì cờ này.
		frappe.get_meta("Employee Checkin", cached=False)
		self.assertFalse(frappe.get_meta("Employee Checkin").get_field("verification_image").in_list_view)

	# --- HRM-08 -------------------------------------------------------------------------------------

	def test_seed_gives_the_custom_report_its_reference_report(self):
		row = next(r for r in hr_reports.load_data() if r["name"] == REPORT)
		self.assertEqual(row["report_type"], "Custom Report")
		self.assertEqual(row["reference_report"], "Employee Advance Summary")

	def test_patch_fills_an_empty_reference_report_only(self):
		frappe.db.set_value("Report", REPORT, "reference_report", None)
		set_advance_report_reference.execute()
		self.assertEqual(frappe.db.get_value("Report", REPORT, "reference_report"), "Employee Advance Summary")
		self.assertEqual(hr_reports.fill_reference_report(), [])
		# Giá trị đã có (kể cả do người dùng đặt) thì giữ nguyên.
		frappe.db.set_value("Report", REPORT, "reference_report", "Employee Advance Summary")
		self.assertEqual(hr_reports.fill_reference_report(), [])

	def test_the_custom_report_runs(self):
		from frappe.desk.query_report import run

		result = run(REPORT, filters={"company": frappe.defaults.get_user_default("Company")})
		self.assertIn("columns", result)

	# --- HRM-09 -------------------------------------------------------------------------------------

	def test_seed_blocks_do_not_query_employee_by_user(self):
		for block in hr_workspaces.load_data()["custom_html_blocks"]:
			self.assertNotIn("{ user: user }", block.get("script") or "", block["name"])

	def test_strip_user_fallback_removes_both_branches_and_nothing_else(self):
		lf, crlf = hr_workspaces.USER_FIELD_FALLBACKS[0], hr_workspaces.USER_FIELD_FALLBACKS[1]
		script = "a();\n" + lf + "b();\r\n" + crlf + "c();\n"
		self.assertEqual(hr_workspaces.strip_user_fallback(script), "a();\nb();\r\nc();\n")
		self.assertEqual(hr_workspaces.strip_user_fallback("a();\n"), "a();\n")

	# --- HRM-10 -------------------------------------------------------------------------------------

	def test_drop_dead_links_keeps_live_links_and_fixes_the_cards(self):
		ws = {
			"links": [
				card("Mixed", 2),
				link("DocType", "Employee"),
				link("DocType", DEAD_DOCTYPE),
				card("Dead", 1),
				link("Page", "team-updates"),
				card("Empty", 0),
			],
			"content": json.dumps([card_block("Mixed"), card_block("Dead"), card_block("Empty")]),
		}
		removed = hr_workspaces.drop_dead_links(ws)
		self.assertEqual(removed, [f"DocType {DEAD_DOCTYPE}", "Page team-updates"])
		self.assertEqual(
			[(r["type"], r.get("label"), r.get("link_count")) for r in ws["links"]],
			[("Card Break", "Mixed", 1), ("Link", "Employee", None), ("Card Break", "Empty", 0)],
		)
		self.assertEqual([b["data"]["card_name"] for b in json.loads(ws["content"])], ["Mixed", "Empty"])
		before = copy.deepcopy(ws)
		self.assertEqual(hr_workspaces.drop_dead_links(ws), [])
		self.assertEqual(ws, before)

	def test_seed_workspaces_have_no_dead_link(self):
		for w in hr_workspaces.load_data()["workspaces"]:
			self.assertEqual(hr_workspaces.drop_dead_links(copy.deepcopy(w)), [], w["name"])

	def test_patch_cleans_workspaces_and_blocks_already_on_the_site(self):
		doc = frappe.get_doc("Workspace", "HR")
		# `idx` của dòng gieo không liền nhau: đặt rõ để thẻ mới đứng cuối khi đọc lại theo `idx`
		last = max(r.idx for r in doc.links)
		doc.append("links", {**card("Thẻ v15", 1), "idx": last + 1})
		doc.append("links", {**link("DocType", DEAD_DOCTYPE), "idx": last + 2})
		content = json.loads(doc.content or "[]")
		doc.content = json.dumps([*content, card_block("Thẻ v15")])
		doc.flags.ignore_links = doc.flags.ignore_validate = True
		doc.save(ignore_permissions=True)
		block = hr_workspaces.load_data()["custom_html_blocks"][0]["name"]
		script = frappe.db.get_value("Custom HTML Block", block, "script")
		frappe.db.set_value(
			"Custom HTML Block", block, "script", script + hr_workspaces.USER_FIELD_FALLBACKS[0]
		)

		result = hr_workspaces.clean_site()
		self.assertEqual(result["workspaces"], {"HR": [f"DocType {DEAD_DOCTYPE}"]})
		self.assertEqual(result["custom_html_blocks"], [block])
		doc = frappe.get_doc("Workspace", "HR")
		self.assertNotIn("Thẻ v15", [r.label for r in doc.links])
		self.assertNotIn("Thẻ v15", doc.content)
		self.assertEqual(frappe.db.get_value("Custom HTML Block", block, "script"), script)

		clean_hr_workspaces.execute()  # chạy lại không đổi gì
		self.assertEqual(hr_workspaces.clean_site(), {"workspaces": {}, "custom_html_blocks": []})

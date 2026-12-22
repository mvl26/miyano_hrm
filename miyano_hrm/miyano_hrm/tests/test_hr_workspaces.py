# Copyright (c) 2026, Miyano Việt Nam.

"""Workspace HR, khối HTML và report "khoản tạm ứng" chuyển từ `miyano_erp` (spec mục 5.9).

Chuyển từ `miyano_erp/miyano_workspace/tests/test_workspace.py` và `miyano_reports/tests/test_bao_cao.py`, chỉ
phần workspace, khối HTML, report của nhân sự: tạo cái thiếu, thay bản còn nguyên gốc, không đụng bản sửa."""

import json
import re

import frappe
from frappe.desk.desktop import get_desktop_page
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.miyano_hrm import hr_customizations, hr_reports, hr_workspaces
from miyano_hrm.patches.v16 import training_card_label

WORKSPACES = {
	"HR",
	"Employee Lifecycle",
	"Expense Claims",
	"Leaves",
	"Performance",
	"Recruitment",
	"Shift & Attendance",
	"Payroll",
	"Salary Payout",
	"Tax & Benefits",
	"Tổng quan",
}
BLOCKS = {
	"Attendance",
	"Biểu đồ chấm công của tôi",
	"Chi phí (Tạm ứng + hoàn ứng)",
	"Chưa chấm công hôm nay + nghỉ hôm nay + công tác tuần + sinh nhật tháng",
	"Phần dưới module nhân sự",
	"Phần dưới module chi phí",
}
REPORT = "khoản tạm ứng"
# Năm khối mà "Home" và "Calendar" của `miyano_erp` dùng (bốn khối ở đây, "Lịch tháng dạng lưới" ở
# `hr_customizations.json`).
BLOCKS_OF_ERP_WORKSPACES = {
	"Home": [
		"Biểu đồ chấm công của tôi",
		"Attendance",
		"Chưa chấm công hôm nay + nghỉ hôm nay + công tác tuần + sinh nhật tháng",
		"Phần dưới module nhân sự",
	],
	"Calendar": ["Lịch tháng dạng lưới"],
}
# Link của workspace trỏ tới bản ghi không có trên site, đã biết và không do việc chuyển gây ra (R3). Mỗi dòng
# kèm lý do; dữ liệu gieo giữ nguyên bản xuất 04/12/2026.
KNOWN_MISSING_LINKS: dict[str, str] = {}


def exists_by_type(link_type, name) -> bool:
	if link_type == "DocType":
		return bool(frappe.db.exists("DocType", name))
	if link_type == "Report":
		return bool(frappe.db.exists("Report", name))
	if link_type == "Page":
		return bool(frappe.db.exists("Page", name))
	return True


class TestHrWorkspaces(FrappeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cls.data = hr_workspaces.load_data()
		cls.workspaces = cls.data["workspaces"]

	def setUp(self):
		# FrappeTestCase chỉ hoàn lại database sau cả lớp: mỗi test tự hoàn lại phần mình sửa.
		frappe.db.savepoint("hr_ws_test")
		self.addCleanup(frappe.clear_cache)
		self.addCleanup(frappe.db.rollback, save_point="hr_ws_test")

	def test_data_is_the_hr_set(self):
		self.assertEqual({w["name"] for w in self.workspaces}, WORKSPACES)
		self.assertEqual(len(self.workspaces), 11)
		self.assertEqual({b["name"] for b in self.data["custom_html_blocks"]}, BLOCKS)
		self.assertEqual(len(self.data["custom_html_blocks"]), 6)
		self.assertEqual([r["name"] for r in hr_reports.load_data()], [REPORT])
		self.assertLessEqual({w["module"] for w in self.workspaces}, {"HR", "Payroll"})
		for w in self.workspaces:
			self.assertEqual((w["public"], w.get("for_user")), (1, None), w["name"])
		# Không chép thông tin cá nhân (email) vào app.
		text = json.dumps([self.data, hr_reports.load_data()], ensure_ascii=False)
		self.assertFalse(re.findall(r"[\w.+-]+@[\w-]+\.(?:com|vn|net|org)\b", text))

	def test_workspaces_on_site_like_main_site(self):
		for w in self.workspaces:
			doc = frappe.get_doc("Workspace", w["name"])
			self.assertEqual(
				hr_workspaces.fingerprint(doc.as_dict()), hr_workspaces.fingerprint(w), w["name"]
			)
			for k in ("title", "label", "icon", "parent_page", "is_hidden", "public", "sequence_id"):
				self.assertEqual(doc.get(k) or None, w.get(k) or None, f"{w['name']}.{k}")
			for table in hr_workspaces.CHILD_TABLES:
				original = w.get(table) or []
				self.assertEqual(len(doc.get(table)), len(original), f"{w['name']}.{table}")
				for row, original_row in zip(doc.get(table), original, strict=True):
					for k, v in original_row.items():
						if k != "report_ref_doctype":
							self.assertEqual(row.get(k) or None, v or None, f"{w['name']}.{table}.{k}")
			roles = {r["role"] for r in w.get("roles") or [] if frappe.db.exists("Role", r["role"])}
			self.assertEqual({r.role for r in doc.roles}, roles, w["name"])

	def test_blocks_on_site_like_main_site(self):
		for row in self.data["custom_html_blocks"]:
			doc = frappe.get_doc("Custom HTML Block", row["name"])
			for k, v in row.items():
				if k not in ("name", "roles"):
					self.assertEqual(doc.get(k) or None, v or None, f"{row['name']}.{k}")

	def test_seed_again_changes_nothing(self):
		count = lambda: [  # noqa: E731
			frappe.db.count(d) for d in ("Workspace", "Custom HTML Block", "Workspace Link", "Report")
		]
		before = count()
		result = hr_workspaces.seed()
		self.assertEqual(
			result, {"custom_html_blocks": [], "workspaces_created": [], "workspaces_replaced": []}
		)
		self.assertEqual(hr_reports.seed_reports(), [])
		self.assertEqual(count(), before)

	def test_seed_restores_flag_in_migrate(self):
		before = frappe.flags.in_migrate
		frappe.flags.in_migrate = False
		try:
			hr_workspaces.seed()
			self.assertFalse(frappe.flags.in_migrate)
		finally:
			frappe.flags.in_migrate = before

	def test_workspace_edited_by_user_is_not_replaced(self):
		name = "Leaves"
		doc = frappe.get_doc("Workspace", name)
		doc.content = json.dumps([{"id": "x", "type": "header", "data": {"text": "Đã chỉnh", "col": 12}}])
		doc.flags.ignore_validate = True
		doc.save(ignore_permissions=True)
		self.assertFalse(hr_workspaces.is_pristine(name))
		self.assertEqual(
			hr_workspaces.seed(),
			{"custom_html_blocks": [], "workspaces_created": [], "workspaces_replaced": []},
		)
		content = json.loads(frappe.db.get_value("Workspace", name, "content"))
		self.assertEqual(content[0]["data"]["text"], "Đã chỉnh")

	def test_workspace_still_the_app_original_is_replaced(self):
		"""Như site vừa cài hrms: database mang đúng nội dung file JSON của hrms.

		hrms v16 chuyển workspace Leaves từ module HR sang module Leaves (`hrms/leaves/workspace/`)."""
		name = "Leaves"
		original = hr_workspaces.app_original(name, "Leaves")
		self.assertTrue(original)
		self.assertEqual(original["module"], "Leaves")
		mine = next(w for w in self.workspaces if w["name"] == name)
		self.assertNotEqual(hr_workspaces.fingerprint(original), hr_workspaces.fingerprint(mine))
		doc = frappe.get_doc("Workspace", name)
		doc.module = original["module"]
		doc.content = original["content"]
		for table in hr_workspaces.CHILD_TABLES:
			doc.set(table, [{k: v for k, v in r.items() if k != "name"} for r in original.get(table) or []])
		doc.flags.ignore_validate = doc.flags.ignore_links = True
		doc.save(ignore_permissions=True)
		self.assertTrue(hr_workspaces.is_pristine(name))
		result = hr_workspaces.seed()
		self.assertEqual(result["workspaces_replaced"], [name])
		self.assertEqual(result["workspaces_created"], [])
		after = frappe.get_doc("Workspace", name).as_dict()
		self.assertEqual(hr_workspaces.fingerprint(after), hr_workspaces.fingerprint(mine))
		self.assertFalse(hr_workspaces.is_pristine(name))

	def test_missing_workspace_and_block_are_created(self):
		frappe.delete_doc("Workspace", "Tổng quan", force=True)
		frappe.delete_doc("Custom HTML Block", "Phần dưới module chi phí", force=True)
		result = hr_workspaces.seed()
		self.assertEqual(result["workspaces_created"], ["Tổng quan"])
		self.assertEqual(result["custom_html_blocks"], ["Phần dưới module chi phí"])
		self.assertEqual(result["workspaces_replaced"], [])
		self.assertTrue(frappe.db.exists("Workspace", "Tổng quan"))

	def test_hand_made_workspace_is_not_overwritten(self):
		"""Workspace không thuộc app nào (không có bản gốc để so) thì chỉ tạo khi thiếu."""
		frappe.db.set_value("Workspace", "Tổng quan", "content", "[]")
		self.assertFalse(hr_workspaces.is_pristine("Tổng quan"))
		hr_workspaces.seed()
		self.assertEqual(frappe.db.get_value("Workspace", "Tổng quan", "content"), "[]")

	def test_skips_when_module_missing(self):
		self.assertIsNone(hr_workspaces.app_original("Leaves", "Module Không Có"))
		self.assertIsNone(hr_workspaces.app_original("Tổng quan", "HR"))

	def test_cards_in_content_have_their_card_break(self):
		"""Khối thẻ trong `content` tìm dòng "Card Break" cùng nhãn; đổi nhãn một bên thì thẻ biến mất."""
		for w in self.workspaces:
			cards = {b["data"]["card_name"] for b in json.loads(w["content"]) if b["type"] == "card"}
			breaks = {r["label"] for r in w.get("links") or [] if r["type"] == "Card Break"}
			self.assertLessEqual(cards, breaks, w["name"])

	def test_training_card_is_not_a_train(self):
		"""Frappe dịch không theo ngữ cảnh: "Train" là phương tiện đi lại của Travel Itinerary (vi Tàu, ja 列車), nên
		thẻ đào tạo dùng nhãn "Training" như `hrms` gốc."""
		cards = [
			(w["name"], r["label"])
			for w in self.workspaces
			for r in w.get("links") or []
			if r["type"] == "Card Break" and r["label"] in ("Train", "Training")
		]
		self.assertEqual(cards, [("Employee Lifecycle", "Training"), ("Performance", "Training")])

	def test_every_seeded_workspace_opens(self):
		for w in self.workspaces:
			page = get_desktop_page(json.dumps({"name": w["name"], "title": w["title"], "public": 1}))
			self.assertIn("cards", page, w["name"])

	def test_workspace_links(self):
		"""Link, shortcut, khối HTML, biểu đồ của 11 workspace trỏ tới bản ghi có thật (Task 17)."""
		missing = []
		for w in self.workspaces:
			for row in w.get("links") or []:
				if row.get("type") == "Link" and not exists_by_type(row.get("link_type"), row.get("link_to")):
					missing.append(f"{w['name']}: link {row.get('link_type')} {row.get('link_to')}")
			for row in w.get("shortcuts") or []:
				if not exists_by_type(row.get("type"), row.get("link_to")):
					missing.append(f"{w['name']}: shortcut {row.get('type')} {row.get('link_to')}")
			for row in w.get("custom_blocks") or []:
				if not frappe.db.exists("Custom HTML Block", row["custom_block_name"]):
					missing.append(f"{w['name']}: khối {row['custom_block_name']}")
			for row in w.get("charts") or []:
				if not frappe.db.exists("Dashboard Chart", row["chart_name"]):
					missing.append(f"{w['name']}: biểu đồ {row['chart_name']}")
		unexpected = [m for m in missing if m not in KNOWN_MISSING_LINKS]
		self.assertEqual([], unexpected)

	def test_blocks_used_by_erp_workspaces_are_seeded(self):
		"""Năm khối của "Home", "Calendar" (`miyano_erp`): bốn ở đây, một ở `hr_customizations`."""
		seeded = {b["name"] for b in self.data["custom_html_blocks"]}
		seeded.add(hr_customizations.load_data()["custom_html_block"]["name"])
		for workspace, blocks in BLOCKS_OF_ERP_WORKSPACES.items():
			for block in blocks:
				self.assertIn(block, seeded, f"{workspace} cần khối {block}")
				self.assertTrue(frappe.db.exists("Custom HTML Block", block), block)
			if frappe.db.exists("Workspace", workspace):
				used = {r.custom_block_name for r in frappe.get_doc("Workspace", workspace).custom_blocks}
				self.assertLessEqual(set(blocks), used, workspace)

	def test_report_seeded_when_missing(self):
		frappe.db.delete("Report", {"name": REPORT})
		# Xoá cả dòng vai trò con, để kiểm được seed_reports ghi vai trò (không DDL, rollback được)
		frappe.db.delete("Has Role", {"parenttype": "Report", "parent": REPORT})
		created = hr_reports.seed_reports()
		self.assertIn(REPORT, created)
		doc = frappe.get_doc("Report", REPORT)
		self.assertEqual(doc.ref_doctype, "Employee Advance")
		self.assertEqual(doc.is_standard, "No")
		wanted = {
			r
			for r in next(x for x in hr_reports.load_data() if x["name"] == REPORT)["roles"]
			if frappe.db.exists("Role", r)
		}
		self.assertEqual({r.role for r in doc.roles}, wanted)
		self.assertEqual(hr_reports.seed_reports(), [])


class TestTrainingCardLabel(FrappeTestCase):
	"""Patch đổi nhãn thẻ "Train" thành "Training" ở workspace site đã gieo trước đó."""

	WORKSPACES = ("Employee Lifecycle", "Performance")

	def setUp(self):
		frappe.db.savepoint("training_card_test")
		self.addCleanup(frappe.clear_cache)
		self.addCleanup(frappe.db.rollback, save_point="training_card_test")

	def label_card(self, name: str, old: str, new: str) -> None:
		for row in frappe.get_all(
			"Workspace Link", filters={"parent": name, "type": "Card Break"}, fields=["name", "label"]
		):
			if row.label == old:
				frappe.db.set_value("Workspace Link", row.name, "label", new, update_modified=False)
		blocks = json.loads(frappe.db.get_value("Workspace", name, "content"))
		for block in blocks:
			if block["type"] == "card" and block["data"]["card_name"] == old:
				block["data"]["card_name"] = new
		frappe.db.set_value("Workspace", name, "content", json.dumps(blocks), update_modified=False)

	def cards(self, name: str) -> tuple[list[str], list[str]]:
		breaks = frappe.get_all(
			"Workspace Link", filters={"parent": name, "type": "Card Break"}, pluck="label", order_by="idx"
		)
		blocks = json.loads(frappe.db.get_value("Workspace", name, "content"))
		cards = [b["data"]["card_name"] for b in blocks if b["type"] == "card"]
		pick = lambda labels: [label for label in labels if label in ("Train", "Training")]  # noqa: E731
		return pick(breaks), pick(cards)

	def test_renames_the_card_and_its_block(self):
		for name in self.WORKSPACES:
			self.label_card(name, "Training", "Train")
		training_card_label.execute()
		for name in self.WORKSPACES:
			self.assertEqual(self.cards(name), (["Training"], ["Training"]), name)

	def test_other_workspaces_are_left_alone(self):
		"""Chỉ đổi ở workspace mà dữ liệu gieo có thẻ "Training"; thẻ "Train" ở chỗ khác là của người khác."""
		self.label_card("Leaves", "Setup", "Train")
		training_card_label.execute()
		self.assertEqual(self.cards("Leaves"), (["Train"], ["Train"]))

	def test_second_run_changes_nothing(self):
		training_card_label.execute()
		before = [self.cards(name) for name in self.WORKSPACES]
		training_card_label.execute()
		self.assertEqual([self.cards(name) for name in self.WORKSPACES], before)

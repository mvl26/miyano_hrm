"""Thẻ đào tạo của workspace "Employee Lifecycle", "Performance" đổi nhãn "Train" thành "Training".

Frappe dịch không theo ngữ cảnh: "Train" còn là phương tiện đi lại của Travel Itinerary (`mode_of_travel`). Bản dịch
"Train" → 研修 / Đào tạo cho nhãn thẻ làm ô đó trên Travel Request hiện "đào tạo". "Training" là nhãn của `hrms`
gốc, đã có bản dịch (vi Đào tạo, ja 研修), còn "Train" trở về Tàu / 列車.

Gieo workspace không thay bản đã khác bản gốc của app, nên site đã gieo cần patch này. Patch chỉ đổi ở workspace mà
dữ liệu gieo có thẻ "Training", cả dòng "Card Break" lẫn khối thẻ trong `content` (hai bên phải cùng nhãn). Sau đó
chạy lại `own_hr_translations` để thay bản ghi ja "Train" → 研修 đã gieo mà chưa ai sửa (spec
`docs/superpowers/specs/2026-12-21-ba-ngon-ngu-miyano-hrm-design.md` mục D10).
"""

import json

import frappe

from miyano_hrm.miyano_hrm import hr_workspaces
from miyano_hrm.miyano_hrm.hr_translations import own_hr_translations

OLD = "Train"
NEW = "Training"


def execute():
	if rename_card():
		frappe.clear_cache()
	own_hr_translations()


def rename_card() -> list[str]:
	"""Trả về tên workspace đã đổi."""
	renamed = []
	for name in workspaces_with_training_card():
		# So nhãn bằng Python: collation của MariaDB không phân biệt hoa thường.
		rows = [
			row.name
			for row in frappe.get_all(
				"Workspace Link",
				filters={"parenttype": "Workspace", "parent": name, "type": "Card Break"},
				fields=["name", "label"],
			)
			if row.label == OLD
		]
		if not rows:
			continue
		for row in rows:
			frappe.db.set_value("Workspace Link", row, "label", NEW, update_modified=False)
		blocks = json.loads(frappe.db.get_value("Workspace", name, "content") or "[]")
		for block in blocks:
			data = block.get("data") or {}
			if block.get("type") == "card" and data.get("card_name") == OLD:
				data["card_name"] = NEW
		frappe.db.set_value(
			"Workspace",
			name,
			"content",
			json.dumps(blocks, ensure_ascii=False, separators=(",", ":")),
			update_modified=False,
		)
		renamed.append(name)
	return renamed


def workspaces_with_training_card() -> list[str]:
	return [
		workspace["name"]
		for workspace in hr_workspaces.load_data()["workspaces"]
		if any(row["type"] == "Card Break" and row["label"] == NEW for row in workspace.get("links") or [])
		and frappe.db.exists("Workspace", workspace["name"])
	]

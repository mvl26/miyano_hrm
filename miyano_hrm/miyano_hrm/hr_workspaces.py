# Copyright (c) 2026, Miyano Việt Nam.

"""Workspace nhân sự và khối HTML của chúng, chuyển từ `miyano_erp` (spec mục 5.9).

Nguồn: phần workspace và khối HTML của `miyano_erp/miyano_workspace/setup.py` (bản chép, đổi tên hàm; không
import `miyano_erp`). Dữ liệu ở `seed_data/hr_workspaces.json`, chép nguyên từ bản xuất site chính ngày
04/12/2026: 11 workspace (workspace chuẩn của hrms đã được chỉnh trên site chính, và "Tổng quan" tạo tay) cùng
6 khối HTML của chúng. Các khối "Home" và "Calendar" của `miyano_erp` dùng cũng nằm ở đây (hoặc ở
`hr_customizations.json` với "Lịch tháng dạng lưới").

Quy tắc gieo, chạy ở lúc cài và mọi lần migrate:

- workspace chưa có trên site → tạo;
- workspace đang ĐÚNG là bản gốc của app (nội dung trong database trùng file JSON của app đó, tức chưa ai
  chỉnh) → thay bằng bản site chính;
- workspace đã khác bản gốc (site chính, hoặc người dùng đã chỉnh) → KHÔNG đụng tới;
- workspace thuộc module của app chưa cài (hrms) → bỏ qua, lần migrate sau khi cài app đó sẽ gieo;
- khối HTML chỉ tạo cái còn thiếu.

Vai trò trên workspace chép theo site chính (bỏ vai trò chưa có trên site). Khi bật RBAC, module Access của
`miyano_erp` đặt lại vai trò workspace theo ma trận phân quyền. Thẻ số, biểu đồ, bảng điều khiển các workspace
này không dùng nên không chép.
"""

import json
import os

import frappe

DATA_FILE = os.path.join(os.path.dirname(__file__), "seed_data", "hr_workspaces.json")
CHILD_TABLES = ("links", "shortcuts", "charts", "number_cards", "custom_blocks", "quick_lists")
# Các cột xác định một dòng của từng bảng con khi so workspace với bản gốc của app.
COT_SO_SANH = {
	# Không tính `link_type`: dòng "Card Break" để trống trong file JSON nhưng database điền mặc định.
	"links": ("type", "label", "link_to"),
	"shortcuts": ("label", "type", "link_to", "url"),
	"charts": ("chart_name",),
	"number_cards": ("number_card_name",),
	"custom_blocks": ("custom_block_name",),
	"quick_lists": ("document_type", "label"),
}
TRUONG_CO_THE_TRONG = ("parent_page", "icon", "indicator_color", "restrict_to_domain")


def load_data() -> dict:
	with open(DATA_FILE, encoding="utf-8") as f:
		return json.load(f)


def after_install():
	seed()


def after_migrate():
	seed()


def seed() -> dict:
	"""Trả về tên những gì vừa tạo / thay, theo loại."""
	# Ở chế độ developer, lưu workspace công khai ngoài lúc cài / migrate sẽ ghi file JSON vào thư mục
	# app (kể cả app hrms). Cờ này chặn việc đó, như chính Frappe làm lúc migrate.
	previous = frappe.flags.in_migrate
	frappe.flags.in_migrate = True
	try:
		result = {"custom_html_blocks": seed_blocks()}
		result.update(seed_workspaces())
	finally:
		frappe.flags.in_migrate = previous
	if any(result.values()):
		frappe.clear_cache()
	return result


def roles_of(rows) -> list[dict]:
	return [{"role": r["role"]} for r in rows or [] if frappe.db.exists("Role", r["role"])]


def seed_blocks() -> list[str]:
	created = []
	for row in load_data()["custom_html_blocks"]:
		if frappe.db.exists("Custom HTML Block", row["name"]):
			continue
		doc = frappe.get_doc(
			{
				"doctype": "Custom HTML Block",
				**{k: v for k, v in row.items() if k != "name"},
				"roles": roles_of(row.get("roles")),
			}
		)
		doc.flags.ignore_validate = True
		doc.flags.ignore_links = True
		doc.flags.ignore_mandatory = True
		doc.insert(ignore_permissions=True, set_name=row["name"])
		created.append(row["name"])
	return created


def fingerprint(ws: dict) -> dict:
	"""Phần nội dung của workspace dùng để so với bản gốc của app (không tính vai trò)."""
	result = {"content": json.loads(ws.get("content") or "[]")}
	for table, columns in COT_SO_SANH.items():
		result[table] = sorted(tuple(str(r.get(c) or "") for c in columns) for r in ws.get(table) or [])
	return result


def app_original(name: str, module: str) -> dict | None:
	"""File JSON workspace của app sở hữu module đó; None nếu app không mang workspace này."""
	if not module or not frappe.db.exists("Module Def", module):
		return None
	try:
		folder = frappe.get_module_path(module, "workspace", frappe.scrub(name))
	except Exception:
		return None
	path = os.path.join(folder, frappe.scrub(name) + ".json")
	if not os.path.exists(path):
		return None
	with open(path, encoding="utf-8") as f:
		return json.load(f)


def is_pristine(name: str) -> bool:
	"""Workspace trên site còn đúng là bản app cài ra, chưa ai chỉnh.

	Vân tay không xét `roles`, `is_hidden`, `icon`, `title`, `sequence_id`; luật này thừa kế từ `miyano_erp`.
	"""
	doc = frappe.get_doc("Workspace", name)
	original = app_original(name, doc.module)
	return bool(original) and fingerprint(doc.as_dict()) == fingerprint(original)


def write(row: dict, doc=None) -> None:
	# Dữ liệu không ghi giá trị trống: khi thay bản gốc phải xoá cả những gì bản gốc có mà site chính không có
	# (ví dụ `parent_page` của các workspace hrms).
	values = dict.fromkeys(TRUONG_CO_THE_TRONG)
	values.update({k: v for k, v in row.items() if k not in ("name", "roles", "module", *CHILD_TABLES)})
	values["module"] = row.get("module") if frappe.db.exists("Module Def", row.get("module")) else None
	values["for_user"] = ""
	if doc is None:
		doc = frappe.new_doc("Workspace")
	doc.update(values)
	for table in CHILD_TABLES:
		doc.set(table, row.get(table) or [])
	doc.set("roles", roles_of(row.get("roles")))
	doc.flags.ignore_validate = True
	doc.flags.ignore_links = True
	doc.flags.ignore_mandatory = True
	if doc.is_new():
		doc.insert(ignore_permissions=True, set_name=row["name"])
	else:
		doc.save(ignore_permissions=True)


def seed_workspaces() -> dict:
	created, replaced = [], []
	for row in load_data()["workspaces"]:
		name = row["name"]
		if row.get("module") and not frappe.db.exists("Module Def", row["module"]):
			continue  # app của workspace này chưa cài
		if not frappe.db.exists("Workspace", name):
			write(row)
			created.append(name)
		elif is_pristine(name):
			write(row, frappe.get_doc("Workspace", name))
			replaced.append(name)
	return {"workspaces_created": created, "workspaces_replaced": replaced}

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


# --- Sửa cho v16 (nhánh fix/loi-v16, `docs/loi-v16-miyano-hrm.md` HRM-09, HRM-10) ---

# Khối HTML tìm Employee theo `user_id`, không thấy thì thử `{ user: user }`. Employee không có trường `user`: v15 trả
# rỗng, v16 báo "Field not permitted in query: user" (gặp với tài khoản không gắn hồ sơ nhân viên). Bỏ nhánh thử đó.
USER_FIELD_FALLBACKS = (
	# "Biểu đồ chấm công của tôi", `getEmployeeFromUser`
	'    emp = await frappe.db.get_value("Employee", { user: user }, ["name", "employee_name"]);\n'
	"    if (emp && emp.message && emp.message.name) return emp.message;\n",
	# "Phần dưới module nhân sự", `handleCheckAfterPhoto` (khối này xuống dòng kiểu CRLF)
	"    if (!emp.message?.name) {\r\n"
	'      emp = await frappe.db.get_value("Employee", { user: user }, ["name", "employee_name"]);\r\n'
	"    }\r\n",
)
LINK_TARGETS = ("DocType", "Report", "Page")


def strip_user_fallback(script: str) -> str:
	"""Mã khối HTML đã bỏ nhánh tìm Employee theo `{ user: user }`; không có nhánh đó thì trả nguyên."""
	for snippet in USER_FIELD_FALLBACKS:
		script = script.replace(snippet, "")
	return script


def target_exists(link_type, name) -> bool:
	if link_type in LINK_TARGETS:
		return bool(frappe.db.exists(link_type, name))
	return True


def drop_dead_links(ws) -> list[str]:
	"""Bỏ dòng link trỏ tới DocType / Report / Page không có trên site (v16 đã bỏ). Trả về các link đã bỏ.

	`ws` là dict của file gieo hoặc Document Workspace. Thẻ (Card Break) chứa link bị bỏ giảm `link_count` đúng số
	dòng bỏ; thẻ không còn link nào thì bỏ cả thẻ lẫn khối `card` cùng tên trong `content`. Thẻ vốn rỗng giữ nguyên.
	"""
	removed, kept, cards = [], [], []
	card = None
	for row in ws.get("links") or []:
		if row.get("type") == "Card Break":
			card = {"row": row, "kept": 0, "removed": 0}
			cards.append(card)
			kept.append(row)
		elif row.get("link_to") and not target_exists(row.get("link_type"), row.get("link_to")):
			removed.append(f"{row.get('link_type')} {row.get('link_to')}")
			if card:
				card["removed"] += 1
		else:
			kept.append(row)
			if card:
				card["kept"] += 1
	if not removed:
		return removed

	emptied = set()
	for c in cards:
		if not c["removed"]:
			continue
		if c["kept"]:
			c["row"].update({"link_count": max(int(c["row"].get("link_count") or 0) - c["removed"], 0)})
		else:
			emptied.add(c["row"].get("label"))
			kept = [r for r in kept if r is not c["row"]]

	content = json.loads(ws.get("content") or "[]")
	content = [b for b in content if not (b.get("type") == "card" and b["data"].get("card_name") in emptied)]
	content = json.dumps(content, separators=(",", ":"), ensure_ascii=False)
	if isinstance(ws, dict):
		ws["links"], ws["content"] = kept, content
	else:
		ws.set("links", kept)
		ws.content = content
	return removed


def clean_site() -> dict:
	"""Áp hai sửa trên lên workspace và khối HTML của file gieo đang có trên site. Chạy lại không đổi gì thêm.

	Bước gieo chỉ tạo cái còn thiếu, nên sửa file gieo không tới được bản ghi đã có (patch
	`patches/v16/clean_hr_workspaces`). Workspace người dùng đã chỉnh cũng chỉ mất link chết."""
	data = load_data()
	result = {"workspaces": {}, "custom_html_blocks": []}
	previous = frappe.flags.in_migrate
	frappe.flags.in_migrate = True  # như `seed`: không ghi file JSON vào thư mục app ở chế độ developer
	try:
		for row in data["workspaces"]:
			if not frappe.db.exists("Workspace", row["name"]):
				continue
			doc = frappe.get_doc("Workspace", row["name"])
			removed = drop_dead_links(doc)
			if removed:
				doc.flags.ignore_validate = True
				doc.flags.ignore_links = True
				doc.flags.ignore_mandatory = True
				doc.save(ignore_permissions=True)
				result["workspaces"][row["name"]] = removed
		for row in data["custom_html_blocks"]:
			script = frappe.db.get_value("Custom HTML Block", row["name"], "script")
			if script and strip_user_fallback(script) != script:
				frappe.db.set_value("Custom HTML Block", row["name"], "script", strip_user_fallback(script))
				result["custom_html_blocks"].append(row["name"])
	finally:
		frappe.flags.in_migrate = previous
	if result["workspaces"] or result["custom_html_blocks"]:
		frappe.clear_cache()
	return result

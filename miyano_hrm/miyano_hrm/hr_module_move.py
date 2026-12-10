# Copyright (c) 2026, Miyano Việt Nam.

"""Chuyển Employment Contract và module `Miyano HR` của `miyano_erp` sang `Miyano HRM` (spec mục 5.9).

Làm ở `before_install` và `before_migrate`, không dùng patch: `install-app` đánh dấu mọi patch có sẵn là đã
chạy (N15), và bước đổi module phải xong TRƯỚC khi `migrate` đồng bộ JSON, để `remove_orphan_doctypes` tìm được
controller ở `miyano_hrm`. Mọi hàm chạy lại an toàn.
"""

import frappe

ROLE = "HĐLĐ - Xem lương"
OLD_MODULE = "Miyano HR"
NEW_MODULE = "Miyano HRM"
DOCTYPE = "Employment Contract"


def ensure_role() -> None:
	"""Role phải có trước khi đồng bộ DocType (dòng quyền mức 1 trỏ tới nó)."""
	if not frappe.db.exists("Role", ROLE):
		frappe.get_doc({"doctype": "Role", "role_name": ROLE, "desk_access": 1}).insert(
			ignore_permissions=True
		)


def convert_employment_contract() -> bool:
	"""DocType còn là bản tạo tay (production: `custom = 1`, module `HR`) hoặc mang module khác thì thành DocType
	chuẩn của `miyano_hrm`. Bảng dữ liệu không bị đụng tới. Trả `True` khi có đổi."""
	row = frappe.db.get_value("DocType", DOCTYPE, ["custom", "module"], as_dict=True)
	if not row or (not row.custom and row.module == NEW_MODULE):
		return False
	frappe.db.set_value("DocType", DOCTYPE, {"custom": 0, "module": NEW_MODULE}, update_modified=False)
	return True


def module_link_fields():
	"""Mọi cặp (doctype, fieldname) có trường Link tới `Module Def`, gồm DocField và Custom Field, trên DocType
	có bảng và không phải Single."""
	pairs = set()
	for table in ("DocField", "Custom Field"):
		parent_col = "parent" if table == "DocField" else "dt"
		for parent, fieldname in frappe.get_all(
			table,
			filters={"fieldtype": "Link", "options": "Module Def"},
			fields=[parent_col, "fieldname"],
			as_list=True,
		):
			if frappe.db.exists("DocType", {"name": parent, "issingle": 0, "is_virtual": 0}):
				if frappe.db.table_exists(parent):
					pairs.add((parent, fieldname))
	return sorted(pairs)


def rehome_module_records() -> dict[str, int]:
	"""Đổi giá trị `OLD_MODULE` thành `NEW_MODULE` ở mọi trường Link tới Module Def. Trả `{doctype: số bản ghi}`."""
	changed: dict[str, int] = {}
	for doctype, fieldname in module_link_fields():
		if not frappe.db.has_column(doctype, fieldname):
			continue
		count = frappe.db.count(doctype, {fieldname: OLD_MODULE})
		if count:
			frappe.db.sql(
				f"update `tab{doctype}` set `{fieldname}` = %s where `{fieldname}` = %s",
				(NEW_MODULE, OLD_MODULE),
			)
			changed[doctype] = changed.get(doctype, 0) + count
	return changed


def old_module_referenced() -> bool:
	for doctype, fieldname in module_link_fields():
		if frappe.db.has_column(doctype, fieldname) and frappe.db.exists(doctype, {fieldname: OLD_MODULE}):
			return True
	return False


def drop_old_module_def() -> bool:
	"""Xoá Module Def `OLD_MODULE` bằng `frappe.db.delete` (không qua ORM: `on_trash` có thể sửa modules.txt).
	Chỉ xoá khi nó thuộc `miyano_erp` hoặc `miyano_hrm`, không app nào còn khai module `miyano_hr` và không
	còn bản ghi nào trỏ tới nó."""
	app_name = frappe.db.get_value("Module Def", OLD_MODULE, "app_name")
	if app_name not in ("miyano_erp", "miyano_hrm"):
		return False
	if "miyano_hr" in (frappe.local.module_app or {}):
		return False
	if old_module_referenced():
		return False
	frappe.db.delete("Module Def", {"name": OLD_MODULE})
	frappe.clear_cache()
	return True


def before_install() -> None:
	ensure_role()
	convert_employment_contract()
	rehome_module_records()
	drop_old_module_def()


def before_migrate() -> None:
	before_install()

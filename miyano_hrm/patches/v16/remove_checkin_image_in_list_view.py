# Copyright (c) 2026, Miyano Việt Nam.
"""HRM-01 (`docs/loi-v16-miyano-hrm.md`): gỡ Property Setter `in_list_view` trên trường ảnh của Employee Checkin.

Frappe cấm `In List View` với kiểu `Attach Image`. Bản ghi này làm `install-app` lỗi ở bước `sync_fixtures` và làm
lưu Customize Form / Custom Field của Employee Checkin báo lỗi (`docs/cho-nguoi-dung.md` N3). File gieo đã bỏ nó; patch
này gỡ bản đã có trên site. Cột ảnh trong danh sách vẫn hiện nhờ List View Settings của Employee Checkin."""

import frappe

FILTERS = {"doc_type": "Employee Checkin", "field_name": "verification_image", "property": "in_list_view"}


def execute():
	names = frappe.get_all("Property Setter", filters=FILTERS, pluck="name")
	for name in names:
		frappe.delete_doc("Property Setter", name, ignore_permissions=True, force=True)
	if names:
		frappe.clear_cache(doctype="Employee Checkin")

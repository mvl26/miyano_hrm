# Copyright (c) 2026, Miyano Việt Nam.

"""Cấu hình nhân sự và tuỳ biến Employee của Miyano (spec mục 5.9).

Nguồn: `miyano_erp/miyano_hr/setup.py` (bản chép, đổi tên hàm; không import `miyano_erp`) và sáu bản ghi Employee
của `miyano_erp/miyano_core/du_lieu/tuy_bien.json`. Dữ liệu ở `seed_data/hr_customizations.json`:

- vai trò "HĐLĐ - Xem lương" (xem phần lương trên hợp đồng lao động, nhận nhắc hết hạn);
- trường tạo tay trên Employee, Expense Claim, Travel Request, Department; trường "Người duyệt" của Attendance
  Request thuộc fixtures của `miyano_hrm`, không nằm ở đây;
- khối HTML "Lịch tháng dạng lưới" và mẫu in "HĐLĐ Miyano" — chỉ gieo khi site chưa có;
- bảy mẫu in trên chứng từ của hrms — gieo cái còn thiếu ở mọi lần migrate, vì hrms có thể được cài sau. Mẫu vừa
  gieo mà là mẫu in mặc định trên site chính thì đặt luôn làm mặc định; mẫu đã có sẵn thì không đụng tới;
- Property Setter cột danh sách, ẩn hiện, thứ tự trường trên DocType nhân sự, và List View Settings của bảy danh
  sách nhân sự — tạo cái còn thiếu ở mọi lần migrate, cái đã có thì giữ nguyên.

Bốn trường Employee `so_nguoi_phu_thuoc`, `luong_dong_bhxh`, `ma_chinh_sach_bhxh`, `tax_id` và hai Property Setter
Employee (`autoname`, `marital_status.options`) trước nằm ở `miyano_core`; `rehome_core_records` đổi module của
chúng sang `Miyano HRM`. Salary Slip `fetch_from` hai trường `so_nguoi_phu_thuoc` và `ma_chinh_sach_bhxh`
(trường 1 và 3 trong danh sách), nên site chỉ cài `miyano_hrm` cũng có đủ.
"""

import json
import os

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_field

from miyano_hrm.miyano_hrm.hr_module_move import NEW_MODULE, ensure_role

DATA_FILE = os.path.join(os.path.dirname(__file__), "seed_data", "hr_customizations.json")
CORE_MODULE = "Miyano Core"
# Sáu bản ghi Employee mà `miyano_core` từng sở hữu.
CORE_CUSTOM_FIELDS = ("so_nguoi_phu_thuoc", "luong_dong_bhxh", "ma_chinh_sach_bhxh", "tax_id")
CORE_PROPERTY_SETTERS = (("Employee", None, "autoname"), ("Employee", "marital_status", "options"))
PAYMENT_REQUEST_PRINT_FORMAT = "Giấy đề nghị thanh toán"
OLD_EXPENSE_CLAIM_PRINT_FORMAT = "Giấy thanh toán tiền tạm ứng"


def load_data() -> dict:
	with open(DATA_FILE, encoding="utf-8") as f:
		return json.load(f)


def after_install():
	from miyano_hrm.patches.v1_0 import disable_converted_scripts

	ensure_structure()
	seed_initial_data()
	use_payment_request_print_format()
	disable_converted_scripts.execute()


def after_migrate():
	ensure_structure()
	seed_print_formats()
	seed_list_view_settings()
	rehome_core_records()


def ensure_structure() -> None:
	ensure_role()
	for doctype, fields in load_data()["custom_fields"].items():
		if not frappe.db.exists("DocType", doctype):
			continue
		for df in fields:
			if not frappe.get_meta(doctype).has_field(df["fieldname"]):
				create_custom_field(doctype, dict(df, module=NEW_MODULE), ignore_validate=True)
	frappe.clear_cache()
	ensure_property_setters()


def has_property_setter(doctype, field, prop) -> bool:
	return bool(
		frappe.db.exists(
			"Property Setter",
			{"doc_type": doctype, "field_name": field or ["is", "not set"], "property": prop},
		)
	)


def ensure_property_setters() -> list[str]:
	"""Thuộc tính form / danh sách của site chính trên DocType nhân sự. Trả về tên cái vừa tạo.

	Bỏ qua khi:
	- đã có Property Setter cùng DocType, trường, thuộc tính — kể cả khác giá trị: đó là chỉnh sửa
	  của người dùng (Customize Form, List Settings), phải giữ;
	- DocType hoặc trường không có trên site: site không cài hrms, hoặc trường của module / app
	  khác chưa được tạo (lương đóng BHXH, mã chính sách BHXH, ảnh xác thực chấm công);
	- trường đã mang đúng giá trị đó (trong DocType JSON hoặc Custom Field).
	"""
	created = []
	for ps in load_data()["property_setters"]:
		doctype, field, prop = ps["doc_type"], ps["field_name"], ps["property"]
		if not frappe.db.exists("DocType", doctype) or has_property_setter(doctype, field, prop):
			continue
		if field:
			df = frappe.get_meta(doctype).get_field(field)
			if not df or str(df.get(prop) or 0) == str(ps["value"] or 0):
				continue
		doc = frappe.get_doc(
			{
				"doctype": "Property Setter",
				"doctype_or_field": "DocField" if field else "DocType",
				"doc_type": doctype,
				"field_name": field,
				"property": prop,
				"value": ps["value"],
				"property_type": ps["property_type"],
				"module": NEW_MODULE,
			}
		).insert(ignore_permissions=True)
		created.append(doc.name)
	if created:
		frappe.clear_cache()
	return created


def seed_list_view_settings() -> list[str]:
	"""Cột và tuỳ chọn danh sách của site chính (đi cùng các Property Setter `in_list_view`).

	Chỉ tạo khi DocType có trên site mà chưa có bản ghi; bản ghi đã có là cấu hình người dùng chọn,
	giữ nguyên. Chạy ở mọi lần migrate vì hrms có thể được cài sau. Trả về tên cái vừa tạo."""
	created = []
	for row in load_data()["list_view_settings"]:
		name = row["name"]
		if frappe.db.exists("List View Settings", name) or not frappe.db.exists("DocType", name):
			continue
		frappe.get_doc({**row, "doctype": "List View Settings"}).insert(
			ignore_permissions=True, set_name=name
		)
		created.append(name)
	return created


def seed_initial_data() -> None:
	data = load_data()
	block = data["custom_html_block"]
	if not frappe.db.exists("Custom HTML Block", block["name"]):
		doc = frappe.new_doc("Custom HTML Block")
		doc.update({k: block[k] for k in ("private", "html", "script", "style")})
		for role in block.get("roles") or []:
			doc.append("roles", {"role": role["role"] if isinstance(role, dict) else role})
		doc.insert(ignore_permissions=True, set_name=block["name"])
	fmt = data["print_format"]
	if not frappe.db.exists("Print Format", fmt["name"]):
		doc = frappe.get_doc(dict(fmt, doctype="Print Format", module=NEW_MODULE))
		doc.flags.ignore_validate = True
		doc.insert(ignore_permissions=True, set_name=fmt["name"])
	seed_print_formats()
	seed_list_view_settings()


def seed_print_formats() -> list[str]:
	"""Mẫu in trên chứng từ của hrms. Trả về tên các mẫu vừa tạo."""
	data = load_data()
	created = []
	for fmt in data["print_formats"]:
		if frappe.db.exists("Print Format", fmt["name"]) or not frappe.db.exists("DocType", fmt["doc_type"]):
			continue
		doc = frappe.get_doc(dict(fmt, doctype="Print Format"))
		if not frappe.db.exists("Module Def", doc.module):
			doc.module = NEW_MODULE
		doc.flags.ignore_validate = True
		doc.insert(ignore_permissions=True, set_name=fmt["name"])
		created.append(fmt["name"])
	for doctype, name in data["default_print_formats"].items():
		if name not in created or frappe.get_meta(doctype).default_print_format:
			continue
		frappe.make_property_setter(
			{
				"doctype": doctype,
				"doctype_or_field": "DocType",
				"property": "default_print_format",
				"value": name,
				"property_type": "Data",
			},
			is_system_generated=False,
		)
	return created


def use_payment_request_print_format() -> bool:
	"""Mẫu mặc định của Expense Claim là "Giấy đề nghị thanh toán" (TCKT chốt ngày 31/12/2026).

	Chỉ thay khi chưa có mặc định, hoặc mặc định còn là mẫu app từng gieo; người dùng đã chọn mẫu khác thì giữ.
	Chạy lúc cài và một lần bằng patch, không chạy mỗi lần migrate: chọn lại mẫu cũ thì không bị đổi nữa.
	Mẫu cũ vẫn còn, chọn tay ở màn in. Trả về có đổi hay không."""
	if not frappe.db.exists("Print Format", PAYMENT_REQUEST_PRINT_FORMAT):
		return False
	current = frappe.db.get_value(
		"Property Setter",
		{"doc_type": "Expense Claim", "property": "default_print_format"},
		["name", "value"],
		as_dict=True,
	)
	if current and current.value not in (None, "", OLD_EXPENSE_CLAIM_PRINT_FORMAT):
		return False
	if current:
		frappe.db.set_value("Property Setter", current.name, "value", PAYMENT_REQUEST_PRINT_FORMAT)
	else:
		frappe.make_property_setter(
			{
				"doctype": "Expense Claim",
				"doctype_or_field": "DocType",
				"property": "default_print_format",
				"value": PAYMENT_REQUEST_PRINT_FORMAT,
				"property_type": "Data",
			},
			is_system_generated=False,
		)
	frappe.clear_cache(doctype="Expense Claim")
	return True


def rehome_core_records() -> int:
	"""Sáu bản ghi Employee `miyano_core` từng sở hữu: đang mang module `Miyano Core` thì đổi sang `Miyano HRM`.

	Không đổi `modified`. Bản ghi mang module khác (người dùng sửa tay) hoặc chưa có thì giữ nguyên.
	Trả số bản ghi đã đổi."""
	changed = 0
	names = [f"Employee-{field}" for field in CORE_CUSTOM_FIELDS]
	for name in names:
		if frappe.db.get_value("Custom Field", name, "module") == CORE_MODULE:
			frappe.db.set_value("Custom Field", name, "module", NEW_MODULE, update_modified=False)
			changed += 1
	for doctype, field, prop in CORE_PROPERTY_SETTERS:
		name = frappe.db.get_value(
			"Property Setter",
			{"doc_type": doctype, "field_name": field or ["is", "not set"], "property": prop},
			"name",
		)
		if name and frappe.db.get_value("Property Setter", name, "module") == CORE_MODULE:
			frappe.db.set_value("Property Setter", name, "module", NEW_MODULE, update_modified=False)
			changed += 1
	return changed

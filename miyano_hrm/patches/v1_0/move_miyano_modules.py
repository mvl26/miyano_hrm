# Copyright (c) 2026, Miyano Việt Nam.
"""Chuyển bản ghi Miyano từ module `HR` / `Payroll` sang 4 module của `miyano_hrm` (spec mục 5.5).

Chạy ở `pre_model_sync`, chỉ trên DB production đã có sẵn bản ghi của fork. Lý do: `sync_all` chỉ nạp lại JSON khi
mã băm (DocType) hoặc `modified` (loại khác) đổi; JSON chuyển từ fork giữ `modified` cũ nên Report, Print Format,
Dashboard... sẽ KHÔNG tự đổi module. DocType thì `sync_all` nạp lại vì `migration_hash` đổi, nhưng đổi module ngay từ
đây để `remove_orphan_doctypes` và việc nạp file không gặp bản ghi nằm sai module.

`migrate` không tạo Module Def cho module mới trong `modules.txt` (chỉ `install-app` làm); production cài
`miyano_hrm` ở giai đoạn 1 với `modules.txt` cũ, nên patch tự bảo đảm Module Def cho 3 module mới.

Bảng ánh xạ SINH RA bằng cách quét JSON của app, không gõ tay. Bản ghi đã ở đúng module (luồng 04/12 đã đưa vào)
thì bỏ qua; DocType `custom = 1` (tạo trên giao diện, không phải code của fork) không bao giờ đụng tới. Chạy lại
không sao.
"""

import json
import os

import frappe

APP = "miyano_hrm"
# thư mục module -> tên module (đúng `modules.txt`)
MODULE_DIRS = {
	"miyano_hrm": "Miyano HRM",
	"miyano_timekeeping": "Miyano Timekeeping",
	"miyano_business_trip": "Miyano Business Trip",
	"miyano_payroll": "Miyano Payroll",
}
# Module Def cần có thêm; "Miyano HRM" đã có từ giai đoạn 1
NEW_MODULES = ("Miyano Timekeeping", "Miyano Business Trip", "Miyano Payroll")
# thư mục bản ghi JSON; Dashboard nằm ở `<module>_dashboard/` nên xử lý riêng
RECORD_DIRS = (
	"doctype",
	"report",
	"page",
	"print_format",
	"dashboard_chart_source",
	"dashboard_chart",
	"number_card",
)
DASHBOARD_DOCTYPE = "Dashboard"


def app_root():
	return os.path.join(os.path.dirname(__file__), "..", "..")


def scan_json_files():
	"""Mọi JSON bản ghi của app, dạng `(đường dẫn, module theo thư mục)`."""
	root = app_root()
	for scrub, module in MODULE_DIRS.items():
		for sub in (*RECORD_DIRS, f"{scrub}_dashboard"):
			base = os.path.join(root, scrub, sub)
			if not os.path.isdir(base):
				continue
			for folder in sorted(os.listdir(base)):
				path = os.path.join(base, folder, f"{folder}.json")
				if os.path.isfile(path):
					yield path, module


def module_map() -> dict[tuple[str, str], str]:
	"""`{(doctype của bản ghi, tên): module mới}`, sinh bằng cách quét JSON."""
	result = {}
	for path, module in scan_json_files():
		with open(path, encoding="utf-8") as handle:
			doc = json.load(handle)
		result[(doc["doctype"], doc["name"])] = doc.get("module") or module
	return result


def ensure_module_defs():
	for module in NEW_MODULES:
		if frappe.db.exists("Module Def", module):
			continue
		frappe.get_doc({"doctype": "Module Def", "module_name": module, "app_name": APP}).insert(
			ignore_permissions=True
		)


def execute():
	ensure_module_defs()
	for (doctype, name), module in module_map().items():
		fields = ["module", "custom"] if doctype == "DocType" else ["module"]
		row = frappe.db.get_value(doctype, name, fields, as_dict=True)
		if not row:
			continue  # chưa có trên site: `sync_all` sẽ tạo mới đúng module
		if row.get("custom") or row.module == module:
			continue
		frappe.db.set_value(doctype, name, "module", module, update_modified=False)

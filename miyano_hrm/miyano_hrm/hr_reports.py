# Copyright (c) 2026, Miyano Việt Nam.

"""Báo cáo "khoản tạm ứng" của site chính, chuyển từ `miyano_erp` (spec mục 5.9).

Nguồn: `gieo_bao_cao` của `miyano_erp/miyano_reports/setup.py` (bản chép, đổi tên hàm; không import
`miyano_erp`).
`seed_data/hr_reports.json` chép nguyên từ bản xuất site chính ngày 04/12/2026 (Custom Report trên Employee
Advance). Gieo như các báo cáo của `miyano_erp`:

- báo cáo đã có trên site thì KHÔNG đụng tới, kể cả khi người dùng đã sửa;
- DocType tham chiếu chưa có trên site (hrms chưa cài) thì bỏ qua, lần migrate sau gieo;
- vai trò không có trên site thì bỏ dòng vai trò đó; module không có thì dùng module của app.
"""

import json
import os

import frappe

DATA_FILE = os.path.join(os.path.dirname(__file__), "seed_data", "hr_reports.json")
FALLBACK_MODULE = "Miyano HRM"


def load_data() -> list:
	with open(DATA_FILE, encoding="utf-8") as f:
		return json.load(f)


def module_of(name):
	"""Module của báo cáo trên site chính; site không có module đó thì dùng module của app."""
	for m in (name, FALLBACK_MODULE):
		if m and frappe.db.exists("Module Def", m):
			return m
	return "Core"


def after_install():
	seed_reports()


def after_migrate():
	seed_reports()


def seed_reports() -> list[str]:
	"""Trả về tên các báo cáo vừa được tạo."""
	created = []
	for r in load_data():
		if frappe.db.exists("Report", r["name"]) or not frappe.db.exists("DocType", r["ref_doctype"]):
			continue
		doc = frappe.get_doc(
			{
				"doctype": "Report",
				"report_name": r["name"],
				"is_standard": "No",
				"module": module_of(r["module"]),
				**{k: v for k, v in r.items() if k not in ("name", "module", "filters", "columns", "roles")},
				"filters": r.get("filters") or [],
				"columns": r.get("columns") or [],
				"roles": [{"role": x} for x in r.get("roles") or [] if frappe.db.exists("Role", x)],
			}
		)
		doc.flags.ignore_validate = True
		doc.insert(ignore_permissions=True, set_name=r["name"])
		created.append(r["name"])
	return created


def fill_reference_report() -> list[str]:
	"""Điền `reference_report` của file gieo cho report đã có trên site mà còn trống (HRM-08). Trả về tên report vừa
	sửa. Report đã có giá trị (kể cả do người dùng đặt) thì giữ nguyên."""
	fixed = []
	for r in load_data():
		ref = r.get("reference_report")
		if not ref or not frappe.db.exists("Report", r["name"]) or not frappe.db.exists("Report", ref):
			continue
		if not frappe.db.get_value("Report", r["name"], "reference_report"):
			frappe.db.set_value("Report", r["name"], "reference_report", ref)
			fixed.append(r["name"])
	return fixed

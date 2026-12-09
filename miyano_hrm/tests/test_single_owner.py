# Copyright (c) 2026, Miyano Việt Nam.
"""Mỗi bản ghi cấu hình, mỗi việc chỉ có một chủ (spec mục 5.1, Review Focus 3; Task 16).

Đọc file của `miyano_hrm` và của `miyano_erp` (tìm theo thư mục `apps/` của bench, `bench_apps`). Bench không có
`miyano_erp` (CI) thì phần kiểm hai app bỏ qua, có ghi lý do; phần kiểm riêng `miyano_hrm` vẫn chạy.

Đã kiểm ở đây (10/12/2026):

- Custom Field, Property Setter của `miyano_hrm` có đúng một chủ trong app: fixtures, `custom/*.json` hoặc code tạo
  trường (`setup_mvl`);
- `miyano_hrm` không ghi quyền, Workflow, Custom Role; workspace chỉ được khai qua fixtures;
- không DocType nào có JSON ở `miyano_hrm` và một app khác;
- 7 script đã viết lại thành code không nằm trong fixtures của app nào;
- không hook nào của hai app cùng làm một việc trên cùng DocType / endpoint / job.

Chờ bản xuất cấu hình 04/12 (ghi ở plan Task 16, không viết test bỏ qua): `miyano_erp` không còn Custom Field, Property
Setter nào trên DocType nhân sự (`miyano_hr/du_lieu/tuy_bien.json` còn, có cả `Attendance Request-custom_approver`);
Employment Contract chỉ có JSON ở `miyano_hrm`; `miyano_workspace` không còn workspace HR (Task 17).
"""

import glob
import json
import os
import re
from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm import hooks
from miyano_hrm.patches.v1_0.disable_converted_scripts import CONVERTED_SCRIPTS
from miyano_hrm.tests.bench_apps import (
	OTHER_APP,
	app_package_dir,
	doctype_json_names,
	is_on_bench,
	load_hooks,
	skip_unless_on_bench,
)
from miyano_hrm.tests.isolation import PerTestRollback

APP_DIR = frappe.get_app_path("miyano_hrm")
PERMISSION_DOCTYPES = ("Custom DocPerm", "DocPerm", "Workflow", "Custom Role")
# Tạo bản ghi của một DocType trong code: `{"doctype": "X", ...}` hoặc `frappe.new_doc("X")`.
CREATES = r"""(?:["']doctype["']\s*:\s*|new_doc\(\s*)["']({names})["']"""


def own_source_files() -> list[str]:
	"""File Python của app, trừ test (test được dựng bản ghi gì cũng được, rồi rollback)."""
	files = []
	for path in glob.glob(os.path.join(APP_DIR, "**", "*.py"), recursive=True):
		parts = path.split(os.sep)
		if "tests" in parts or os.path.basename(path).startswith("test_"):
			continue
		files.append(path)
	return files


def files_creating(doctypes) -> dict[str, list[str]]:
	pattern = re.compile(CREATES.format(names="|".join(re.escape(d) for d in doctypes)))
	found = {}
	for path in own_source_files():
		with open(path, encoding="utf-8") as f:
			hits = pattern.findall(f.read())
		if hits:
			found[os.path.relpath(path, APP_DIR)] = sorted(set(hits))
	return found


def fixture_records(package_dir: str) -> list[dict]:
	"""Mọi bản ghi trong `fixtures/*.json` của một app."""
	records = []
	for path in sorted(glob.glob(os.path.join(package_dir, "fixtures", "*.json"))):
		with open(path, encoding="utf-8") as f:
			data = json.load(f)
		records.extend(row for row in data if isinstance(row, dict))
	return records


def custom_json_files() -> list[str]:
	"""`<module>/custom/*.json` của app: Frappe đồng bộ chúng ở mỗi lần migrate (`sync_customizations`)."""
	files = []
	for module in frappe.local.app_modules.get("miyano_hrm") or []:
		files.extend(sorted(glob.glob(os.path.join(APP_DIR, module, "custom", "*.json"))))
	return files


def custom_json_names() -> tuple[set[str], set[str]]:
	fields, setters = set(), set()
	for path in custom_json_files():
		with open(path, encoding="utf-8") as f:
			data = json.load(f)
		fields |= {
			row.get("name") or f"{row['dt']}-{row['fieldname']}" for row in data.get("custom_fields") or []
		}
		setters |= {row["name"] for row in data.get("property_setters") or []}
	return fields, setters


def code_created_custom_fields() -> set[str]:
	"""Custom Field mà `setup_mvl.ensure_custom_fields` tạo, đọc bằng cách chạy hàm với `create_custom_fields` giả.

	Hàm có chốt "site đã đủ trường thì thôi": giả như site chưa có Custom Field nào để nó dựng đủ danh sách. Không
	ghi gì vào DB (hàm tạo và hàm xoá đều bị thay)."""
	from miyano_hrm.miyano_payroll import setup_mvl

	captured = {}
	real_exists = frappe.db.exists

	def site_without_custom_fields(doctype, *args, **kwargs):
		return None if doctype == "Custom Field" else real_exists(doctype, *args, **kwargs)

	with (
		patch.object(
			setup_mvl, "create_custom_fields", side_effect=lambda fields, **kw: captured.update(fields)
		),
		patch.object(frappe.db, "exists", side_effect=site_without_custom_fields),
		patch.object(frappe, "delete_doc_if_exists"),
	):
		setup_mvl.ensure_custom_fields()
	return {f"{doctype}-{df['fieldname']}" for doctype, fields in captured.items() for df in fields}


# Property Setter code của app tạo: mẫu in mặc định của phiếu lương (`setup_mvl.ensure_default_print_format`).
CODE_CREATED_PROPERTY_SETTERS = {"Salary Slip-main-default_print_format"}


def hook_paths(value):
	"""Mọi chuỗi đường dẫn hàm trong một giá trị hook (chuỗi, list, dict lồng nhau)."""
	if isinstance(value, str):
		yield value
	elif isinstance(value, dict):
		for item in value.values():
			yield from hook_paths(item)
	elif isinstance(value, list | tuple):
		for item in value:
			yield from hook_paths(item)


class TestSingleOwner(PerTestRollback, FrappeTestCase):
	# ------------------------------------------------------------------ Custom Field / Property Setter
	def test_no_field_or_setter_has_two_owners(self):
		"""Trong `miyano_hrm`: một Custom Field / Property Setter chỉ ở một trong fixtures, `custom/*.json`, code."""
		fixture_cf = {r["name"] for r in fixture_records(APP_DIR) if r.get("doctype") == "Custom Field"}
		fixture_ps = {r["name"] for r in fixture_records(APP_DIR) if r.get("doctype") == "Property Setter"}
		filters = {e["dt"]: set(e["filters"]["name"][1]) for e in hooks.fixtures if isinstance(e, dict)}
		self.assertEqual(filters["Custom Field"], fixture_cf, "bộ lọc fixtures và file fixtures phải khớp")
		self.assertEqual(filters["Property Setter"], fixture_ps, "bộ lọc fixtures và file fixtures phải khớp")
		custom_cf, custom_ps = custom_json_names()
		code_cf = code_created_custom_fields()
		self.assertTrue(code_cf, "không đọc được Custom Field nào `setup_mvl` tạo")
		self.assertIn("Salary Slip-custom_lunch_days", code_cf)

		for kind, owners in (
			("Custom Field", {"fixtures": fixture_cf, "custom/*.json": custom_cf, "code": code_cf}),
			(
				"Property Setter",
				{"fixtures": fixture_ps, "custom/*.json": custom_ps, "code": CODE_CREATED_PROPERTY_SETTERS},
			),
		):
			seen = {}
			for owner, names in owners.items():
				for name in names:
					seen.setdefault(name, []).append(owner)
			self.assertEqual({n: o for n, o in seen.items() if len(o) > 1}, {}, f"{kind} có hai chủ")

	# ------------------------------------------------------------------ quyền, Workflow, Custom Role
	def test_app_writes_no_permissions_or_workflows(self):
		fixture_doctypes = {e["dt"] if isinstance(e, dict) else e for e in hooks.fixtures}
		self.assertFalse(
			fixture_doctypes & set(PERMISSION_DOCTYPES), "fixtures không được khai quyền / Workflow"
		)
		self.assertFalse(
			{r.get("doctype") for r in fixture_records(APP_DIR)} & set(PERMISSION_DOCTYPES),
			"file fixtures không được chứa quyền / Workflow",
		)
		for path in custom_json_files():
			with open(path, encoding="utf-8") as f:
				self.assertFalse(json.load(f).get("custom_perms"), f"{path}: không đặt custom_perms")
		self.assertEqual(files_creating(PERMISSION_DOCTYPES), {}, "code của app không tạo quyền / Workflow")

		# Chạy thật các hook `after_migrate` (rollback sau test): không thêm bản ghi quyền / Workflow nào.
		before = {doctype: frappe.db.count(doctype) for doctype in PERMISSION_DOCTYPES}
		for path in frappe.get_hooks("after_migrate", app_name="miyano_hrm"):
			frappe.get_attr(path)()
		self.assertEqual({doctype: frappe.db.count(doctype) for doctype in PERMISSION_DOCTYPES}, before)

	# ------------------------------------------------------------------ workspace
	def test_app_defines_workspaces_only_in_fixtures(self):
		"""Workspace HR thuộc fixtures của `miyano_hrm` (Q5): app không có JSON workspace trong module, không tạo
		workspace bằng code. Phần `miyano_workspace` của `miyano_erp` chờ Task 17."""
		self.assertEqual(glob.glob(os.path.join(APP_DIR, "*", "workspace", "*", "*.json")), [])
		self.assertEqual(files_creating(("Workspace",)), {})

	# ------------------------------------------------------------------ DocType JSON
	def test_no_doctype_json_shared_with_standard_apps(self):
		ours = doctype_json_names(APP_DIR)
		self.assertTrue(ours)
		for app in ("frappe", "erpnext", "hrms"):
			shared = set(ours) & set(doctype_json_names(frappe.get_app_path(app)))
			self.assertEqual(shared, set(), f"DocType có JSON ở cả `miyano_hrm` và `{app}`")

	def test_doctype_json_in_one_app(self):
		skip_unless_on_bench(self)
		shared = set(doctype_json_names(APP_DIR)) & set(doctype_json_names(app_package_dir(OTHER_APP)))
		self.assertEqual(shared, set(), f"DocType có JSON ở cả `miyano_hrm` và `{OTHER_APP}`")

	# ------------------------------------------------------------------ 7 script đã viết lại thành code
	def assert_no_converted_script_in_fixtures(self, package_dir, app_hooks):
		converted = {(dt, name) for dt, names in CONVERTED_SCRIPTS.items() for name in names}
		in_files = {(r.get("doctype"), r.get("name")) for r in fixture_records(package_dir)}
		self.assertEqual(in_files & converted, set(), package_dir)
		for entry in getattr(app_hooks, "fixtures", None) or []:
			doctype = entry if isinstance(entry, str) else entry.get("dt")
			if doctype not in CONVERTED_SCRIPTS:
				continue
			# Server / Client Script trong fixtures chỉ được lọc theo danh sách tên, để đọc được ở đây
			names = (entry.get("filters") or {}).get("name") if isinstance(entry, dict) else None
			self.assertTrue(
				names and names[0] == "in", f"fixtures {doctype} phải lọc theo danh sách tên: {entry}"
			)
			self.assertFalse(set(names[1]) & set(CONVERTED_SCRIPTS[doctype]), entry)

	def test_converted_scripts_not_in_fixtures(self):
		self.assertEqual(sorted(CONVERTED_SCRIPTS), ["Client Script", "Server Script"])
		self.assertEqual(
			(len(CONVERTED_SCRIPTS["Server Script"]), len(CONVERTED_SCRIPTS["Client Script"])), (5, 2)
		)
		self.assert_no_converted_script_in_fixtures(APP_DIR, hooks)

	def test_converted_scripts_not_in_fixtures_of_other_app(self):
		skip_unless_on_bench(self)
		self.assert_no_converted_script_in_fixtures(app_package_dir(OTHER_APP), load_hooks(OTHER_APP))

	# ------------------------------------------------------------------ hook trùng việc
	def test_doc_events_not_duplicated(self):
		"""Không DocType, endpoint, job nào có hook ở cả hai app; code nhân sự `miyano_hr` đã rời `miyano_erp`."""
		skip_unless_on_bench(self)
		other = load_hooks(OTHER_APP)
		for name in (
			"doc_events",
			"doctype_js",
			"doctype_list_js",
			"doctype_tree_js",
			"doctype_calendar_js",
			"override_doctype_class",
			"override_doctype_dashboards",
			"override_whitelisted_methods",
			# lọc quyền theo phạm vi: chủ duy nhất là RBAC của `miyano_erp` (ngoại lệ spec mục 5.1)
			"permission_query_conditions",
			"has_permission",
		):
			ours, theirs = getattr(hooks, name, None) or {}, getattr(other, name, None) or {}
			# "*" của `miyano_erp` là chốt RBAC / thông báo chung cho mọi DocType, `miyano_hrm` không khai "*"
			self.assertNotIn("*", ours, name)
			self.assertEqual(set(ours) & set(theirs) - {"*"}, set(), f"{name}: cùng khoá ở hai app")

		def job_functions(app_hooks):
			return {
				path.rsplit(".", 1)[-1] for path in hook_paths(getattr(app_hooks, "scheduler_events", {}))
			}

		self.assertEqual(
			job_functions(hooks) & job_functions(other), set(), "scheduler_events: cùng job ở hai app"
		)

		# Phần `miyano_hr` còn ở `miyano_erp` chỉ là gieo cấu hình (`setup`), chờ bản xuất 04/12.
		left = {
			path
			for name, value in vars(other).items()
			if not name.startswith("_")
			for path in hook_paths(value)
			if "miyano_erp.miyano_hr." in path or "js/miyano_hr/" in path
		}
		self.assertEqual({p for p in left if not p.startswith("miyano_erp.miyano_hr.setup.")}, set())

	def test_cross_repo_checks_find_the_other_app(self):
		"""Bench2 có `miyano_erp`: các test hai app ở trên không được lặng lẽ bỏ qua ở đó."""
		if frappe.local.site != "miyano2":
			self.skipTest("chỉ khẳng định trên site `miyano2` của bench2")
		self.assertTrue(is_on_bench(OTHER_APP))

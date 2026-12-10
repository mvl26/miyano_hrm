# Copyright (c) 2026, Miyano Việt Nam.
"""Mỗi bản ghi cấu hình, mỗi việc chỉ có một chủ (spec mục 5.1, Review Focus 3; Task 16).

Đọc file của `miyano_hrm` và của `miyano_erp` (tìm theo thư mục `apps/` của bench, `bench_apps`). Bench không có
`miyano_erp` (CI) thì phần kiểm hai app bỏ qua, có ghi lý do; phần kiểm riêng `miyano_hrm` vẫn chạy.

Đã kiểm ở đây (10/12/2026):

- Custom Field, Property Setter của `miyano_hrm` có đúng một chủ trong app: fixtures, `custom/*.json`,
  `seed_data/hr_customizations.json` hoặc code tạo trường (`setup_mvl`);
- `miyano_hrm` không ghi quyền, Workflow, Custom Role; workspace do `hr_workspaces` gieo từ file dữ liệu,
  không qua fixtures;
- không DocType nào có JSON ở `miyano_hrm` và một app khác;
- 7 script đã viết lại thành code không nằm trong fixtures của app nào;
- không hook nào của hai app cùng làm một việc trên cùng DocType / endpoint / job.

Cấu hình nhân sự và tuỳ biến Employee đã chuyển hết sang `miyano_hrm` (`seed_data/hr_customizations.json`,
spec mục 5.9): `miyano_erp` không còn module `Miyano HR`, không còn Custom Field Employee ở `miyano_core`
(`test_erp_has_no_hr_module`); `Attendance Request-custom_approver` chỉ ở fixtures. 11 workspace HR, 6 khối
HTML và report "khoản tạm ứng" cũng đã chuyển (`test_workspaces_blocks_reports_have_one_owner`).
"""

import glob
import json
import os
import re
from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm import hooks
from miyano_hrm.miyano_hrm import hr_customizations, hr_reports, hr_workspaces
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


def hr_customizations_names() -> tuple[set[str], set[str]]:
	"""Custom Field, Property Setter mà `seed_data/hr_customizations.json` tạo (tên theo quy tắc của Frappe)."""
	data = hr_customizations.load_data()
	fields = {f"{dt}-{df['fieldname']}" for dt, rows in data["custom_fields"].items() for df in rows}
	setters = {
		f"{ps['doc_type']}-{ps['field_name'] or 'main'}-{ps['property']}" for ps in data["property_setters"]
	}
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
		"""Trong `miyano_hrm`: một Custom Field / Property Setter chỉ ở một trong fixtures, `custom/*.json`, file gieo
		`hr_customizations.json`, code."""
		fixture_cf = {r["name"] for r in fixture_records(APP_DIR) if r.get("doctype") == "Custom Field"}
		fixture_ps = {r["name"] for r in fixture_records(APP_DIR) if r.get("doctype") == "Property Setter"}
		filters = {e["dt"]: set(e["filters"]["name"][1]) for e in hooks.fixtures if isinstance(e, dict)}
		self.assertEqual(filters["Custom Field"], fixture_cf, "bộ lọc fixtures và file fixtures phải khớp")
		self.assertEqual(filters["Property Setter"], fixture_ps, "bộ lọc fixtures và file fixtures phải khớp")
		custom_cf, custom_ps = custom_json_names()
		seed_cf, seed_ps = hr_customizations_names()
		self.assertIn("Employee-ma_chinh_sach_bhxh", seed_cf)
		code_cf = code_created_custom_fields()
		self.assertTrue(code_cf, "không đọc được Custom Field nào `setup_mvl` tạo")
		self.assertIn("Salary Slip-custom_lunch_days", code_cf)

		for kind, owners in (
			(
				"Custom Field",
				{
					"fixtures": fixture_cf,
					"custom/*.json": custom_cf,
					"hr_customizations.json": seed_cf,
					"code": code_cf,
				},
			),
			(
				"Property Setter",
				{
					"fixtures": fixture_ps,
					"custom/*.json": custom_ps,
					"hr_customizations.json": seed_ps,
					"code": CODE_CREATED_PROPERTY_SETTERS,
				},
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

	# ------------------------------------------------------------------ workspace, khối HTML, report
	def test_workspaces_blocks_reports_have_one_owner(self):
		"""Workspace HR, khối HTML, report "khoản tạm ứng" do `hr_workspaces` / `hr_reports` gieo từ
		`seed_data/` (spec mục 5.9): app không có JSON workspace trong module, fixtures không có Workspace, và
		khi có `miyano_erp` thì tên của hai bên không trùng."""
		self.assertEqual(glob.glob(os.path.join(APP_DIR, "*", "workspace", "*", "*.json")), [])
		fixture_doctypes = {e["dt"] if isinstance(e, dict) else e for e in hooks.fixtures}
		self.assertNotIn("Workspace", fixture_doctypes)
		self.assertNotIn("Workspace", {r.get("doctype") for r in fixture_records(APP_DIR)})
		workspaces = {w["name"] for w in hr_workspaces.load_data()["workspaces"]}
		blocks = {b["name"] for b in hr_workspaces.load_data()["custom_html_blocks"]}
		blocks.add(hr_customizations.load_data()["custom_html_block"]["name"])
		reports = {r["name"] for r in hr_reports.load_data()}
		self.assertEqual((len(workspaces), len(reports)), (11, 1))
		self.assertEqual(files_creating(("Workspace",)), {"miyano_hrm/hr_workspaces.py": ["Workspace"]})
		self.assertEqual(len(blocks), 7)
		# Hai hook gieo có trong hooks, báo cáo trước workspace như `miyano_erp`
		for name in ("after_install", "after_migrate"):
			paths = getattr(hooks, name)
			self.assertLess(
				paths.index(f"miyano_hrm.miyano_hrm.hr_reports.{name}"),
				paths.index(f"miyano_hrm.miyano_hrm.hr_workspaces.{name}"),
			)

		skip_unless_on_bench(self)
		erp_data = os.path.join(app_package_dir(OTHER_APP), "miyano_workspace", "du_lieu")
		with open(os.path.join(erp_data, "workspaces.json"), encoding="utf-8") as f:
			erp_workspaces = {w["name"] for w in json.load(f)}
		with open(os.path.join(erp_data, "custom_html_blocks.json"), encoding="utf-8") as f:
			erp_blocks = {b["name"] for b in json.load(f)}
		reports_file = os.path.join(app_package_dir(OTHER_APP), "miyano_reports", "du_lieu", "reports.json")
		with open(reports_file, encoding="utf-8") as f:
			erp_reports = {r["name"] for r in json.load(f)}
		self.assertEqual(workspaces & erp_workspaces, set())
		self.assertEqual(blocks & erp_blocks, set())
		self.assertEqual(reports & erp_reports, set())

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

		# `miyano_erp` không còn hook nào của `miyano_hr` (kể cả `setup`: đã sang `hr_customizations`).
		left = {
			path
			for name, value in vars(other).items()
			if not name.startswith("_")
			for path in hook_paths(value)
			if "miyano_erp.miyano_hr." in path or "js/miyano_hr/" in path
		}
		self.assertEqual(left, set())

	def test_erp_has_no_hr_module(self):
		"""`miyano_erp` không còn phần nhân sự: module, thư mục, hook, trường Employee của `miyano_core`."""
		skip_unless_on_bench(self)
		erp_dir = app_package_dir(OTHER_APP)
		with open(os.path.join(erp_dir, "modules.txt"), encoding="utf-8") as f:
			self.assertNotIn("Miyano HR", [line.strip() for line in f])
		self.assertFalse(os.path.exists(os.path.join(erp_dir, "miyano_hr")))
		with open(os.path.join(erp_dir, "hooks.py"), encoding="utf-8") as f:
			self.assertNotIn("miyano_erp.miyano_hr.", f.read())
		with open(os.path.join(erp_dir, "miyano_core", "du_lieu", "tuy_bien.json"), encoding="utf-8") as f:
			core = json.load(f)
		self.assertNotIn("Employee", core["custom_fields"])
		self.assertEqual([ps for ps in core["property_setters"] if ps["doc_type"] == "Employee"], [])

	def test_cross_repo_checks_find_the_other_app(self):
		"""Bench2 có `miyano_erp`: các test hai app ở trên không được lặng lẽ bỏ qua ở đó."""
		if frappe.local.site != "miyano2":
			self.skipTest("chỉ khẳng định trên site `miyano2` của bench2")
		self.assertTrue(is_on_bench(OTHER_APP))

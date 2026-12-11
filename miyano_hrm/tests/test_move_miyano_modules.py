# Copyright (c) 2026, Miyano Việt Nam.
"""Test patch `move_miyano_modules` (Task 19).

`TestMovedRecordsReimport` (review cuối): bản ghi không phải DocType chỉ được `sync_all` / `sync_dashboards` nạp lại khi
`modified` của JSON MỚI HƠN trong DB (`frappe/modules/import_file.py`, `import_file_by_path`). Production giữ `modified`
của JSON fork, nên JSON nào đổi nội dung so với fork (ngoài `module`) mà không tăng `modified` thì nội dung mới không
bao giờ lên production. So với fork cần bản clone `$REF` (`MIYANO_HRMS_REF`, mặc định `/home/miyano/frappe-ref/hrms`);
không có thì bỏ qua (CI). Test ba Number Card thì chạy ở mọi nơi.

Chạy bằng `bench --site miyano2 run-tests --app miyano_hrm --module miyano_hrm.tests.test_move_miyano_modules`.
"""

import json
import os
import subprocess
from unittest.mock import patch as mock_patch

import frappe
from frappe.modules.import_file import import_file_by_path
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.patches.v1_0 import move_miyano_modules as patch
from miyano_hrm.tests.isolation import PerTestRollback

DOCTYPE = "Business Trip"
REIMPORT_DOCTYPE = "Attendance Code"
REIMPORT_JSON = "miyano_timekeeping/doctype/attendance_code/attendance_code.json"

FORK_REF = os.environ.get("MIYANO_HRMS_REF", "/home/miyano/frappe-ref/hrms")
FORK_COMMIT = "0c2e5de"
# so nội dung với fork thì bỏ hai khoá này: `module` là thứ patch đổi, `modified` là thứ đang được kiểm
IGNORED_KEYS = ("module", "modified")
# Number Card của báo cáo giờ làm (Task 14) trên production: `method` trỏ `hrms.hr.working_hours`, không còn ở `hrms`
# gốc; `modified` của bản ghi = `modified` trong JSON fork
FORK_CARDS = {
	"Total Working Hours (This Month)": (
		"total_working_hours_(this_month)",
		"hrms.hr.working_hours.get_total_working_hours_card",
	),
	"Employees Under Target": ("employees_under_target", "hrms.hr.working_hours.get_under_target_count_card"),
	"Average Working Hours per Employee": (
		"average_working_hours_per_employee",
		"hrms.hr.working_hours.get_avg_working_hours_card",
	),
}
FORK_CARD_MODIFIED = "2026-06-30 00:00:00.000000"


def git_ref(*args):
	return subprocess.run(
		["git", "-C", FORK_REF, *args], capture_output=True, text=True, timeout=60, check=False
	)


def fork_available():
	return os.path.isdir(FORK_REF) and git_ref("cat-file", "-e", f"{FORK_COMMIT}^{{commit}}").returncode == 0


def fork_path_of(path, tree):
	"""Đường dẫn JSON cùng bản ghi trong fork (`hrms/<module>/<loại>/<thư mục>/<thư mục>.json`), hoặc None."""
	folder = os.path.basename(os.path.dirname(path))
	kind = os.path.basename(os.path.dirname(os.path.dirname(path)))
	tail = f"/{folder}/{folder}.json"
	if kind.endswith("_dashboard"):
		hits = [t for t in tree if t.endswith(tail) and "_dashboard/" in t]
	else:
		hits = [t for t in tree if t.endswith(f"/{kind}{tail}")]
	if len(hits) > 1:
		raise AssertionError(f"{path}: nhiều file fork khớp {hits}")
	return hits[0] if hits else None


def without_ignored(doc):
	return {key: value for key, value in doc.items() if key not in IGNORED_KEYS}


def read_json(path):
	with open(path, encoding="utf-8") as handle:
		return json.load(handle)


class TestMoveMiyanoModules(PerTestRollback, FrappeTestCase):
	def test_module_map_covers_every_json(self):
		table = patch.module_map()
		paths = list(patch.scan_json_files())
		self.assertTrue(paths)
		for path, module in paths:
			doc = read_json(path)
			self.assertEqual(table[(doc["doctype"], doc["name"])], doc["module"], path)
			self.assertEqual(doc["module"], module, path)
		self.assertEqual(len(table), len(paths))

	def test_module_map_covers_every_record_type(self):
		types = {doctype for doctype, _name in patch.module_map()}
		self.assertEqual(
			types,
			{
				"DocType",
				"Report",
				"Page",
				"Print Format",
				"Dashboard Chart Source",
				"Dashboard Chart",
				"Number Card",
				"Dashboard",
			},
		)
		self.assertIn(("Dashboard", "Working Hours"), patch.module_map())
		self.assertEqual(patch.module_map()[("Report", "MVL Salary Register")], "Miyano Payroll")

	def test_execute_moves_records(self):
		for (doctype, name), _module in patch.module_map().items():
			if frappe.db.exists(doctype, name):
				frappe.db.set_value(doctype, name, "module", "HR", update_modified=False)
		patch.execute()
		checked = 0
		for (doctype, name), module in patch.module_map().items():
			if frappe.db.exists(doctype, name):
				self.assertEqual(frappe.db.get_value(doctype, name, "module"), module, (doctype, name))
				checked += 1
		self.assertGreater(checked, 0)

	def test_execute_keeps_modified_and_is_idempotent(self):
		modified = frappe.db.get_value("DocType", DOCTYPE, "modified")
		frappe.db.set_value("DocType", DOCTYPE, "module", "HR", update_modified=False)
		patch.execute()
		patch.execute()
		self.assertEqual(frappe.db.get_value("DocType", DOCTYPE, "module"), "Miyano Business Trip")
		self.assertEqual(frappe.db.get_value("DocType", DOCTYPE, "modified"), modified)

	def test_execute_skips_custom_doctype(self):
		# DocType tạo trên giao diện (custom = 1) không phải code của fork: không đụng tới
		frappe.db.set_value("DocType", DOCTYPE, {"module": "HR", "custom": 1}, update_modified=False)
		patch.execute()
		self.assertEqual(frappe.db.get_value("DocType", DOCTYPE, "module"), "HR")

	def test_execute_creates_missing_module_defs(self):
		for module in patch.NEW_MODULES:
			frappe.db.delete("Module Def", {"name": module})
		patch.execute()
		for module in patch.NEW_MODULES:
			self.assertEqual(frappe.db.get_value("Module Def", module, "app_name"), "miyano_hrm")

	def test_execute_skips_records_missing_on_site(self):
		frappe.db.delete("Print Format", {"name": "Giay Di Duong"})
		patch.execute()  # không lỗi, không tạo bản ghi
		self.assertFalse(frappe.db.exists("Print Format", "Giay Di Duong"))

	def test_changed_module_json_is_reimported(self):
		"""Chứng minh lý do của patch với DocType: mã băm đổi thì `sync_all` nạp lại, module về như JSON."""
		path = frappe.get_app_path("miyano_hrm", REIMPORT_JSON)
		frappe.db.set_value(
			"DocType", REIMPORT_DOCTYPE, {"module": "HR", "migration_hash": "stale"}, update_modified=False
		)
		# Nạp lại DocType thì frappe đồng bộ bảng. Site nâng từ v15 còn cột Check `int(1)`, frappe v16 muốn
		# `tinyint(4)` nên phát ALTER TABLE, mà DDL trong test là implicit commit. Thứ cần chứng minh là module,
		# không phải cột, nên bỏ bước đồng bộ bảng.
		with mock_patch.object(frappe.db, "updatedb"):
			imported = import_file_by_path(path, force=False)
		self.assertTrue(imported)
		self.assertEqual(frappe.db.get_value("DocType", REIMPORT_DOCTYPE, "module"), "Miyano Timekeeping")


class TestMovedRecordsReimport(PerTestRollback, FrappeTestCase):
	def test_changed_records_have_newer_modified_than_fork(self):
		if not fork_available():
			self.skipTest(f"không có bản clone fork {FORK_REF}@{FORK_COMMIT}")
		listing = git_ref("ls-tree", "-r", "--name-only", FORK_COMMIT, "hrms/")
		self.assertEqual(listing.returncode, 0, listing.stderr)
		tree = listing.stdout.split()

		compared, stale = 0, []
		for path, _module in patch.scan_json_files():
			fork_path = fork_path_of(path, tree)
			if not fork_path:
				continue  # bản ghi mới của `miyano_hrm`: production chưa có, `sync_all` tạo mới
			shown = git_ref("show", f"{FORK_COMMIT}:{fork_path}")
			self.assertEqual(shown.returncode, 0, shown.stderr)
			fork, ours = json.loads(shown.stdout), read_json(path)
			compared += 1
			if without_ignored(ours) == without_ignored(fork):
				continue
			if str(ours.get("modified") or "") <= str(fork.get("modified") or ""):
				changed = sorted(
					key
					for key in set(without_ignored(ours)) | set(without_ignored(fork))
					if ours.get(key) != fork.get(key)
				)
				stale.append((ours["doctype"], ours["name"], changed))
		self.assertGreater(compared, 0)
		self.assertEqual(
			stale, [], "JSON đổi nội dung so với fork mà `modified` không mới hơn: migrate sẽ bỏ qua"
		)

	def test_number_cards_take_miyano_method_on_production_copy(self):
		"""Ba Number Card như trên production (method `hrms.hr.working_hours`, `modified` của fork) được nạp lại."""
		for name, (folder, fork_method) in FORK_CARDS.items():
			path = frappe.get_app_path(
				"miyano_hrm", "miyano_timekeeping", "number_card", folder, f"{folder}.json"
			)
			expected = read_json(path)["method"]
			self.assertTrue(expected.startswith("miyano_hrm."), expected)
			frappe.db.set_value(
				"Number Card",
				name,
				{"method": fork_method, "module": "Miyano Timekeeping", "modified": FORK_CARD_MODIFIED},
				update_modified=False,
			)
			import_file_by_path(path, force=False)  # như `sync_all` / `sync_dashboards` của `migrate`
			self.assertEqual(frappe.db.get_value("Number Card", name, "method"), expected, name)

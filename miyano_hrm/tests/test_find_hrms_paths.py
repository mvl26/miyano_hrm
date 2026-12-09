# Copyright (c) 2026, Miyano Việt Nam.
"""Test công cụ kiểm chuỗi `hrms.` (`miyano_hrm/tools/find_hrms_paths.py`).

Công cụ chạy cả bằng `exec()` trên bench không có `miyano_hrm`, nên test nạp nó đúng kiểu đó.

Chạy bằng `bench --site miyano2 run-tests --app miyano_hrm --module miyano_hrm.tests.test_find_hrms_paths`.
"""

import os
import re

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.tests.isolation import PerTestRollback

TOOL_PATH = os.path.join(os.path.dirname(__file__), "..", "tools", "find_hrms_paths.py")
INVENTORY = os.path.join(os.path.dirname(__file__), "..", "..", "docs", "inventory-tach-hrms.md")


def load_tool():
	namespace = {}
	with open(TOOL_PATH, encoding="utf-8") as handle:
		exec(handle.read(), namespace)
	return namespace


class TestFindHrmsPaths(PerTestRollback, FrappeTestCase):
	def test_find_hrms_paths_empty_on_clean_site(self):
		self.assertEqual(load_tool()["find_hrms_paths"](), [])

	def test_find_hrms_paths_detects_server_script(self):
		frappe.get_doc(
			{
				"doctype": "Server Script",
				"name": "test-hrms-path-task19",
				"script_type": "API",
				"api_method": "test_hrms_path_task19",
				"disabled": 1,
				"script": "import hrms.hr.attendance_exempt\nfrappe.response['x'] = 1",
			}
		).insert(ignore_permissions=True)
		hits = load_tool()["find_hrms_paths"]()
		self.assertEqual(
			hits,
			[
				{
					"doctype": "Server Script",
					"name": "test-hrms-path-task19",
					"field": "script",
					"match": "hrms.hr.attendance_exempt",
				}
			],
		)

	def test_custom_prefixes_and_other_fields(self):
		frappe.get_doc(
			{
				"doctype": "Client Script",
				"name": "test-hrms-path-client-task19",
				"dt": "Attendance",
				"enabled": 0,
				"script": "frappe.call('hrms.custom.thing')",
			}
		).insert(ignore_permissions=True)
		tool = load_tool()
		self.assertEqual(tool["find_hrms_paths"](["hrms.custom."])[0]["field"], "script")
		self.assertEqual(tool["find_hrms_paths"](["khong.co.chuoi.nay"]), [])

	def test_works_when_exec_splits_globals_and_locals(self):
		# console của bench chạy `exec(...)` với locals tách khỏi globals: hàm vẫn phải tự đủ
		local_scope = {}
		with open(TOOL_PATH, encoding="utf-8") as handle:
			exec(handle.read(), {}, local_scope)
		self.assertEqual(local_scope["find_hrms_paths"](), [])

	def test_tool_is_standalone(self):
		with open(TOOL_PATH, encoding="utf-8") as handle:
			source = handle.read()
		# chỉ `import frappe` bên trong hàm (dòng thụt vào), không import gì của `miyano_hrm`
		self.assertNotRegex(source, r"(?m)^(from|import) (frappe|miyano_hrm)")
		self.assertNotRegex(source, r"(?m)^\s*(from|import) miyano_hrm")

	def test_default_prefixes_match_inventory(self):
		"""Danh sách mặc định sinh từ inventory: file "A" chuyển vào `miyano_hrm`, trừ test và patch."""
		if not os.path.exists(INVENTORY):
			self.skipTest("không có inventory")
		expected = {"hrms.employee_picker"}
		with open(INVENTORY, encoding="utf-8") as handle:
			for line in handle:
				match = re.match(r"\| A \| `hrms/([^`]*)`", line)
				if not match or "`miyano_hrm/" not in line:
					continue
				path = match.group(1)
				if not re.search(r"\.(py|js)$", path):
					continue
				if re.search(r"(^|/)(tests?|patches)/|__init__|/test_|^test_", path):
					continue
				expected.add("hrms." + re.sub(r"\.(py|js)$", "", path).replace("/", "."))
		self.assertEqual(set(load_tool()["DEFAULT_PREFIXES"]), expected)

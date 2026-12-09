# Copyright (c) 2026, Miyano Việt Nam.
"""Mọi đường dẫn hàm/lớp khai trong `hooks.py` phải import được."""

import re

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm import hooks

# Chuỗi có dạng `pkg.module.name` (ít nhất hai dấu chấm, không khoảng trắng, không phải URL/đường dẫn file)
DOTTED = re.compile(r"^[A-Za-z_][\w]*(\.[A-Za-z_][\w]*){2,}$")
HOOK_PREFIXES = ("doc_events", "scheduler_events", "override_", "jinja", "after_", "before_")


def collect_paths(value):
	if isinstance(value, str):
		if DOTTED.match(value):
			yield value
	elif isinstance(value, dict):
		for key, item in value.items():
			yield from collect_paths(key)
			yield from collect_paths(item)
	elif isinstance(value, list | tuple):
		for item in value:
			yield from collect_paths(item)


class TestHooksResolve(FrappeTestCase):
	def test_every_hook_path_resolves(self):
		checked = 0
		for name, value in vars(hooks).items():
			if not name.startswith(HOOK_PREFIXES):
				continue
			for path in collect_paths(value):
				# khoá của doc_events là tên DocType hoặc "*", không phải đường dẫn; collect_paths đã lọc
				frappe.get_attr(path)
				checked += 1
		self.assertGreater(checked, 0, "hooks.py chưa có đường dẫn nào để kiểm")

	def test_required_apps_and_patch_hooks(self):
		self.assertEqual(hooks.required_apps, ["hrms"])
		for hook in ("before_request", "before_job", "before_tests"):
			self.assertIn("miyano_hrm.core_patches.apply", frappe.get_hooks(hook, app_name="miyano_hrm"))

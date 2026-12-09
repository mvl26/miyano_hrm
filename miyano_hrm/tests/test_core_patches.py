# Copyright (c) 2026, Miyano Việt Nam.
"""Cơ chế vá hàm lõi `miyano_hrm/core_patches.py`.

Test đỏ ở `test_registered_patches_match_upstream_hash` sau khi nâng `hrms` nghĩa là một hàm gốc đã
đổi: đọc lại hàm đó, sửa đoạn neo của bản vá rồi cập nhật mã băm, đừng xoá test.
"""

import importlib
import sys

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm import core_patches


def current(patch):
	module = importlib.import_module(patch.module)
	*cls, name = patch.attr.split(".")
	owner = getattr(module, cls[0]) if cls else module
	return getattr(owner, name)


def sample_function():
	return "gốc"


@frappe.whitelist()
def sample_whitelisted():
	return "gốc"


class TestCorePatches(FrappeTestCase):
	def setUp(self):
		core_patches.apply()

	def test_apply_is_idempotent(self):
		before = {p.key: current(p) for p in core_patches.PATCHES}
		core_patches.APPLIED.clear()
		core_patches.apply()
		core_patches.apply()
		for patch in core_patches.PATCHES:
			self.assertIs(current(patch), before[patch.key])
		self.assertEqual(core_patches.FAILED, {})

	def test_registered_patches_match_upstream_hash(self):
		for patch in core_patches.PATCHES:
			original = current(patch)
			original = getattr(original, "_miyano_original", original)
			self.assertEqual(core_patches.source_hash(original), patch.sha256, patch.key)
			self.assertEqual(getattr(current(patch), "_miyano_core_patch", None), patch.key, patch.key)

	def test_hash_mismatch_is_not_applied(self):
		patch = core_patches.CorePatch(
			key="_test_changed_original",
			module=__name__,
			attr="sample_function",
			sha256="0" * 64,
			edits=(('"gốc"', '"đã vá"'),),
			reason="test",
		)
		try:
			core_patches._apply(patch)
			self.assertIn(patch.key, core_patches.FAILED)
			self.assertNotIn(patch.key, core_patches.APPLIED)
			self.assertEqual(sample_function(), "gốc")
		finally:
			core_patches.FAILED.pop(patch.key, None)

	def test_matching_original_is_patched_in_place(self):
		original = sample_function
		patch = core_patches.CorePatch(
			key="_test_matching_original",
			module=__name__,
			attr="sample_function",
			sha256=core_patches.source_hash(original),
			edits=(('"gốc"', '"đã vá"'),),
			reason="test",
		)
		module = sys.modules[__name__]
		try:
			core_patches._apply(patch)
			self.assertIn(patch.key, core_patches.APPLIED)
			self.assertEqual(module.sample_function(), "đã vá")
			self.assertIs(module.sample_function._miyano_original, original)
		finally:
			module.sample_function = original
			core_patches.APPLIED.pop(patch.key, None)

	def test_whitelisted_function_is_patched_and_stays_whitelisted(self):
		"""`frappe.whitelist` bọc hàm (`functools.wraps`); bản vá vẫn phải trỏ về tệp gốc và còn whitelist."""
		import inspect

		original = sample_whitelisted
		patch = core_patches.CorePatch(
			key="_test_whitelisted_original",
			module=__name__,
			attr="sample_whitelisted",
			sha256=core_patches.source_hash(original),
			edits=(('"gốc"', '"đã vá"'),),
			reason="test",
		)
		module = sys.modules[__name__]
		try:
			core_patches._apply(patch)
			self.assertEqual(module.sample_whitelisted(), "đã vá")
			frappe.is_whitelisted(module.sample_whitelisted)
			self.assertEqual(inspect.unwrap(module.sample_whitelisted).__code__.co_filename, __file__)
		finally:
			module.sample_whitelisted = original
			core_patches.APPLIED.pop(patch.key, None)

	def test_missing_anchor_is_an_error(self):
		with self.assertRaises(ValueError):
			core_patches.patched_source("def f():\n\treturn 1\n", (("không có", "x"),))

	def test_hooks_apply_patches_for_requests_jobs_and_tests(self):
		for hook in ("before_request", "before_job", "before_tests"):
			self.assertIn("miyano_hrm.core_patches.apply", frappe.get_hooks(hook, app_name="miyano_hrm"))

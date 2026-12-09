# Copyright (c) 2026, Miyano Việt Nam.
"""Cơ chế vá hàm lõi `miyano_hrm/core_patches.py`.

Test đỏ ở `test_registered_patches_match_upstream_hash` sau khi nâng `hrms` nghĩa là một hàm gốc đã
đổi: đọc lại hàm đó, sửa đoạn neo của bản vá rồi cập nhật mã băm, đừng xoá test.

Test đỏ ở `test_job_entry_points_are_patched_in_place` nghĩa là `hrms` (hoặc app) nay xếp hàng một hàm đã vá
làm job RQ: đặt `in_place=True` cho bản vá đó (lý do ở docstring của `core_patches`).

`TestCheckAfterMigrate` (review cuối): bản vá lệch mã băm trên site phải lộ ra sau `migrate` (Error Log + dòng cảnh báo),
không chỉ ở stderr của tiến trình web/worker, và không được làm hỏng `migrate`.
"""

import ast
import contextlib
import dataclasses
import importlib
import io
import os
import sys
from unittest import mock

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm import core_patches
from miyano_hrm.tests.isolation import PerTestRollback

CHECK = "miyano_hrm.core_patches.check_after_migrate"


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


def sample_job_entry():
	return "gốc"


def job_entry_points(package) -> set[str]:
	"""Đường dẫn ``module.ham`` mà mã của ``package`` (trừ test) xếp hàng làm job RQ:
	``frappe.enqueue(<hàm>, ...)``, ``enqueue(method=<hàm>)`` hoặc chuỗi đường dẫn. Phương thức của doc
	(``frappe.enqueue(self._process)``: pickle cả doc, bỏ pickle là lấy phương thức của lớp) ghi ``*.<tên>``."""
	root = os.path.dirname(importlib.import_module(package).__file__)
	found = set()
	for folder, _dirs, files in os.walk(root):
		for name in files:
			if not name.endswith(".py") or name.startswith("test_"):
				continue
			path = os.path.join(folder, name)
			rel = os.path.relpath(path[:-3], os.path.dirname(root)).replace(os.sep, ".")
			module = rel.removesuffix(".__init__")
			with open(path, encoding="utf-8") as f:
				tree = ast.parse(f.read())
			imported = {
				alias.asname or alias.name: f"{node.module}.{alias.name}"
				for node in ast.walk(tree)
				if isinstance(node, ast.ImportFrom) and node.module and not node.level
				for alias in node.names
			}
			for node in ast.walk(tree):
				func = getattr(node, "func", None)
				if (
					not isinstance(node, ast.Call)
					or getattr(func, "id", getattr(func, "attr", None)) != "enqueue"
				):
					continue
				method = (
					node.args[0]
					if node.args
					else next((k.value for k in node.keywords if k.arg == "method"), None)
				)
				if isinstance(method, ast.Name):
					found.add(imported.get(method.id, f"{module}.{method.id}"))
				elif isinstance(method, ast.Constant) and isinstance(method.value, str):
					found.add(method.value)
				elif isinstance(method, ast.Attribute):
					found.add(f"*.{method.attr}")
	return found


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

	def test_in_place_patch_reaches_a_reference_taken_before_apply(self):
		"""Job RQ: `execute_job` có hàm trong tay (bỏ pickle theo tên module, hoặc `frappe.get_attr` chuỗi)
		TRƯỚC khi hook `before_job` gọi `apply()`. Bản vá chỉ gắn đè tên trên module thì tham chiếu đó vẫn chạy
		mã gốc; bản vá tại chỗ phải tới được cả nó, và gỡ ra thì trả lại đúng mã gốc."""
		taken_before_apply = sample_job_entry
		patch = core_patches.CorePatch(
			key="_test_in_place_original",
			module=__name__,
			attr="sample_job_entry",
			sha256=core_patches.source_hash(taken_before_apply),
			edits=(('"gốc"', '"đã vá"'),),
			reason="test",
			in_place=True,
		)
		module = sys.modules[__name__]
		try:
			core_patches._apply(patch)
			self.assertIn(patch.key, core_patches.APPLIED)
			self.assertEqual(module.sample_job_entry(), "đã vá")
			self.assertEqual(taken_before_apply(), "đã vá")
			self.assertIs(module.sample_job_entry._miyano_original, taken_before_apply)
			# mã băm vẫn đo trên mã nguồn gốc; áp lại không vá chồng
			self.assertEqual(core_patches.source_hash(taken_before_apply), patch.sha256)
			core_patches.APPLIED.pop(patch.key)
			core_patches._apply(patch)
			self.assertEqual(taken_before_apply(), "đã vá")
		finally:
			core_patches.restore(patch)
		self.assertIs(module.sample_job_entry, taken_before_apply)
		self.assertEqual(taken_before_apply(), "gốc")
		self.assertNotIn(patch.key, core_patches.APPLIED)

	def test_job_entry_points_are_patched_in_place(self):
		"""Hàm đã vá mà `hrms` hoặc app xếp hàng làm job thì phải vá tại chỗ (`in_place=True`)."""
		entry_points = job_entry_points("hrms") | job_entry_points("miyano_hrm")
		payroll_job = "hrms.payroll.doctype.payroll_entry.payroll_entry.create_salary_slips_for_employees"
		self.assertIn(payroll_job, entry_points, "bộ dò không còn thấy job lập phiếu lương của hrms")
		for patch in core_patches.PATCHES:
			*cls, name = patch.attr.split(".")
			if f"{patch.module}.{patch.attr}" in entry_points or (cls and f"*.{name}" in entry_points):
				self.assertTrue(patch.in_place, patch.key)

	def test_missing_anchor_is_an_error(self):
		with self.assertRaises(ValueError):
			core_patches.patched_source("def f():\n\treturn 1\n", (("không có", "x"),))

	def test_hooks_apply_patches_for_requests_jobs_and_tests(self):
		for hook in ("before_request", "before_job", "before_tests"):
			self.assertIn("miyano_hrm.core_patches.apply", frappe.get_hooks(hook, app_name="miyano_hrm"))


class TestCheckAfterMigrate(PerTestRollback, FrappeTestCase):
	def setUp(self):
		# Error Log là bảng MyISAM: rollback của test không xoá được, phải tự dọn bản ghi test sinh ra
		existing = {log.name for log in self.error_logs()}
		self.addCleanup(self.delete_new_error_logs, existing)

	def delete_new_error_logs(self, existing):
		for log in self.error_logs():
			if log.name not in existing:
				frappe.db.delete("Error Log", {"name": log.name})

	def error_logs(self):
		return frappe.get_all(
			"Error Log", filters={"method": core_patches.CHECK_ERROR_TITLE}, fields=["name", "error"]
		)

	def run_check(self):
		out = io.StringIO()
		with contextlib.redirect_stdout(out):
			problems = core_patches.check_after_migrate()
		return problems, out.getvalue()

	def test_wired_to_after_migrate(self):
		self.assertIn(CHECK, frappe.get_hooks("after_migrate", app_name="miyano_hrm"))

	def test_clean_site_logs_nothing(self):
		before = len(self.error_logs())
		problems, printed = self.run_check()
		self.assertEqual(problems, {})
		self.assertEqual(printed, "")
		self.assertEqual(len(self.error_logs()), before)

	def test_hash_mismatch_writes_error_log_and_prints_without_raising(self):
		target = core_patches.PATCHES[0]
		drifted = dataclasses.replace(target, sha256="0" * 64)
		before = len(self.error_logs())
		with mock.patch.object(core_patches, "PATCHES", (drifted, *core_patches.PATCHES[1:])):
			problems, printed = self.run_check()  # không raise
		self.assertEqual(list(problems), [target.key])
		self.assertIn("đã đổi", problems[target.key])
		logs = self.error_logs()
		self.assertEqual(len(logs), before + 1)
		self.assertTrue(any(target.key in (log.error or "") for log in logs))
		self.assertIn(target.key, printed)
		self.assertIn("miyano_hrm", printed)

	def test_missing_anchor_and_missing_function_are_reported(self):
		target = core_patches.PATCHES[0]
		no_anchor = dataclasses.replace(target, key="_test_no_anchor", edits=(("không có đoạn này", "x"),))
		no_function = dataclasses.replace(target, key="_test_no_function", attr="ham_khong_ton_tai")
		with mock.patch.object(core_patches, "PATCHES", (no_anchor, no_function)):
			problems, _printed = self.run_check()
		self.assertEqual(sorted(problems), ["_test_no_anchor", "_test_no_function"])

	def test_failure_recorded_by_apply_in_this_process_is_reported(self):
		# chạy như job (`before_job` đã gọi `apply()`): bản vá hỏng trong tiến trình này cũng phải lộ ra
		with mock.patch.dict(core_patches.FAILED, {"_test_failed_in_process": "lỗi khi vá: ValueError()"}):
			problems, printed = self.run_check()
		self.assertEqual(problems, {"_test_failed_in_process": "lỗi khi vá: ValueError()"})
		self.assertIn("_test_failed_in_process", printed)

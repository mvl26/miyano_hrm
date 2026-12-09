# Copyright (c) 2026, Miyano Việt Nam.
"""`commit_unless_test` (fork `hrms/db_utils.py`): công cụ chạy dài commit khi chạy thật, không commit
khi đang chạy test (một commit giữa chừng rò dữ liệu test sang mọi test class chạy sau)."""

from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.miyano_hrm.db_utils import commit_unless_test


class TestCommitUnlessTest(FrappeTestCase):
	def test_no_commit_while_testing(self):
		with patch.object(frappe.local.db, "commit") as commit:
			self.assertFalse(commit_unless_test())
		commit.assert_not_called()

	def test_commits_outside_tests(self):
		# `frappe.flags` là dict: `patch.dict` trả lại đúng giá trị cũ, `patch.object` thì xoá mất khoá
		with patch.object(frappe.local.db, "commit") as commit, patch.dict(frappe.flags, {"in_test": False}):
			self.assertTrue(commit_unless_test())
		commit.assert_called_once()

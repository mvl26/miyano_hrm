# Copyright (c) 2026, Miyano Việt Nam.
"""Chặn endpoint `hrms.subscription_utils.get_add_on_details` (Task 15, Q-T15-1).

Upstream mở cho khách (`allow_guest`) và trả số nhân viên; fork xoá file nên production không có endpoint này.
Test đi qua `frappe.handler.execute_cmd` như một request HTTP thật.
"""

import frappe
from frappe.handler import execute_cmd
from frappe.tests.utils import FrappeTestCase

CMD = "hrms.subscription_utils.get_add_on_details"


class TestSubscriptionBlock(FrappeTestCase):
	def setUp(self):
		# `execute_cmd` đọc `frappe.local.request.method` để kiểm phương thức HTTP.
		frappe.local.request = frappe._dict(method="GET")

	def tearDown(self):
		frappe.local.request = None
		frappe.set_user("Administrator")
		frappe.local.form_dict = frappe._dict()

	def call_as(self, user):
		frappe.set_user(user)
		frappe.local.form_dict = frappe._dict(cmd=CMD, plan="Basic")
		return execute_cmd(CMD)

	def test_hook_tro_sang_ham_miyano(self):
		self.assertEqual(
			frappe.override_whitelisted_method(CMD),
			"miyano_hrm.miyano_hrm.blocked_endpoints.get_add_on_details",
		)

	def test_khach_bi_tu_choi_va_khong_co_so_dem(self):
		with self.assertRaises(frappe.PermissionError):
			self.call_as("Guest")

	def test_nguoi_dung_thuong_bi_tu_choi(self):
		with self.assertRaises(frappe.PermissionError):
			self.call_as("test@example.com")

	def test_administrator_cung_bi_tu_choi(self):
		with self.assertRaises(frappe.PermissionError):
			self.call_as("Administrator")

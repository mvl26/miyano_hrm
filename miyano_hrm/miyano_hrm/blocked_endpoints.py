# Copyright (c) 2026, Miyano Việt Nam.
"""Endpoint của `hrms` mà Miyano không có trên production (Task 15, Q-T15-1)."""

import frappe


@frappe.whitelist()
def get_add_on_details(plan: str | None = None):
	"""Thay `hrms.subscription_utils.get_add_on_details`, từ chối mọi người.

	Bản `hrms` 15.64 mở hàm này cho khách (`allow_guest=True`) và trả số nhân viên đang làm việc, nên người chưa
	đăng nhập dò được quy mô nhân sự. Fork Miyano xoá cả file `subscription_utils.py`, tức production không có
	endpoint. Hook `override_whitelisted_methods` đưa mọi lời gọi HTTP về hàm này; hàm không `allow_guest` nên
	khách bị chặn từ `frappe.is_whitelisted`, người đã đăng nhập bị chặn ở đây. Không đọc dữ liệu nào.
	"""
	frappe.throw(frappe._("You do not have permission to access this resource."), frappe.PermissionError)

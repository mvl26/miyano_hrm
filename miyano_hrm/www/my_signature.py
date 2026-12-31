# Copyright (c) 2026, Miyano Việt Nam.
"""Trang `/my-signature`: vẽ chữ ký trên điện thoại. Phần lưu ở `miyano_hrm.miyano_hrm.signature_pad`."""

import frappe
from frappe import _

from miyano_hrm.miyano_hrm.signature_pad import can_draw, current_signature

no_cache = 1


def get_context(context):
	if frappe.session.user == "Guest":
		frappe.local.flags.redirect_location = "/login?redirect-to=/my-signature"
		raise frappe.Redirect
	if not can_draw():
		frappe.throw(_("Only company accounts can save a signature."), frappe.PermissionError)
	context.no_cache = 1
	context.csrf_token = frappe.sessions.get_csrf_token()
	context.full_name = frappe.db.get_value("User", frappe.session.user, "full_name")
	context.current = current_signature()
	context.lang = frappe.local.lang
	return context

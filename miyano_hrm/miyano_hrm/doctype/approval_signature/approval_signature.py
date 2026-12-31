# Copyright (c) 2026, Miyano Việt Nam.
"""Nhật ký ký: mỗi lần ký một bản ghi, kèm bản chụp ảnh chữ ký và mã băm nội dung phiếu lúc ký.

Chỉ `miyano_hrm.miyano_hrm.approval_signing` ghi được. Không role nào sửa hay xoá, kể cả Administrator qua Desk."""

import frappe
from frappe import _
from frappe.model.document import Document


class ApprovalSignature(Document):
	def validate(self):
		self.only_from_signing()

	def on_trash(self):
		self.only_from_signing()

	def only_from_signing(self):
		if not self.flags.from_signing:
			frappe.throw(_("The approval log cannot be edited by hand."), frappe.PermissionError)

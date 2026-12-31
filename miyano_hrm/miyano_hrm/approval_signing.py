# Copyright (c) 2026, Miyano Việt Nam.
"""Ghi nhận ký trên Expense Claim và lấy chữ ký cho mẫu in "Giấy đề nghị thanh toán".

- Người đề nghị ký khi chính chủ hồ sơ nhân viên lưu phiếu nháp. Người khác lập hộ thì chưa có chữ ký.
- Người duyệt ký khi bấm Submit phiếu Approved.
- Ô "Giám đốc" chỉ in chữ ký của người duyệt được IT đánh dấu `is_director` trong kho chữ ký.
- Nội dung phiếu khác lúc ký (mã băm lệch) thì không in chữ ký đó. Huỷ hay xoá phiếu thì thu hồi.
- Thiếu ảnh không chặn ai: ô ký để trống, ký tay.

Người ký luôn là tài khoản đang đăng nhập; Administrator và phiên giả danh (impersonate) không tạo chữ ký.

Spec `docs/superpowers/specs/2026-12-30-de-nghi-thanh-toan-design.md` mục 5."""

import hashlib
import json

import frappe
from frappe import _
from frappe.utils import cstr, flt, get_datetime, getdate, now_datetime

from miyano_hrm.miyano_hrm.doctype.user_signature.user_signature import active_signature

LOG = "Approval Signature"
REQUESTER, APPROVER = "Requester", "Approver"


def content_hash(doc) -> str:
	"""Mã băm của những gì người ký nhìn thấy trên phiếu."""
	content = {
		"employee": doc.employee,
		"company": doc.company,
		"currency": doc.currency,
		"posting_date": cstr(getdate(doc.posting_date)),
		"remark": cstr(doc.remark),
		"rows": [
			[
				cstr(row.expense_type),
				cstr(row.expense_date and getdate(row.expense_date)),
				cstr(row.description),
				money(row.sanctioned_amount),
				cstr(row.custom_invoice_number),
				cstr(row.custom_note),
			]
			for row in doc.expenses
		],
		"taxes": money(doc.total_taxes_and_charges),
		"advance": money(doc.total_advance_amount),
		"total": money(doc.grand_total),
	}
	return hashlib.sha256(json.dumps(content, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def money(value) -> str:
	return f"{flt(value):.2f}"


def can_sign() -> bool:
	return frappe.session.user not in ("Administrator", "Guest") and not (frappe.session.data or {}).get(
		"impersonated_by"
	)


def sign_as_requester(doc, method=None):
	"""`on_update`: chủ hồ sơ lưu phiếu nháp của mình."""
	if doc.docstatus != 0 or not can_sign():
		return
	if frappe.db.get_value("Employee", doc.employee, "user_id") == frappe.session.user:
		sign(doc, REQUESTER)


def sign_as_approver(doc, method=None):
	"""`on_submit`: người bấm duyệt."""
	if doc.approval_status != "Approved":
		return
	if can_sign():
		sign(doc, APPROVER)
	# ảnh của người đề nghị có thể được IT kiểm sau lúc họ gửi phiếu: chốt bản chụp ở lần duyệt
	for row in valid_signatures(doc.name):
		if row.role == REQUESTER and not row.signature_image and row.content_hash == content_hash(doc):
			if signature := active_signature(row.user):
				save_log(row.name, signature_image=signature["image"])


def revoke_on_cancel(doc, method=None):
	revoke(doc.name, _("Document cancelled"))


def revoke_on_trash(doc, method=None):
	# số chứng từ có thể được cấp lại cho phiếu khác
	revoke(doc.name, _("Document deleted"))


def sign(doc, role: str):
	digest = content_hash(doc)
	signature = active_signature(frappe.session.user) or {}
	for row in valid_signatures(doc.name):
		if row.role != role:
			continue
		if (row.user, row.content_hash) == (frappe.session.user, digest) and (
			row.signature_image or not signature
		):
			return
		save_log(row.name, status="Revoked", revoked_on=now_datetime(), revoked_reason=_("Signed again"))
	log = frappe.get_doc(
		{
			"doctype": LOG,
			"reference_doctype": doc.doctype,
			"reference_name": doc.name,
			"role": role,
			"user": frappe.session.user,
			"full_name": frappe.db.get_value("User", frappe.session.user, "full_name"),
			"is_director": signature.get("is_director") or 0,
			"signed_on": now_datetime(),
			"status": "Valid",
			"content_hash": digest,
			"signature_image": signature.get("image"),
		}
	)
	log.flags.from_signing = True
	log.insert(ignore_permissions=True)


def valid_signatures(claim: str) -> list:
	return frappe.get_all(
		LOG,
		filters={"reference_doctype": "Expense Claim", "reference_name": claim, "status": "Valid"},
		fields=[
			"name",
			"role",
			"user",
			"full_name",
			"is_director",
			"signed_on",
			"content_hash",
			"signature_image",
		],
		order_by="signed_on desc, creation desc",
	)


def revoke(claim: str, reason: str):
	for row in valid_signatures(claim):
		save_log(row.name, status="Revoked", revoked_on=now_datetime(), revoked_reason=reason)


def save_log(name: str, **values):
	log = frappe.get_doc(LOG, name)
	log.flags.from_signing = True
	log.update(values)
	log.save(ignore_permissions=True)


def payment_request_signatures(doc) -> dict:
	"""Chữ ký cho mẫu in: `{"requester": ..., "director": ...}`, mỗi ô `{image, full_name, signed_on}` hoặc `None`.

	Mẫu in có thể nhận một `doc` do trình duyệt gửi lên, nên trạng thái và quyền đọc theo bản ghi trong DB, còn nội
	dung đang in phải khớp mã băm lúc ký."""
	empty = {"requester": None, "director": None}
	if not doc.name or not frappe.db.exists("Expense Claim", doc.name):
		return empty
	saved = frappe.get_doc("Expense Claim", doc.name)
	if saved.docstatus != 1 or saved.approval_status != "Approved" or not saved.has_permission("read"):
		return empty
	printed_as_saved = all(
		doc.get(field) == saved.get(field) for field in ("employee_name", "department", "docstatus")
	)
	if not printed_as_saved:
		return empty
	digest, found = content_hash(doc), dict(empty)
	for row in valid_signatures(doc.name):
		box = "requester" if row.role == REQUESTER else "director" if row.is_director else None
		if box and not found[box] and row.content_hash == digest and row.signature_image:
			found[box] = frappe._dict(
				image=row.signature_image,
				full_name=row.full_name,
				signed_on=get_datetime(row.signed_on).strftime("%H:%M %d/%m/%Y"),
			)
	return found

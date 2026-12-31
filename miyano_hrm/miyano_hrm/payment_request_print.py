# Copyright (c) 2026, Miyano Việt Nam.
"""Hàm Jinja của mẫu in "Giấy đề nghị thanh toán" (Expense Claim).

Spec `docs/superpowers/specs/2026-12-30-de-nghi-thanh-toan-design.md` mục 4."""

import base64
import io

import frappe
from frappe.utils import get_url_to_form, money_in_words

from miyano_hrm.miyano_hrm.vnd_words import read_vnd


def vnd_in_words(amount: float | None) -> str:
	"""Số tiền bằng chữ theo ngôn ngữ đang in. `money_in_words` của Frappe viết hoa từng từ và chèn mã tiền tệ nên
	không dùng cho bản tiếng Việt."""
	if frappe.local.lang == "vi":
		return read_vnd(amount)
	return money_in_words(amount or 0, "VND")


def payment_request_qr(doc) -> str:
	"""Mã QR mở chứng từ trên ERP, dạng data URI để bộ xuất PDF không phải tải ảnh. Người quét vẫn phải đăng nhập."""
	from pyqrcode import create

	picture = io.BytesIO()
	create(get_url_to_form(doc.doctype, doc.name)).svg(picture, scale=4, quiet_zone=1)
	return "data:image/svg+xml;base64," + base64.b64encode(picture.getvalue()).decode()

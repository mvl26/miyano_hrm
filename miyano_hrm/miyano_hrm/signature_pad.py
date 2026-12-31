# Copyright (c) 2026, Miyano Việt Nam.
"""Chữ ký vẽ bằng ngón tay (trong Desk hoặc ở trang `/my-signature`), lưu vào kho `User Signature` của chính người đang đăng nhập.

Đi cùng luật với ảnh tải lên: bản ghi về Pending, System Manager khác kiểm rồi mới được in.

Spec `docs/superpowers/specs/2026-12-30-de-nghi-thanh-toan-design.md` mục 5.4."""

import base64
import binascii
import io

import frappe
from frappe import _

from miyano_hrm.miyano_hrm.doctype.user_signature.user_signature import MAX_PIXELS

PREFIX = "data:image/png;base64,"
# nét vẽ gửi từ màn hình ký; ảnh chụp tải lên có giới hạn riêng
MAX_DRAWING_BYTES = 500 * 1024
MARGIN = 12
# nét ký thật rộng hơn nhiều; nhỏ hơn cỡ này là chạm nhầm
MIN_WIDTH, MIN_HEIGHT = 60, 15


def can_draw(user: str | None = None) -> bool:
	"""Người của công ty: tài khoản Desk, hoặc tài khoản gắn hồ sơ nhân viên đang làm. Khách và cổng ngoài thì không."""
	user = user or frappe.session.user
	if user == "Guest":
		return False
	return frappe.db.get_value("User", user, "user_type") == "System User" or bool(
		frappe.db.exists("Employee", {"user_id": user, "status": "Active"})
	)


def current_signature() -> dict:
	"""Chữ ký đang có của người đăng nhập, để trang vẽ hiện lại."""
	row = frappe.db.get_value(
		"User Signature", {"user": frappe.session.user}, ["status", "signature_image"], as_dict=True
	)
	return row or frappe._dict(status=None, signature_image=None)


@frappe.whitelist(methods=["POST"])
def save_drawn_signature(image: str) -> dict:
	"""Lưu nét vẽ (PNG nền trong, dạng data URI) làm chữ ký của người đang đăng nhập."""
	if not can_draw():
		frappe.throw(_("Only company accounts can save a signature."), frappe.PermissionError)
	content = trim_drawing(decode(image))
	user = frappe.session.user
	name = frappe.db.get_value("User Signature", {"user": user})
	file = frappe.get_doc(
		{
			"doctype": "File",
			"file_name": f"signature-{frappe.generate_hash(length=10)}.png",
			"content": content,
			"is_private": 1,
		}
	).insert(ignore_permissions=True)
	doc = frappe.get_doc("User Signature", name) if name else frappe.new_doc("User Signature")
	doc.update({"user": user, "signature_image": file.file_url})
	# chỉ ghi được bản ghi của chính mình; tài khoản không có role Employee (chưa gắn hồ sơ) vẫn phải vẽ được
	doc.save(ignore_permissions=True)
	return {"status": doc.status}


def decode(image: str) -> bytes:
	if (
		not isinstance(image, str)
		or not image.startswith(PREFIX)
		or len(image) > MAX_DRAWING_BYTES * 4 // 3 + 100
	):
		frappe.throw(_("The drawing could not be read. Please draw again."))
	try:
		return base64.b64decode(image[len(PREFIX) :], validate=True)
	except binascii.Error:
		frappe.throw(_("The drawing could not be read. Please draw again."))


def trim_drawing(content: bytes) -> bytes:
	"""Cắt sát nét vẽ, chừa lề nhỏ, để chữ ký lấp đầy ô ký dù vẽ ở góc nào của màn hình."""
	from PIL import Image

	try:
		with Image.open(io.BytesIO(content), formats=("PNG",)) as opened:
			if opened.width * opened.height > MAX_PIXELS:
				raise ValueError("too many pixels")
			picture = opened.convert("RGBA")
	except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
		frappe.throw(_("The drawing could not be read. Please draw again."))
	box = picture.getchannel("A").getbbox()
	if not box or box[2] - box[0] < MIN_WIDTH or box[3] - box[1] < MIN_HEIGHT:
		frappe.throw(_("The signature is empty or too small. Please draw again."))
	left, top, right, bottom = box
	# khung ký luôn chừa lề quanh nét; nét chạm mép ảnh là chữ ký bị cắt cụt
	if left == 0 or top == 0 or right == picture.width or bottom == picture.height:
		frappe.throw(_("The signature goes outside the frame. Clear it and draw again."))
	picture = picture.crop(
		(
			max(left - MARGIN, 0),
			max(top - MARGIN, 0),
			min(right + MARGIN, picture.width),
			min(bottom + MARGIN, picture.height),
		)
	)
	buffer = io.BytesIO()
	picture.save(buffer, format="PNG", optimize=True)
	return buffer.getvalue()

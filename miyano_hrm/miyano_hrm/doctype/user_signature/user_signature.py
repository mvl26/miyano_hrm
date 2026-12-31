# Copyright (c) 2026, Miyano Việt Nam.
"""Kho chữ ký: mỗi tài khoản một ảnh chữ ký, IT kiểm rồi mới được in.

Người dùng tự tải ảnh của mình, kho chỉ giữ nét ký trong ảnh (`signature_ink`); đổi ảnh thì về Pending. Không ai tự kiểm ảnh của chính mình. Chỉ chủ tài khoản và
System Manager xem được bản ghi và file ảnh (file riêng tư, quyền theo bản ghi này).

Spec `docs/superpowers/specs/2026-12-30-de-nghi-thanh-toan-design.md` mục 5.1."""

import base64
import io

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime

from miyano_hrm.miyano_hrm.signature_ink import extract_ink

# ảnh chụp thẳng từ điện thoại, chưa nén; kho chỉ giữ lại nét ký nên ảnh lưu để in vẫn nhỏ
MAX_BYTES = 10 * 1024 * 1024
MAX_PIXELS = 25_000_000
# đủ nét cho ô ký khoảng 6 x 2 cm ở 250 dpi; bản chụp lưu trong nhật ký ký nên phải nhỏ
SNAPSHOT_SIZE = (600, 240)
VERIFIER_ROLE = "System Manager"


class UserSignature(Document):
	def validate(self):
		before = self.get_doc_before_save()
		if not is_verifier() and self.user != frappe.session.user:
			frappe.throw(_("You can only manage your own signature."), frappe.PermissionError)
		if not before or before.signature_image != self.signature_image:
			self.check_image()
			self.status = "Pending"
		self.check_verification(before)

	def check_image(self):
		file = self.signature_file()
		if not file.is_private:
			file.is_private = 1
			file.save(ignore_permissions=True)
			self.signature_image = file.file_url
		content = file.get_content()
		if isinstance(content, str) or len(content) > MAX_BYTES:
			frappe.throw(_("The signature must be a PNG or JPG image of at most 10 MB."))
		self.keep_only_the_ink(file, content)

	def keep_only_the_ink(self, original, content: bytes):
		"""Thay ảnh chụp giấy bằng ảnh nền trong chỉ có nét ký.

		Ảnh gốc vẫn đính kèm bản ghi (riêng tư) để IT đối chiếu khi kiểm."""
		picture = open_image(content)
		ink = extract_ink(picture)
		if ink is None:
			frappe.throw(
				_("No signature was found in the image. Sign with a dark pen on white paper and try again.")
			)
		if ink.size == picture.size and ink.tobytes() == picture.tobytes():
			return  # nét vẽ trên màn hình: đã sạch và cắt sát
		original.db_set({"attached_to_doctype": self.doctype, "attached_to_name": self.name})
		buffer = io.BytesIO()
		ink.save(buffer, format="PNG", optimize=True)
		cleaned = frappe.get_doc(
			{
				"doctype": "File",
				"file_name": f"signature-{frappe.generate_hash(length=10)}.png",
				"content": buffer.getvalue(),
				"is_private": 1,
			}
		).insert(ignore_permissions=True)
		self.signature_image = cleaned.file_url

	def signature_file(self):
		"""File của ảnh: do chính người đang lưu tải lên hoặc đã gắn vào bản ghi này.

		Không kiểm thì gõ đường dẫn file riêng tư của người khác vào ô ảnh là lấy được nội dung file đó."""
		for row in frappe.get_all(
			"File",
			filters={"file_url": self.signature_image or ""},
			fields=["name", "owner", "attached_to_doctype", "attached_to_name"],
		):
			attached_here = (row.attached_to_doctype, row.attached_to_name) == (self.doctype, self.name)
			if attached_here or row.owner == frappe.session.user:
				return frappe.get_doc("File", row.name)
		frappe.throw(_("Upload the signature image from this form."))

	def check_verification(self, before):
		was_active = bool(before) and before.status == "Active"
		was_director = bool(before) and bool(before.is_director)
		activating = self.status == "Active" and not was_active
		if activating or bool(self.is_director) != was_director:
			if not is_verifier() or (
				self.user == frappe.session.user and frappe.session.user != "Administrator"
			):
				frappe.throw(_("Another System Manager must verify this signature."), frappe.PermissionError)
		if activating:
			self.verified_by, self.verified_on = frappe.session.user, now_datetime()
		elif self.status == "Active":
			self.verified_by, self.verified_on = before.verified_by, before.verified_on
		else:
			self.verified_by = self.verified_on = None


def is_verifier(user: str | None = None) -> bool:
	user = user or frappe.session.user
	return user == "Administrator" or VERIFIER_ROLE in frappe.get_roles(user)


def has_permission(doc, ptype=None, user=None, **kwargs) -> bool:
	user = user or frappe.session.user
	return is_verifier(user) or not doc.user or doc.user == user


def get_permission_query_conditions(user=None) -> str:
	user = user or frappe.session.user
	return "" if is_verifier(user) else f"`tabUser Signature`.`user` = {frappe.db.escape(user)}"


def open_image(content: bytes):
	"""Ảnh RGBA đã xoay đúng chiều. Không phải PNG hoặc JPG thì báo lỗi."""
	from PIL import Image, ImageOps

	try:
		with Image.open(io.BytesIO(content), formats=("PNG", "JPEG")) as image:
			# JPG 48 MP trở lên: giải mã luôn ở cỡ nhỏ hơn cho nhẹ máy; ảnh nhỏ thì lệnh này không đổi gì
			image.draft("RGB", (3000, 3000))
			if image.width * image.height > MAX_PIXELS:
				raise ValueError("too many pixels")
			return ImageOps.exif_transpose(image).convert("RGBA")
	except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
		frappe.throw(_("The signature must be a PNG or JPG image of at most 10 MB."))


def snapshot(content: bytes) -> str:
	"""Ảnh chữ ký thu nhỏ, mã hoá lại thành PNG, dạng data URI."""
	picture = open_image(content)
	picture.thumbnail(SNAPSHOT_SIZE)
	buffer = io.BytesIO()
	picture.save(buffer, format="PNG", optimize=True)
	return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()


def active_signature(user: str) -> dict | None:
	"""Ảnh đã kiểm của tài khoản lúc này: `{"image", "is_director"}`; chưa có hay chưa kiểm thì `None`."""
	name = frappe.db.get_value("User Signature", {"user": user, "status": "Active"})
	if not name:
		return None
	doc = frappe.get_doc("User Signature", name)
	try:
		image = snapshot(doc.signature_file().get_content())
	except Exception:
		# file ảnh mất hay hỏng không được chặn việc lưu và duyệt phiếu: ô ký để trống, ký tay
		frappe.clear_last_message()
		doc.log_error("Không đọc được ảnh chữ ký")
		return None
	return {"image": image, "is_director": doc.is_director}

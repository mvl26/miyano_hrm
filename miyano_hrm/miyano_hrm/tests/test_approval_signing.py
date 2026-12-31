# Copyright (c) 2026, Miyano Việt Nam.
"""Chữ ký theo tài khoản trên Expense Claim: kho chữ ký, nhật ký ký, ô ký của "Giấy đề nghị thanh toán".

Spec `docs/superpowers/specs/2026-12-30-de-nghi-thanh-toan-design.md` mục 5."""

import base64
import io
import re

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.translate import print_language
from PIL import Image, ImageDraw

from miyano_hrm.miyano_hrm import approval_signing, signature_pad
from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.vn_test_utils import default_company

test_ignore = ["Company", "Department", "Employee", "User", "Expense Claim"]

PRINT_FORMAT = "Giấy đề nghị thanh toán"
REQUESTER, DIRECTOR, MANAGER, VERIFIER, STRANGER = (
	f"mi-ky-{name}@example.com" for name in ("denghi", "giamdoc", "truongphong", "it", "nguoila")
)


def picture(color="blue", size=(400, 160), fmt="PNG") -> bytes:
	"""Nét ký trên giấy trắng."""
	image = Image.new("RGB", size, "white")
	ImageDraw.Draw(image).line([(100, 120), (160, 40), (220, 120), (300, 60)], fill=color, width=6)
	return encode(image, fmt)


def encode(image, fmt="PNG") -> bytes:
	buffer = io.BytesIO()
	image.save(buffer, format=fmt)
	return buffer.getvalue()


def photo(ink=(70, 75, 130)) -> Image.Image:
	"""Ảnh chụp tờ giấy: nền xám ngả vàng, sáng tối không đều, một góc bóng tay, một đường kẻ sát mép."""
	paper = Image.linear_gradient("L").rotate(90).resize((1000, 400)).point(lambda v: 150 + v * 60 // 255)
	image = Image.merge("RGB", (paper, paper.point(lambda v: v - 5), paper.point(lambda v: v - 20)))
	draw = ImageDraw.Draw(image)
	draw.rectangle((0, 0, 40, 90), fill=(60, 50, 45))
	draw.line([(0, 392), (999, 388)], fill=(150, 90, 80), width=2)
	if ink:
		draw.line([(420, 200), (480, 80), (540, 210), (680, 90)], fill=ink, width=5)
	return image


class SigningCase(PerTestRollback, FrappeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		frappe.set_user("Administrator")
		for user in (REQUESTER, DIRECTOR, MANAGER, STRANGER, VERIFIER):
			if not frappe.db.exists("User", user):
				frappe.get_doc(
					{"doctype": "User", "email": user, "first_name": "MI", "send_welcome_email": 0}
				).insert(ignore_permissions=True)
			# ERPNext gỡ role Employee của tài khoản không gắn hồ sơ nhân viên
			employee = cls.make_employee(user)
			roles = ["Employee", "Expense Approver"] + (["System Manager"] if user == VERIFIER else [])
			frappe.get_doc("User", user).add_roles(*roles)
			if user == REQUESTER:
				cls.employee = employee

	@staticmethod
	def make_employee(user) -> str:
		names = {REQUESTER: "MI Người đề nghị", DIRECTOR: "MI Giám đốc"}
		doc = frappe.get_doc(
			{
				"doctype": "Employee",
				"first_name": names.get(user, "MI Nhân viên"),
				"company": default_company(),
				"gender": "Male",
				"date_of_birth": "1990-01-01",
				"date_of_joining": "2024-01-01",
				"status": "Active",
				"user_id": user,
			}
		)
		doc.flags.ignore_mandatory = True
		return doc.insert(ignore_permissions=True).name

	def setUp(self):
		frappe.set_user("Administrator")
		self.addCleanup(frappe.set_user, "Administrator")
		self.files = []
		self.addCleanup(self.remove_files)

	def remove_files(self):
		"""Rollback không xoá file trên đĩa."""
		import os

		for path in self.files:
			if os.path.exists(path):
				os.remove(path)

	def upload(self, user, content=None, private=1, name=None) -> str:
		frappe.set_user(user)
		file = frappe.get_doc(
			{
				"doctype": "File",
				"file_name": name or f"mi-{frappe.generate_hash(length=8)}.png",
				"content": content or picture(),
				"is_private": private,
			}
		).insert(ignore_permissions=True)
		self.files.append(file.get_full_path())
		return file.file_url

	def track(self, doc):
		"""Ảnh nét ký do kho tạo ra cũng phải xoá sau test."""
		file = frappe.get_last_doc("File", {"file_url": doc.signature_image})
		self.files.append(file.get_full_path())
		return file

	def signature(self, user, *, active=True, director=False, content=None):
		url = self.upload(user, content)
		doc = frappe.get_doc({"doctype": "User Signature", "user": user, "signature_image": url}).insert()
		self.track(doc)
		if active:
			frappe.set_user(VERIFIER)
			doc = frappe.get_doc("User Signature", user)
			doc.update({"status": "Active", "is_director": int(director)}).save()
		frappe.set_user("Administrator")
		return doc

	def claim(self, **values):
		"""Phiếu nháp ghi thẳng vào DB: không cần tài khoản kế toán của site."""
		doc = frappe.get_doc(
			{
				"doctype": "Expense Claim",
				"employee": self.employee,
				"employee_name": "MI Người đề nghị",
				"company": default_company(),
				"posting_date": "2026-12-28",
				"currency": "VND",
				"remark": "Mua máy in",
				"approval_status": "Draft",
				"total_sanctioned_amount": 850000,
				"total_taxes_and_charges": 0,
				"total_advance_amount": 0,
				"grand_total": 850000,
				"expenses": [
					{
						"expense_type": "MI",
						"expense_date": "2026-12-21",
						"description": "Máy in",
						"amount": 850000,
						"sanctioned_amount": 850000,
					}
				],
				**values,
			}
		)
		doc.name = "MI-KY-" + frappe.generate_hash(length=8)
		doc.db_insert()
		for idx, row in enumerate(doc.expenses, 1):
			row.update({"parent": doc.name, "parenttype": doc.doctype, "parentfield": "expenses", "idx": idx})
			row.name = frappe.generate_hash(length=10)
			row.db_insert()
		return frappe.get_doc("Expense Claim", doc.name)

	def save_as(self, user, doc):
		frappe.set_user(user)
		approval_signing.sign_as_requester(doc)
		frappe.set_user("Administrator")

	def approve_as(self, user, doc, status="Approved"):
		doc.db_set({"docstatus": 1, "approval_status": status})
		frappe.set_user(user)
		approval_signing.sign_as_approver(doc)
		frappe.set_user("Administrator")

	def boxes(self, doc):
		found = approval_signing.payment_request_signatures(doc)
		return bool(found["requester"]), bool(found["director"])

	def logs(self, doc):
		return frappe.get_all(
			"Approval Signature",
			filters={"reference_name": doc.name},
			fields=["role", "user", "status", "revoked_reason"],
			order_by="creation",
		)


class TestUserSignature(SigningCase):
	def test_new_image_waits_for_another_person(self):
		doc = self.signature(REQUESTER, active=False)
		self.assertEqual((doc.status, doc.verified_by), ("Pending", None))
		self.assertIsNone(approval_signing.active_signature(REQUESTER))
		frappe.set_user(VERIFIER)
		doc = frappe.get_doc("User Signature", REQUESTER)
		doc.update({"status": "Active"}).save()
		self.assertEqual(doc.verified_by, VERIFIER)
		self.assertTrue(approval_signing.active_signature(REQUESTER)["image"].startswith("data:image/png"))

	def test_user_cannot_verify_or_promote_own_signature(self):
		self.signature(REQUESTER, active=False)
		frappe.set_user(REQUESTER)
		doc = frappe.get_doc("User Signature", REQUESTER)
		doc.update({"status": "Active", "is_director": 1, "verified_by": VERIFIER})
		doc.save()
		doc.reload()
		self.assertEqual((doc.status, doc.is_director, doc.verified_by), ("Pending", 0, None))

	def test_verifier_cannot_verify_own_signature(self):
		self.signature(VERIFIER, active=False)
		frappe.set_user(VERIFIER)
		doc = frappe.get_doc("User Signature", VERIFIER)
		for change in ({"status": "Active"}, {"is_director": 1}):
			with self.subTest(**change), self.assertRaises(frappe.PermissionError):
				frappe.get_doc("User Signature", VERIFIER).update(change).save()
		self.assertEqual(doc.status, "Pending")

	def test_changed_image_must_be_verified_again(self):
		self.signature(DIRECTOR, director=True)
		url = self.upload(DIRECTOR, picture("red"))
		doc = frappe.get_doc("User Signature", DIRECTOR)
		doc.update({"signature_image": url}).save()
		self.track(doc)
		self.assertEqual((doc.status, doc.verified_by, doc.is_director), ("Pending", None, 1))

	def test_one_user_cannot_act_for_another(self):
		url = self.upload(STRANGER)
		with self.assertRaises(frappe.PermissionError):
			frappe.get_doc({"doctype": "User Signature", "user": DIRECTOR, "signature_image": url}).insert()

	def test_image_of_another_person_cannot_be_borrowed(self):
		url = self.signature(DIRECTOR).signature_image
		frappe.set_user(STRANGER)
		with self.assertRaises(frappe.ValidationError):
			frappe.get_doc({"doctype": "User Signature", "signature_image": url, "user": STRANGER}).insert()

	def test_only_the_owner_and_the_verifier_can_see(self):
		doc = self.signature(DIRECTOR)
		file = frappe.get_last_doc("File", {"file_url": doc.signature_image})
		for user, visible in ((DIRECTOR, True), (VERIFIER, True), (STRANGER, False)):
			with self.subTest(user=user):
				frappe.set_user(user)
				self.assertEqual(bool(frappe.has_permission("User Signature", "read", doc.name)), visible)
				self.assertEqual(bool(file.has_permission("read")), visible)
				self.assertEqual(doc.name in frappe.get_list("User Signature", pluck="name"), visible)

	def test_public_upload_becomes_private(self):
		url = self.upload(REQUESTER, private=0)
		doc = frappe.get_doc(
			{"doctype": "User Signature", "user": REQUESTER, "signature_image": url}
		).insert()
		self.track(doc)
		self.assertTrue(doc.signature_image.startswith("/private/files/"))
		attached = frappe.get_all(
			"File",
			{"attached_to_doctype": doc.doctype, "attached_to_name": doc.name},
			["file_url", "is_private"],
		)
		# ảnh gốc cũng thành riêng tư, và còn đính kèm để IT đối chiếu
		self.assertEqual({row.is_private for row in attached}, {1})
		self.assertEqual(len({row.file_url for row in attached}), 2)

	def test_only_the_ink_of_a_photo_is_kept(self):
		for fmt in ("PNG", "JPEG"):
			with self.subTest(fmt):
				file = self.track(self.signature(REQUESTER, active=False, content=encode(photo(), fmt)))
				with Image.open(file.get_full_path()) as image:
					self.assertEqual((image.format, image.mode), ("PNG", "RGBA"))
					# cắt sát nét 260 x 130, không còn góc bóng tay và đường kẻ
					self.assertLess(image.width, 310)
					self.assertLess(image.height, 180)
					corners = [(0, 0), (image.width - 1, 0), (0, image.height - 1)]
					self.assertEqual([image.getpixel(point)[3] for point in corners], [0, 0, 0])
					alpha = image.getchannel("A")
					self.assertEqual(alpha.getextrema()[1], 255)
					red, _green, blue, _alpha = image.getpixel((0, 0))
					self.assertGreater(blue, red)
				frappe.set_user("Administrator")
				frappe.delete_doc("User Signature", REQUESTER, force=True)

	def test_photo_straight_from_a_phone(self):
		"""Ảnh 12 MP có vân giấy, vài MB: nhận được, và ảnh nét ký lưu lại vẫn nhỏ."""
		size = (4000, 3000)
		grain = Image.merge("RGB", [Image.effect_noise(size, 25)] * 3)
		content = encode(Image.blend(photo().resize(size), grain, 0.12), "JPEG")
		self.assertGreater(len(content), 600 * 1024)
		file = self.track(self.signature(REQUESTER, active=False, content=content))
		self.assertLess(len(file.get_content()), 200 * 1024)
		with Image.open(file.get_full_path()) as image:
			self.assertLess(image.width, 520)

	def test_photo_without_a_signature_is_refused(self):
		url = self.upload(REQUESTER, encode(photo(ink=None)))
		with self.assertRaisesRegex(frappe.ValidationError, "No signature|Không thấy chữ ký"):
			frappe.get_doc({"doctype": "User Signature", "user": REQUESTER, "signature_image": url}).insert()

	def test_bad_files_are_refused(self):
		import os

		for label, content in (
			("không phải ảnh", b"<svg onload=alert(1)>"),
			("quá 10 MB", picture() + os.urandom(10 * 1024 * 1024)),
			("GIF", picture(fmt="GIF")),
		):
			with self.subTest(label), self.assertRaises(frappe.ValidationError):
				url = self.upload(REQUESTER, content, name=f"mi-{frappe.generate_hash(length=8)}.txt")
				frappe.get_doc(
					{"doctype": "User Signature", "user": REQUESTER, "signature_image": url}
				).insert()


def drawing(box=(500, 200, 800, 320), size=(1200, 700)) -> str:
	"""Nét vẽ trên nền trong, như trang `/my-signature` gửi lên. `box=None` là khung trống."""
	image = Image.new("RGBA", size, (0, 0, 0, 0))
	if box:
		ImageDraw.Draw(image).line([box[:2], box[2:]], fill=(20, 40, 110, 255), width=8)
	buffer = io.BytesIO()
	image.save(buffer, format="PNG")
	return signature_pad.PREFIX + base64.b64encode(buffer.getvalue()).decode()


class TestSignaturePad(SigningCase):
	def draw_as(self, user, image=None):
		frappe.set_user(user)
		result = signature_pad.save_drawn_signature(image or drawing())
		url = frappe.db.get_value("User Signature", {"user": user}, "signature_image")
		self.files.append(frappe.get_last_doc("File", {"file_url": url}).get_full_path())
		return result

	def test_drawing_goes_to_the_store_and_onto_the_claim(self):
		for user, director in ((REQUESTER, 0), (DIRECTOR, 1)):
			self.assertEqual(self.draw_as(user), {"status": "Pending"})
			frappe.set_user(VERIFIER)
			frappe.get_doc("User Signature", user).update(
				{"status": "Active", "is_director": director}
			).save()
		frappe.set_user("Administrator")
		doc = self.claim()
		self.save_as(REQUESTER, doc)
		self.approve_as(DIRECTOR, doc)
		self.assertEqual(self.boxes(doc), (True, True))

	def test_drawing_is_trimmed_and_private(self):
		self.draw_as(REQUESTER)
		url = frappe.db.get_value("User Signature", {"user": REQUESTER}, "signature_image")
		self.assertTrue(url.startswith("/private/files/"))
		with Image.open(frappe.get_last_doc("File", {"file_url": url}).get_full_path()) as image:
			self.assertLess(image.width, 360)
			self.assertLess(image.height, 180)
		# nét vẽ đã sạch: kho không xử lý lại, không sinh thêm file
		attached = {"attached_to_doctype": "User Signature", "attached_to_name": REQUESTER}
		self.assertEqual(frappe.db.count("File", attached), 1)

	def test_redrawing_must_be_verified_again(self):
		self.signature(DIRECTOR, director=True)
		self.assertEqual(self.draw_as(DIRECTOR), {"status": "Pending"})
		self.assertIsNone(approval_signing.active_signature(DIRECTOR))
		self.assertEqual(frappe.db.count("User Signature", {"user": DIRECTOR}), 1)

	def test_account_without_employee_role_can_draw(self):
		frappe.set_user("Administrator")
		frappe.db.delete("Has Role", {"parent": MANAGER, "role": "Employee"})
		frappe.clear_cache(user=MANAGER)
		self.assertEqual(self.draw_as(MANAGER), {"status": "Pending"})

	def test_bad_drawings_are_refused(self):
		frappe.set_user(REQUESTER)
		for label, image in (
			("trống", drawing(None)),
			("chạm nhầm", drawing((10, 10, 14, 12))),
			("ra ngoài khung", drawing((900, 300, 1300, 420))),
			("không phải PNG", signature_pad.PREFIX + base64.b64encode(b"<svg/>").decode()),
			("đường dẫn", "/private/files/khac.png"),
			("base64 hỏng", signature_pad.PREFIX + "%%%"),
			("quá lớn", signature_pad.PREFIX + "A" * 800_000),
		):
			with self.subTest(label), self.assertRaises(frappe.ValidationError):
				signature_pad.save_drawn_signature(image)
		self.assertFalse(frappe.db.exists("User Signature", {"user": REQUESTER}))

	def test_guest_and_outside_accounts_are_refused(self):
		frappe.set_user("Administrator")
		frappe.db.set_value("User", STRANGER, "user_type", "Website User")
		frappe.db.set_value("Employee", {"user_id": STRANGER}, "status", "Left")
		for user in ("Guest", STRANGER):
			with self.subTest(user=user), self.assertRaises(frappe.PermissionError):
				frappe.set_user(user)
				signature_pad.save_drawn_signature(drawing())


class TestApprovalSigning(SigningCase):
	def signed_claim(self):
		self.signature(REQUESTER)
		self.signature(DIRECTOR, director=True)
		doc = self.claim()
		self.save_as(REQUESTER, doc)
		self.approve_as(DIRECTOR, doc)
		return frappe.get_doc("Expense Claim", doc.name)

	def test_events_are_hooked(self):
		events = frappe.get_hooks("doc_events", app_name="miyano_hrm")["Expense Claim"]
		for event, method in (
			("on_update", "sign_as_requester"),
			("on_submit", "sign_as_approver"),
			("on_cancel", "revoke_on_cancel"),
			("on_trash", "revoke_on_trash"),
		):
			self.assertIn(f"miyano_hrm.miyano_hrm.approval_signing.{method}", events[event])

	def test_both_boxes_after_request_and_approval(self):
		doc = self.signed_claim()
		self.assertEqual(self.boxes(doc), (True, True))
		with print_language("vi"):
			html = frappe.get_print(doc.doctype, doc.name, print_format=PRINT_FORMAT, doc=doc)
		boxes = re.findall(r'<div class="box">(.*?)</div>\s*<b>(.*?)</b>', html, flags=re.S)
		self.assertEqual([name for _box, name in boxes], ["MI Người đề nghị", "", "MI Giám đốc"])
		# ô giữa là Kế toán: ký tay nên luôn để trống
		self.assertEqual(["data:image/png;base64," in box for box, _name in boxes], [True, False, True])
		self.assertIn("Giám đốc ký trên ERP: ", html)

	def test_nothing_before_approval_or_after_rejection(self):
		self.signature(REQUESTER)
		self.signature(DIRECTOR, director=True)
		draft = self.claim()
		self.save_as(REQUESTER, draft)
		self.assertEqual(self.boxes(draft), (False, False))
		self.approve_as(DIRECTOR, draft, status="Rejected")
		self.assertEqual(self.boxes(draft), (False, False))
		self.assertEqual([row.role for row in self.logs(draft)], ["Requester"])

	def test_approver_who_is_not_a_director_leaves_the_box_empty(self):
		self.signature(REQUESTER)
		self.signature(MANAGER)
		doc = self.claim()
		self.save_as(REQUESTER, doc)
		self.approve_as(MANAGER, doc)
		self.assertEqual(self.boxes(doc), (True, False))
		self.assertEqual([row.user for row in self.logs(doc)], [REQUESTER, MANAGER])

	def test_only_the_employee_signs_as_requester(self):
		self.signature(STRANGER)
		doc = self.claim()
		for user in (STRANGER, "Administrator"):
			self.save_as(user, doc)
		self.assertEqual(self.logs(doc), [])

	def test_administrator_and_impersonation_do_not_sign(self):
		self.signature(DIRECTOR, director=True)
		doc = self.claim()
		self.approve_as("Administrator", doc)
		frappe.set_user(DIRECTOR)
		frappe.session.data["impersonated_by"] = "Administrator"
		self.addCleanup(lambda: frappe.session.data.pop("impersonated_by", None))
		approval_signing.sign_as_approver(doc)
		frappe.session.data.pop("impersonated_by")
		self.assertEqual(self.logs(doc), [])

	def test_saving_again_without_changes_signs_once(self):
		self.signature(REQUESTER)
		doc = self.claim()
		self.save_as(REQUESTER, doc)
		self.save_as(REQUESTER, frappe.get_doc("Expense Claim", doc.name))
		self.assertEqual([row.status for row in self.logs(doc)], ["Valid"])
		doc.remark = "Mua máy in khác"
		self.save_as(REQUESTER, doc)
		self.assertEqual([row.status for row in self.logs(doc)], ["Revoked", "Valid"])

	def test_content_changed_after_signing(self):
		"""Người duyệt sửa số tiền: người đề nghị chưa ký số mới nên ô của họ trống."""
		self.signature(REQUESTER)
		self.signature(DIRECTOR, director=True)
		doc = self.claim()
		self.save_as(REQUESTER, doc)
		doc.expenses[0].db_set("sanctioned_amount", 500000)
		doc.db_set("grand_total", 500000)
		self.approve_as(DIRECTOR, doc)
		self.assertEqual(self.boxes(frappe.get_doc("Expense Claim", doc.name)), (False, True))

	def test_forged_print_data_gets_no_signature(self):
		doc = self.signed_claim()
		for change in ({"remark": "Khác"}, {"grand_total": 9}, {"employee_name": "Người khác"}):
			with self.subTest(**change):
				forged = frappe.get_doc("Expense Claim", doc.name).update(change)
				self.assertEqual(self.boxes(forged), (False, False))

	def test_reader_without_permission_gets_no_signature(self):
		doc = self.signed_claim()
		frappe.set_user("Guest")
		self.assertEqual(self.boxes(doc), (False, False))

	def test_new_image_does_not_change_old_claims(self):
		doc = self.signed_claim()
		before = approval_signing.payment_request_signatures(doc)["director"].image
		url = self.upload(DIRECTOR, picture("red"))
		self.track(frappe.get_doc("User Signature", DIRECTOR).update({"signature_image": url}).save())
		frappe.set_user("Administrator")
		self.assertEqual(approval_signing.payment_request_signatures(doc)["director"].image, before)

	def test_image_verified_between_request_and_approval(self):
		self.signature(DIRECTOR, director=True)
		doc = self.claim()
		self.save_as(REQUESTER, doc)
		self.signature(REQUESTER)
		self.approve_as(DIRECTOR, doc)
		self.assertEqual(self.boxes(doc), (True, True))

	def test_missing_signatures_do_not_block(self):
		doc = self.claim()
		self.save_as(REQUESTER, doc)
		self.approve_as(DIRECTOR, doc)
		self.assertEqual(self.boxes(doc), (False, False))
		self.assertEqual([row.role for row in self.logs(doc)], ["Requester", "Approver"])

	def test_cancel_revokes(self):
		doc = self.signed_claim()
		approval_signing.revoke_on_cancel(doc)
		self.assertEqual({row.status for row in self.logs(doc)}, {"Revoked"})
		self.assertEqual(self.boxes(doc), (False, False))

	def test_log_cannot_be_edited_by_hand(self):
		doc = self.signed_claim()
		name = frappe.db.get_value("Approval Signature", {"reference_name": doc.name})
		with self.assertRaises(frappe.PermissionError):
			frappe.get_doc("Approval Signature", name).update({"full_name": "Khác"}).save()
		with self.assertRaises(frappe.PermissionError):
			frappe.delete_doc("Approval Signature", name)

# Copyright (c) 2026, Miyano Việt Nam.
"""Email phiếu lương: phiếu nào có địa chỉ là phải ra Email Queue, và Submit không chờ PDF.

HR báo 2026-11-04: tích 10 phiếu, chỉ 6 email được tạo. Hai đường rơi không ai thấy:
- nhân viên chưa có Email ưu tiên → `email_salary_slip` chỉ `msgprint` TRONG job nền;
- một phiếu lỗi (PDF / email template) → cả job dừng, các phiếu sau không bao giờ được gửi.

HR báo 2026-12-04: Submit phiếu lương chậm, email "lúc có lúc không", ERP không tạo Email Queue.
- Người nhận chỉ đọc `prefered_email` — ô này trống khi chưa chọn "Preferred Contact Email", mà cả
  6/6 nhân viên thật đều chưa chọn (dù có email cá nhân) → không email nào được tạo.
- PDF render NGAY trong request Submit (đo trên miyano: 80-90% thời gian Submit, 0,5-2 s/phiếu) và
  job gửi được đẩy TRƯỚC commit → Submit lỗi/rollback vẫn có thể gửi phiếu.

HR quyết 2026-12-04: KHÔNG sinh PDF — nội dung phiếu nằm ngay trong thân email. Ngoại lệ duy nhất:
bật "Encrypt salary slips in emails" thì vẫn là PDF có mật khẩu và thân email không chứa số lương
(thân email không khoá được).

`tabError Log` là MyISAM — rollback KHÔNG xoá được — nên test chặn `frappe.log_error` chứ không đếm
bản ghi (bản cũ đếm bản ghi và để rác lại trên miyano mỗi lần chạy).

Chuyển từ `hrms/payroll/doctype/salary_slip/test_salary_slip_email.py` của fork `0c2e5de`. Ở `miyano_hrm` các
hàm nằm ở `miyano_hrm/overrides/salary_slip.py` (lớp `MiyanoSalarySlip`, `enqueue_email_salary_slips` thay
đường dẫn whitelisted của `hrms` qua `override_whitelisted_methods`). Thêm: `TestEmailHooks` (đường dẫn `hrms` mà
danh sách phiếu gọi trỏ tới hàm của app, chỉ nhận POST như 15.64) và `test_future_posting_date_holds_the_email`
(`send_after` của 15.64, gộp vào `deliver_email`).
"""

import email
from io import BytesIO
from unittest.mock import patch

import frappe
from erpnext.setup.doctype.employee.test_employee import make_employee
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.overrides import salary_slip as module
from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.vn_test_utils import default_company

EMAIL_FIELDS = ("prefered_email", "prefered_contact_email", "user_id", "company_email", "personal_email")


def bare_slip(employee) -> str:
	"""Phiếu tối thiểu chỉ để có tên + nhân viên (bỏ qua validate — test không tính lương)."""
	doc = frappe.get_doc(
		{
			"doctype": "Salary Slip",
			"employee": employee,
			"employee_name": frappe.db.get_value("Employee", employee, "employee_name"),
			"company": default_company(),
			"start_date": "2099-06-01",
			"end_date": "2099-06-30",
			"posting_date": "2099-06-30",
		}
	)
	doc.set_new_name()
	doc.db_insert()
	return doc.name


def employee_with_emails(user: str, **emails) -> str:
	"""Nhân viên chỉ có đúng các ô email truyền vào — mọi ô email khác để trống."""
	emp = make_employee(user, company=default_company())
	fields = dict.fromkeys(EMAIL_FIELDS)
	fields.update(emails)
	frappe.db.set_value("Employee", emp, fields)
	return emp


def queued_recipients(slip: str) -> list[str]:
	queues = frappe.get_all(
		"Email Queue", filters={"reference_doctype": "Salary Slip", "reference_name": slip}, pluck="name"
	)
	return frappe.get_all("Email Queue Recipient", filters={"parent": ["in", queues]}, pluck="recipient")


def queued_mail(slip: str) -> tuple[str, list]:
	"""(thân HTML, các phần đính kèm) của đúng email đã xếp hàng — thứ nhân viên sẽ nhận."""
	(raw,) = frappe.get_all(
		"Email Queue", filters={"reference_doctype": "Salary Slip", "reference_name": slip}, pluck="message"
	)
	mime = email.message_from_string(raw)
	html = "".join(
		p.get_payload(decode=True).decode(p.get_content_charset() or "utf-8")
		for p in mime.walk()
		if p.get_content_type() == "text/html" and p.get_content_disposition() != "attachment"
	)
	return html, [p for p in mime.walk() if p.get_content_disposition() == "attachment"]


class TestEmailSalarySlips(PerTestRollback, FrappeTestCase):
	def test_slips_without_any_email_are_reported_not_silently_dropped(self):
		ok = bare_slip(employee_with_emails("ss_mail_ok@codes.com", prefered_email="ss_mail_ok@codes.com"))
		missing_emp = employee_with_emails("ss_mail_missing@codes.com")
		missing = bare_slip(missing_emp)

		with patch.object(frappe, "enqueue") as enqueue, patch.object(frappe, "msgprint") as msgprint:
			module.enqueue_email_salary_slips([ok, missing])

		self.assertEqual(enqueue.call_args.kwargs["names"], [ok], "chỉ xếp hàng phiếu có người nhận")
		shown = " ".join(str(c.args[0]) for c in msgprint.call_args_list)
		self.assertIn(frappe.db.get_value("Employee", missing_emp, "employee_name"), shown)
		self.assertIn("1", shown)  # số phiếu đã xếp hàng

	def test_nothing_sendable_enqueues_nothing(self):
		missing = bare_slip(employee_with_emails("ss_mail_none@codes.com"))
		with patch.object(frappe, "enqueue") as enqueue, patch.object(frappe, "msgprint"):
			module.enqueue_email_salary_slips([missing])
		enqueue.assert_not_called()

	def test_list_view_counts_company_or_personal_email_as_sendable(self):
		company = bare_slip(employee_with_emails("ss_mail_co@codes.com", company_email="ss.co@codes.com"))
		personal = bare_slip(employee_with_emails("ss_mail_pe@codes.com", personal_email="ss.pe@codes.com"))

		self.assertEqual(module.split_slips_by_receiver([company, personal]), ([company, personal], []))

	def test_one_failing_slip_does_not_stop_the_rest(self):
		names = [
			bare_slip(employee_with_emails(f"ss_mail_loop{i}@codes.com", personal_email=f"loop{i}@codes.com"))
			for i in range(3)
		]
		sent = []

		def fake_deliver(self, receiver):
			if self.name == names[0]:
				raise frappe.ValidationError("PDF hỏng")
			sent.append(self.name)

		with (
			patch.object(module.MiyanoSalarySlip, "deliver_email", fake_deliver),
			patch.object(frappe, "log_error") as log_error,
			patch.object(frappe, "publish_realtime"),
		):
			module.email_salary_slips(names)

		self.assertEqual(sent, names[1:], "phiếu lỗi không chặn các phiếu sau")
		log_error.assert_called_once()
		self.assertEqual(log_error.call_args.kwargs["reference_name"], names[0], "phiếu lỗi được ghi log")


class TestSalarySlipEmailQueue(PerTestRollback, FrappeTestCase):
	"""Tiêu chí HR 2026-12-04: có địa chỉ là có Email Queue (không cần gửi thật)."""

	def test_falls_back_to_personal_email_when_preferred_is_not_chosen(self):
		slip = bare_slip(employee_with_emails("ss_mail_fb@codes.com", personal_email="ss.fb@codes.com"))

		frappe.get_doc("Salary Slip", slip).email_salary_slip()

		self.assertEqual(queued_recipients(slip), ["ss.fb@codes.com"])

	def test_preferred_email_still_wins(self):
		slip = bare_slip(
			employee_with_emails(
				"ss_mail_pref@codes.com",
				prefered_email="ss.pref@codes.com",
				personal_email="ss.other@codes.com",
			)
		)

		frappe.get_doc("Salary Slip", slip).email_salary_slip()

		self.assertEqual(queued_recipients(slip), ["ss.pref@codes.com"])

	def test_list_job_queues_an_email_for_every_slip(self):
		a = bare_slip(employee_with_emails("ss_mail_la@codes.com", prefered_email="ss.la@codes.com"))
		b = bare_slip(employee_with_emails("ss_mail_lb@codes.com", personal_email="ss.lb@codes.com"))

		module.email_salary_slips([a, b])

		self.assertEqual(queued_recipients(a), ["ss.la@codes.com"])
		self.assertEqual(queued_recipients(b), ["ss.lb@codes.com"])

	def test_submit_does_not_render_pdf_and_queues_only_after_commit(self):
		slip = bare_slip(employee_with_emails("ss_mail_fast@codes.com", personal_email="ss.fast@codes.com"))

		with patch.object(module, "enqueue") as enqueue, patch.object(frappe, "attach_print") as attach_print:
			frappe.get_doc("Salary Slip", slip).email_salary_slip()

		attach_print.assert_not_called()  # PDF thuộc về job nền, không chặn request Submit
		enqueue.assert_called_once()
		kwargs = enqueue.call_args.kwargs
		self.assertIs(enqueue.call_args.args[0], module.deliver_salary_slip_email)
		self.assertTrue(kwargs["enqueue_after_commit"], "rollback thì không được gửi")
		self.assertEqual((kwargs["salary_slip"], kwargs["receiver"]), (slip, "ss.fast@codes.com"))


class TestSalarySlipEmailContent(PerTestRollback, FrappeTestCase):
	"""HR 2026-12-04: phiếu lương nằm trong thân email, không sinh PDF."""

	def test_slip_is_in_the_email_body_and_no_pdf_is_generated(self):
		emp = employee_with_emails("ss_mail_body@codes.com", personal_email="ss.body@codes.com")
		slip = bare_slip(emp)

		with patch.object(frappe, "attach_print", wraps=frappe.attach_print) as attach_print:
			frappe.get_doc("Salary Slip", slip).email_salary_slip()

		attach_print.assert_not_called()  # không wkhtmltopdf
		html, attachments = queued_mail(slip)
		self.assertEqual(attachments, [], "không đính kèm file")
		self.assertIn(
			frappe.db.get_value("Employee", emp, "employee_name"), html, "nội dung phiếu trong thân"
		)

	def test_encrypted_setting_still_sends_a_locked_pdf_and_keeps_numbers_out_of_the_body(self):
		from pypdf import PdfReader

		frappe.db.set_single_value(
			"Payroll Settings", {"encrypt_salary_slips_in_emails": 1, "password_policy": "{name}"}
		)
		emp = employee_with_emails("ss_mail_lock@codes.com", personal_email="ss.lock@codes.com")
		slip = bare_slip(emp)

		frappe.get_doc("Salary Slip", slip).email_salary_slip()

		html, attachments = queued_mail(slip)
		self.assertEqual(len(attachments), 1)
		self.assertTrue(PdfReader(BytesIO(attachments[0].get_payload(decode=True))).is_encrypted)
		self.assertNotIn(
			frappe.db.get_value("Employee", emp, "employee_name"), html, "thân email không lộ phiếu"
		)

	def sent_by_english_user(self):
		"""Job gửi chạy theo ngôn ngữ người bấm gửi; trên site phần lớn người dùng đặt `en`."""
		from frappe.translate import clear_cache

		# mẫu in chuẩn chỉ đồng bộ từ JSON khi migrate: nạp bản đã bọc `_()` trong transaction của test
		frappe.reload_doc("miyano_payroll", "print_format", "phieu_luong_mvl", force=True)
		self.addCleanup(clear_cache)
		self.addCleanup(setattr, frappe.local, "lang", frappe.local.lang)
		frappe.local.lang = "en"
		clear_cache()

	def test_slip_in_the_body_prints_in_the_print_format_language(self):
		"""Chữ của "Phiếu lương MVL" qua `_()`, mẫu để `default_print_language = vi`: phiếu trong email in tiếng
		Việt như màn in, không theo ngôn ngữ của người gửi."""
		self.sent_by_english_user()
		slip = bare_slip(employee_with_emails("ss_mail_vi@codes.com", personal_email="ss.vi@codes.com"))

		frappe.get_doc("Salary Slip", slip).email_salary_slip()

		html, _attachments = queued_mail(slip)
		self.assertIn("PHIẾU LƯƠNG", html)
		self.assertNotIn("PAYSLIP", html)

	def test_locked_pdf_prints_in_the_print_format_language(self):
		frappe.db.set_single_value(
			"Payroll Settings", {"encrypt_salary_slips_in_emails": 1, "password_policy": "{name}"}
		)
		self.sent_by_english_user()
		slip = bare_slip(
			employee_with_emails("ss_mail_vi_pdf@codes.com", personal_email="ss.vipdf@codes.com")
		)

		with patch.object(frappe, "attach_print", wraps=frappe.attach_print) as attach_print:
			frappe.get_doc("Salary Slip", slip).email_salary_slip()

		self.assertEqual(attach_print.call_args.kwargs.get("lang"), "vi")

	def test_future_posting_date_holds_the_email(self):
		"""15.64 giữ email tới ngày hạch toán khi ngày đó ở tương lai (`send_after`); huỷ phiếu thì
		`delete_unsent_emails` của 15.64 bỏ email chưa gửi."""
		slip = bare_slip(employee_with_emails("ss_mail_later@codes.com", personal_email="ss.later@codes.com"))

		frappe.get_doc("Salary Slip", slip).email_salary_slip()

		(send_after,) = frappe.get_all(
			"Email Queue",
			filters={"reference_doctype": "Salary Slip", "reference_name": slip},
			pluck="send_after",
		)
		self.assertEqual(str(send_after)[:10], "2099-06-30")


class TestEmailHooks(FrappeTestCase):
	def test_list_view_path_points_at_the_app(self):
		path = "hrms.payroll.doctype.salary_slip.salary_slip.enqueue_email_salary_slips"
		self.assertEqual(
			frappe.get_hooks("override_whitelisted_methods").get(path),
			["miyano_hrm.overrides.salary_slip.enqueue_email_salary_slips"],
		)
		self.assertIs(
			frappe.get_attr(frappe.get_hooks("override_whitelisted_methods")[path][-1]),
			module.enqueue_email_salary_slips,
		)

	def test_bulk_email_is_post_only_like_upstream(self):
		self.assertIn(module.enqueue_email_salary_slips, frappe.whitelisted)
		self.assertEqual(
			list(frappe.allowed_http_methods_for_whitelisted_func[module.enqueue_email_salary_slips]),
			["POST"],
		)

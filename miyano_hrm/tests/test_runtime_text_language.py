# Copyright (c) 2026, Miyano Việt Nam.
"""Chữ code sinh lúc chạy hiện theo ngôn ngữ người xem (en / vi / ja).

Kiểm toán bản dịch ngày 22/12/2026 tìm ra ba loại lỗi:
- code chèn giá trị thô (trạng thái chấm công) vào câu đã dịch;
- chuỗi đưa vào `_()` bằng biến mà không đánh dấu, nên không vào `main.pot` và không có tiếng Nhật;
- câu ghép bằng f-string (`"Week" + số`), nên tiếng Nhật không đặt được số vào đúng chỗ.

Tên bản ghi (Leave Type, Salary Structure…) giữ nguyên trong câu thông báo: người dùng phải tìm đúng tên đó ở ô
Link, mà ô Link chưa hiện tên đã dịch.
"""

from unittest import mock

import frappe
from babel.messages.pofile import read_po
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.tests.vn_test_utils import use_reader_language

ATTENDANCE_REQUEST = "miyano_hrm.overrides.attendance_request"


def catalogue_msgids() -> set[str]:
	"""msgid của `locale/main.pot`, không tính ngữ cảnh."""
	with open(frappe.get_app_path("miyano_hrm", "locale", "main.pot"), "rb") as handle:
		return {message.id for message in read_po(handle) if message.id}


class TestAttendanceRequestText(FrappeTestCase):
	"""Đơn Attendance Request: bảng cảnh báo trên form và thông báo khi đơn sửa bản chấm công có sẵn."""

	def request(self):
		doc = frappe.new_doc("Attendance Request")
		doc.update(
			{
				"name": "HR-ARQ-TEST",
				"employee": "HR-EMP-TEST",
				"from_date": "2099-03-02",
				"to_date": "2099-03-05",
				"include_holidays": 0,
				"shift": None,
			}
		)
		return doc

	def test_warning_reasons_and_actions_are_translated(self):
		"""hrms hiện `__(reason)` và `__(action)`: chuỗi nào không có bản dịch thì hiện tiếng Anh."""
		req = self.request()
		cls = type(req)
		with (
			mock.patch(f"{ATTENDANCE_REQUEST}.is_working_day", side_effect=[False, True, True, True]),
			mock.patch.object(cls, "blocked_by_leave", side_effect=[True, False, False]),
			mock.patch.object(cls, "status_unchanged", side_effect=[True, False]),
			mock.patch.object(cls, "get_attendance_doc", return_value=frappe._dict(name="HR-ATT-TEST")),
		):
			warnings = req.get_attendance_warnings()
		self.assertEqual(
			[w["reason"] for w in warnings],
			["Holiday", "On Leave", "Attendance status unchanged", "Attendance already marked"],
		)
		shown = {text for w in warnings for text in (w["reason"], w["action"])}
		self.assertLessEqual(shown, catalogue_msgids())
		for lang in ("vi", "ja"):
			use_reader_language(self, lang)
			self.assertEqual(sorted(t for t in shown if frappe._(t) == t), [], lang)

	def test_status_change_names_the_statuses_in_the_reader_language(self):
		cases = (
			# (trạng thái cũ, trạng thái mới, nửa kia đang ghi), chữ của comment, chữ của thông báo
			(("Absent", "Present", None), ("Vắng mặt", "Có mặt"), ("Vắng mặt", "Có mặt")),
			(("Absent", "Half Day", None), ("Vắng mặt", "Nửa ngày", "Có mặt"), ("Vắng mặt", "Nửa ngày")),
			(("Half Day", "Half Day", "Absent"), ("Có mặt",), None),
		)
		use_reader_language(self, "vi")
		for (old, new, other_half), in_comment, in_message in cases:
			with self.subTest(old=old, new=new):
				req = self.request()
				attendance = mock.MagicMock(
					status=old, shift=None, attendance_request=None, leave_type="Nghỉ phép năm"
				)
				attendance.name = "HR-ATT-TEST"
				attendance.half_day_status = other_half
				with (
					mock.patch.object(type(req), "get_attendance_doc", return_value=attendance),
					mock.patch.object(type(req), "get_attendance_status", return_value=new),
					mock.patch("frappe.msgprint") as msgprint,
				):
					req.create_or_update_attendance("2099-03-02")
				comment = attendance.add_comment.call_args.kwargs["text"]
				for word in in_comment:
					self.assertIn(frappe.bold(word), comment)
				self.assertEqual(msgprint.called, in_message is not None)
				for word in in_message or ():
					self.assertIn(frappe.bold(word), msgprint.call_args.args[0])


class TestAttendanceCodeMessages(FrappeTestCase):
	"""Lỗi về mã công: trạng thái theo ngôn ngữ người xem, tên loại nghỉ giữ đúng tên bản ghi."""

	def test_leave_code_check_names_statuses_in_the_reader_language(self):
		from miyano_hrm.miyano_timekeeping import leave_type_code

		use_reader_language(self, "vi")
		doc = frappe._dict({"name": "Nghỉ phép năm", leave_type_code.FIELD: "X"})
		with (
			mock.patch.object(frappe.db, "get_value", return_value="Present"),
			self.assertRaises(frappe.ValidationError) as raised,
		):
			leave_type_code.sync_code_to_leave_type(doc)
		message = str(raised.exception)
		self.assertIn(frappe.bold("Có mặt"), message)
		self.assertIn("Đang nghỉ phép", message)
		self.assertIn("Nửa ngày", message)

	def test_missing_code_names_the_status_in_the_reader_language(self):
		from miyano_hrm.miyano_timekeeping import leave_attendance_code

		use_reader_language(self, "en")
		doc = frappe._dict(leave_type="Nghỉ phép năm", half_day=1)
		with (
			mock.patch.object(leave_attendance_code, "leave_code_gate_is_active", return_value=True),
			mock.patch.object(
				leave_attendance_code, "code_for_leave_type", side_effect=lambda lt, s: s == "On Leave"
			),
			self.assertRaises(frappe.ValidationError) as raised,
		):
			leave_attendance_code.validate_leave_type_has_code(doc)
		message = str(raised.exception)
		# tên bản ghi giữ nguyên: HR phải tạo Attendance Code với đúng Leave Type này
		self.assertIn(frappe.bold("Nghỉ phép năm"), message)
		use_reader_language(self, "vi")
		with (
			mock.patch.object(leave_attendance_code, "leave_code_gate_is_active", return_value=True),
			mock.patch.object(
				leave_attendance_code, "code_for_leave_type", side_effect=lambda lt, s: s == "On Leave"
			),
			self.assertRaises(frappe.ValidationError) as raised,
		):
			leave_attendance_code.validate_leave_type_has_code(doc)
		self.assertIn(frappe.bold("Nửa ngày"), str(raised.exception))

	def test_duplicate_code_names_the_status_in_the_reader_language(self):
		use_reader_language(self, "vi")
		code = frappe.new_doc("Attendance Code")
		code.update({"name": "P9", "leave_type": "Nghỉ phép năm", "maps_to_status": "On Leave"})
		with (
			mock.patch.object(frappe.db, "exists", return_value="P"),
			self.assertRaises(frappe.ValidationError) as raised,
		):
			code.validate_unique_leave_mapping()
		message = str(raised.exception)
		self.assertIn(frappe.bold("Đang nghỉ phép"), message)
		self.assertIn(frappe.bold("Nghỉ phép năm"), message)


class TestSalarySlipEmailNotice(FrappeTestCase):
	def test_queue_link_is_named_in_the_reader_language(self):
		from miyano_hrm.overrides import salary_slip

		expected = {"vi": "Hàng đợi email", "ja": "メールキュー"}
		for lang, name in expected.items():
			use_reader_language(self, lang)
			with (
				mock.patch.object(salary_slip, "split_slips_by_receiver", return_value=(["SS-1"], [])),
				mock.patch("frappe.enqueue"),
				mock.patch("frappe.msgprint") as msgprint,
			):
				salary_slip.enqueue_email_salary_slips(["SS-1"])
			self.assertIn(f">{name}</a>", msgprint.call_args.args[0], lang)


class TestWeekLabels(FrappeTestCase):
	"""Nhãn tuần là một câu có chỗ cho số: tiếng Nhật viết 第1週, không phải 週 1."""

	def test_working_hours_week_buckets(self):
		from miyano_hrm.miyano_timekeeping.working_hours import get_week_buckets

		use_reader_language(self, "ja")
		self.assertEqual(get_week_buckets(2026, 3)[0]["label"], "第1週")
		use_reader_language(self, "vi")
		self.assertEqual(get_week_buckets(2026, 3)[0]["label"], "Tuần 1")

	def test_monthly_attendance_sheet_week_columns(self):
		from miyano_hrm.miyano_timekeeping import monthly_attendance_sheet_hours

		use_reader_language(self, "ja")
		with mock.patch.object(monthly_attendance_sheet_hours, "week_buckets", return_value=[[], []]):
			columns = monthly_attendance_sheet_hours.get_working_hours_columns(frappe._dict())
		self.assertEqual([c["label"] for c in columns[:2]], ["第1週", "第2週"])


class TestExcelLetterhead(FrappeTestCase):
	def test_tax_id_line_follows_the_reader_language(self):
		from miyano_hrm.miyano_hrm import miyano_xlsx

		expected = {
			"en": "Tax ID: 0109999999",
			"vi": "MST: 0109999999",
			"ja": "税番号\uff08MST\uff09\uff1a0109999999",
		}
		for lang, line in expected.items():
			use_reader_language(self, lang)
			with (
				mock.patch.object(frappe.db, "get_value", return_value="0109999999"),
				mock.patch.object(miyano_xlsx, "company_address", return_value=None),
			):
				self.assertEqual(miyano_xlsx.company_lines("Miyano")[1], line, lang)


class TestEmployeePicker(FrappeTestCase):
	def test_employee_who_left_is_marked_in_the_reader_language(self):
		"""Trạng thái "Left" của nhân viên: dòng chung không ngữ cảnh dịch thành "Còn lại" / "左"."""
		from miyano_hrm.miyano_timekeeping.report.monthly_attendance_report import (
			monthly_attendance_report as report,
		)

		row = frappe._dict(name="HR-EMP-1", employee_name="A", department="Kho", status="Left")
		expected = {"vi": "Đã nghỉ việc", "ja": "退職", "en": "Left"}
		for lang, word in expected.items():
			use_reader_language(self, lang)
			with mock.patch("frappe.get_list", return_value=[row]):
				options = report.employee_options(company="Miyano")
			self.assertEqual(options[0]["description"], f"HR-EMP-1 · Kho · {word}", lang)


class TestHolidayNames(FrappeTestCase):
	"""Tên ngày lễ tự sinh (`setup_vn_holiday`) là chuỗi gốc tiếng Việt: phải có tiếng Anh và tiếng Nhật."""

	def test_make_up_day_names_cover_every_public_holiday(self):
		from miyano_hrm.miyano_timekeeping import setup_vn_holiday

		self.assertEqual(
			set(setup_vn_holiday.MAKE_UP_LABELS),
			{f"Nghỉ bù {label}" for label in setup_vn_holiday.SOLAR_LABELS.values()},
		)

	def test_holiday_names_are_translated(self):
		from miyano_hrm.miyano_timekeeping import setup_vn_holiday

		names = [*setup_vn_holiday.SOLAR_LABELS.values(), *setup_vn_holiday.MAKE_UP_LABELS]
		self.assertLessEqual(set(names), catalogue_msgids())
		for lang in ("en", "ja"):
			use_reader_language(self, lang)
			self.assertEqual([n for n in names if frappe._(n) == n], [], lang)

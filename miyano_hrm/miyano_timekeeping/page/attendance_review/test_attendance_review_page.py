# Copyright (c) 2026, Miyano Việt Nam.
"""Trang Soát công tháng (`attendance-review`) sau khi chuyển sang `miyano_hrm` (Task 9).

Logic của trang nằm ở `miyano_timekeeping/attendance_review.py` (test ở `miyano_timekeeping/tests/`). Ở đây
kiểm phần nối: bản ghi Page và mọi lời gọi server của `attendance_review.js` tới đường dẫn mới.
"""

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.tests.js_methods import assert_methods_resolve

JS = "miyano_timekeeping/page/attendance_review/attendance_review.js"


class TestAttendanceReviewPage(FrappeTestCase):
	def test_the_page_lives_in_miyano_timekeeping_with_the_fork_roles(self):
		page = frappe.get_doc("Page", "attendance-review")
		self.assertEqual(page.module, "Miyano Timekeeping")
		self.assertEqual(page.title, "Soát công tháng")
		self.assertEqual(page.standard, "Yes")
		self.assertEqual({r.role for r in page.roles}, {"HR Manager", "HR User"})

	def test_every_server_call_of_the_page_resolves(self):
		methods = assert_methods_resolve(self, JS)
		base = "miyano_hrm.miyano_timekeeping"
		for expected in (
			f"{base}.attendance_review.get_review_grid",
			f"{base}.attendance_review.apply_corrections_bulk",
			f"{base}.report.monthly_attendance_report.monthly_attendance_report.employee_options",
			# sinh công cho người miễn chấm công (Task 8)
			f"{base}.attendance_exempt.preview_month",
			f"{base}.attendance_exempt.generate_for_month",
			# nút "Chốt công tháng" (Task 10)
			f"{base}.doctype.monthly_attendance_sheet.monthly_attendance_sheet.get_or_create_sheet",
		):
			self.assertIn(expected, methods)

	def test_desk_serves_the_page_script(self):
		from frappe.desk.desk_page import get

		page = get("attendance-review")
		self.assertIn('frappe.pages["attendance-review"].on_page_load', page.script)

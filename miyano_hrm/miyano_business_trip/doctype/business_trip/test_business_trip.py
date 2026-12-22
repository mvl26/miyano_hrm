# Copyright (c) 2026, Miyano Việt Nam.
"""Chuyển từ `hrms/hr/doctype/business_trip/test_business_trip.py` của fork `0c2e5de` (Task 12).

Khác fork: `miyano_hrm` KHÔNG tạo Workflow (Q4, spec mục 5.1; RBAC `WF-BT` của `miyano_erp` là chủ). Fork gọi
`ensure_workflow()` để có sẵn "Cong Tac Approval"; ở đây lớp test tự dựng một workflow cùng tên trạng thái và
hành động với `WF-BT` (`TEST_WORKFLOW`), rồi xoá khi xong. Đây là dữ liệu test, không phải cấu hình của app.
"""

import frappe
from frappe.model.workflow import apply_workflow
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.miyano_business_trip.doctype.business_trip.business_trip import link_claim_to_trip
from miyano_hrm.miyano_hrm.setup_vn_defaults import ensure_defaults
from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.vn_test_utils import print_like_print_view, test_employee
from miyano_hrm.tests.work_calendar_fixture import set_company_weekdays

# Bản ghi test mặc định của DocType liên kết (User, Employee, Expense Claim…) thuộc hạ tầng test của Frappe/ERPNext
# và không dựng được trên site này; test tự dựng dữ liệu cần dùng (`test_employee`, `build_test_workflow`).
test_ignore = ["Company", "Department", "Employee", "User", "Expense Claim"]

TEST_WORKFLOW = "Test Cong Tac Approval"
BUSINESS_TRIP_STATES = ("Nháp", "Chờ COO duyệt", "COO đã duyệt", "Đã ra QĐ", "Hoàn tất", "Từ chối")


def build_test_workflow() -> str:
	"""Workflow tạm cho Business Trip, cùng tên trạng thái/hành động với `WF-BT` của RBAC."""
	ensure_defaults()  # role COO, Workflow State, Workflow Action Master: phần của app
	frappe.get_doc(
		{
			"doctype": "Workflow",
			"workflow_name": TEST_WORKFLOW,
			"document_type": "Business Trip",
			"is_active": 1,
			"workflow_state_field": "workflow_state",
			"send_email_alert": 0,
			"states": [
				{"state": "Nháp", "doc_status": "0", "allow_edit": "HR User"},
				{"state": "Chờ COO duyệt", "doc_status": "0", "allow_edit": "HR User"},
				{"state": "COO đã duyệt", "doc_status": "1", "allow_edit": "HR Manager"},
				{"state": "Đã ra QĐ", "doc_status": "1", "allow_edit": "HR Manager"},
				{"state": "Hoàn tất", "doc_status": "1", "allow_edit": "HR Manager"},
				{"state": "Từ chối", "doc_status": "0", "allow_edit": "HR User"},
			],
			"transitions": [
				{"state": "Nháp", "action": "Gửi duyệt", "next_state": "Chờ COO duyệt", "allowed": "HR User"},
				{"state": "Chờ COO duyệt", "action": "Duyệt", "next_state": "COO đã duyệt", "allowed": "COO"},
				{"state": "Chờ COO duyệt", "action": "Từ chối", "next_state": "Từ chối", "allowed": "COO"},
				{
					"state": "COO đã duyệt",
					"action": "Ra QĐ",
					"next_state": "Đã ra QĐ",
					"allowed": "HR Manager",
				},
				{
					"state": "Đã ra QĐ",
					"action": "Hoàn tất",
					"next_state": "Hoàn tất",
					"allowed": "HR Manager",
				},
			],
		}
	).insert(ignore_permissions=True)
	return TEST_WORKFLOW


class TestBusinessTrip(PerTestRollback, FrappeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		# workflow nằm trong transaction của lớp, FrappeTestCase rollback ở `tearDownClass`
		build_test_workflow()
		cls.emp = test_employee()
		cls.user = frappe.session.user

	def setUp(self):
		set_company_weekdays()  # lịch tuần mặc định T2-T6 (`miyano2` chưa khai, docs/cho-nguoi-dung.md N5)
		# grant the workflow roles to the running user so transitions are permitted (rolled back per test)
		user = frappe.get_doc("User", frappe.session.user)
		have = {r.role for r in user.roles}
		for r in ("COO", "HR User", "HR Manager"):
			if r not in have:
				user.append("roles", {"role": r})
		user.save(ignore_permissions=True)

	def _trip(self, travelers=True, approver=None, from_d="2097-06-01", to_d="2097-06-03"):
		doc = frappe.get_doc(
			{
				"doctype": "Business Trip",
				"destination": "Hà Nội",
				"purpose": "Họp giao ban",
				"from_date": from_d,
				"to_date": to_d,
				"approver_coo": approver,
			}
		)
		if travelers:
			doc.append("travelers", {"employee": self.emp, "is_registrant": 1})
		return doc

	# --- schema / validate ---
	def test_requires_at_least_one_traveler(self):
		self.assertRaises(frappe.ValidationError, self._trip(travelers=False).insert)

	def test_rejects_reversed_dates(self):
		self.assertRaises(frappe.ValidationError, self._trip(from_d="2097-06-03", to_d="2097-06-01").insert)

	def test_multiple_travelers_on_one_trip(self):
		emp2 = frappe.db.get_value("Employee", {"name": ["!=", self.emp]}, "name")
		doc = self._trip()
		if emp2:
			doc.append("travelers", {"employee": emp2})
		doc.insert()
		self.assertGreaterEqual(len(doc.travelers), 1)
		self.assertEqual(doc.workflow_state, "Nháp")

	# --- workflow ---
	def test_send_for_approval_requires_approver(self):
		doc = self._trip(approver=None)
		doc.insert()
		self.assertRaises(frappe.ValidationError, apply_workflow, doc, "Gửi duyệt")

	def test_workflow_full_path_states_and_docstatus(self):
		doc = self._trip(approver=self.user)
		doc.insert()
		self.assertEqual(doc.workflow_state, "Nháp")

		apply_workflow(doc, "Gửi duyệt")
		self.assertEqual(doc.workflow_state, "Chờ COO duyệt")
		self.assertEqual(doc.docstatus, 0)

		apply_workflow(doc, "Duyệt")
		self.assertEqual(doc.workflow_state, "COO đã duyệt")
		self.assertEqual(doc.docstatus, 1)  # COO duyệt submits the doc

		apply_workflow(doc, "Ra QĐ")
		self.assertEqual(doc.workflow_state, "Đã ra QĐ")

		apply_workflow(doc, "Hoàn tất")
		self.assertEqual(doc.workflow_state, "Hoàn tất")

	def test_reject_path(self):
		doc = self._trip(approver=self.user)
		doc.insert()
		apply_workflow(doc, "Gửi duyệt")
		apply_workflow(doc, "Từ chối")
		self.assertEqual(doc.workflow_state, "Từ chối")
		self.assertEqual(doc.docstatus, 0)

	def test_assigns_todo_to_coo_on_send_for_approval(self):
		doc = self._trip(approver=self.user)
		doc.insert()
		apply_workflow(doc, "Gửi duyệt")
		todos = frappe.get_all(
			"ToDo",
			filters={
				"reference_type": "Business Trip",
				"reference_name": doc.name,
				"allocated_to": self.user,
			},
		)
		self.assertTrue(todos, "COO phải nhận ToDo khi chuyến được gửi duyệt")

	def test_transitions_are_role_scoped(self):
		# the workflow defines COO-only approval and HR Manager-only decision steps
		wf = frappe.get_doc("Workflow", TEST_WORKFLOW)
		# roles-by-action as a set: other installed apps may inject extra roles (e.g. System Manager)
		# into every transition, so assert our intended role is AMONG the allowed, not the sole one.
		roles = {}
		for t in wf.transitions:
			roles.setdefault(t.action, set()).add(t.allowed)
		self.assertIn("COO", roles["Duyệt"])
		self.assertIn("COO", roles["Từ chối"])
		self.assertIn("HR Manager", roles["Ra QĐ"])

	# --- expense claim ---
	def _approved_trip(self):
		doc = self._trip(approver=self.user)
		doc.insert()
		apply_workflow(doc, "Gửi duyệt")
		apply_workflow(doc, "Duyệt")
		apply_workflow(doc, "Ra QĐ")
		return doc

	def test_make_expense_claim_prefills_trip_and_approver(self):
		doc = self._approved_trip()
		claim = doc.make_expense_claim(employee=self.emp)  # returns a prefilled, unsaved dict
		self.assertEqual(claim["doctype"], "Expense Claim")
		self.assertEqual(claim["custom_business_trip"], doc.name)
		self.assertEqual(claim["expense_approver"], self.user)
		self.assertEqual(claim["employee"], self.emp)

	def test_make_expense_claim_blocked_before_qd(self):
		doc = self._trip(approver=self.user)
		doc.insert()
		apply_workflow(doc, "Gửi duyệt")  # still "Chờ COO duyệt"
		self.assertRaises(frappe.ValidationError, doc.make_expense_claim, self.emp)

	def test_make_expense_claim_rejects_non_traveler(self):
		other = frappe.db.get_value("Employee", {"name": ["!=", self.emp]}, "name")
		if not other:
			self.skipTest("need a second employee")
		doc = self._approved_trip()
		self.assertRaises(frappe.ValidationError, doc.make_expense_claim, other)

	def test_expense_claim_hook_writes_back_to_traveler(self):
		doc = self._approved_trip()
		fake_claim = frappe._dict(custom_business_trip=doc.name, employee=self.emp, name="TEST-EC-0001")
		link_claim_to_trip(fake_claim)
		row = next(t for t in frappe.get_doc("Business Trip", doc.name).travelers if t.employee == self.emp)
		self.assertEqual(row.expense_claim, "TEST-EC-0001")

	def test_make_expense_claim_blocked_when_already_linked(self):
		doc = self._approved_trip()
		link_claim_to_trip(
			frappe._dict(custom_business_trip=doc.name, employee=self.emp, name="TEST-EC-0002")
		)
		doc.reload()  # pick up the write-back on the traveler row
		self.assertRaises(frappe.ValidationError, doc.make_expense_claim, self.emp)

	# --- attendance integration ---
	def test_approval_creates_ct_attendance(self):
		doc = self._trip(approver=self.user, from_d="2097-07-01", to_d="2097-07-03")
		doc.insert()
		apply_workflow(doc, "Gửi duyệt")
		apply_workflow(doc, "Duyệt")  # -> COO đã duyệt triggers CT attendance
		atts = frappe.get_all(
			"Attendance",
			filters={
				"employee": self.emp,
				"attendance_date": ["between", ["2097-07-01", "2097-07-03"]],
				"custom_attendance_code": "CT",
			},
			fields=["name", "status"],
		)
		self.assertTrue(atts, "CT attendance phải được tạo khi chuyến được duyệt")
		for a in atts:
			self.assertEqual(a.status, "Work From Home")  # paid working day (payroll-neutral)

	def _approve(self, from_d, to_d):
		doc = self._trip(approver=self.user, from_d=from_d, to_d=to_d)
		doc.insert()
		apply_workflow(doc, "Gửi duyệt")
		return doc

	def _day(self, date, **kw):
		att = frappe.get_doc(
			{
				"doctype": "Attendance",
				"employee": self.emp,
				"attendance_date": date,
				"company": frappe.db.get_value("Employee", self.emp, "company"),
				**kw,
			}
		).insert()
		att.submit()
		return att

	def _row(self, name):
		return frappe.db.get_value(
			"Attendance",
			name,
			["status", "custom_attendance_code", "custom_work_credit", "custom_lunch", "docstatus"],
			as_dict=True,
		)

	def test_approval_turns_an_absent_day_into_ct(self):
		"""Job chấm vắng chạy trước khi chuyến được duyệt → ngày đi công tác mang `V`. Chuyến đã
		duyệt là bằng chứng người đó đi làm, nên `V` phải thành `CT` — y hệt đơn nghỉ đổi `V` → `P`."""
		att = self._day("2097-08-05", status="Absent")
		self.assertEqual(self._row(att.name).custom_attendance_code, "V", "tiền đề: ngày đang là V")

		apply_workflow(self._approve("2097-08-05", "2097-08-05"), "Duyệt")

		row = self._row(att.name)
		self.assertEqual(row.custom_attendance_code, "CT")
		self.assertEqual(row.status, "Work From Home")
		self.assertEqual(row.custom_work_credit, 1.0)
		self.assertEqual(row.custom_lunch, 0, "đi công tác thì không ăn trưa tại công ty")

	def test_approval_leaves_a_day_with_real_punches_alone(self):
		"""Ngày có giờ vào/ra thật là dữ liệu thật — Công Tác không được đè (luật E8 có sẵn)."""
		att = self._day(
			"2097-08-06",
			in_time="2097-08-06 08:00:00",
			out_time="2097-08-06 17:30:00",
			custom_attendance_code="X",
		)

		apply_workflow(self._approve("2097-08-06", "2097-08-06"), "Duyệt")

		self.assertEqual(self._row(att.name).custom_attendance_code, "X")

	def test_approval_leaves_a_leave_day_alone(self):
		"""Ngày đã là nghỉ (có loại nghỉ) không phải ô trống để Công Tác điền."""
		att = self._day("2097-08-07", custom_attendance_code="K")

		apply_workflow(self._approve("2097-08-07", "2097-08-07"), "Duyệt")

		self.assertEqual(self._row(att.name).custom_attendance_code, "K")

	def test_approval_into_a_locked_period_is_refused_before_anything_is_written(self):
		"""Duyệt chuyến rơi vào kỳ đã chốt: báo đúng tên kỳ, và không ngày nào bị ghi.

		Ngày `V` có sẵn sẽ được đổi bằng `db_set` — đường không qua hook khoá kỳ — nên phải chặn
		ngay tại chuyến, trước khi ghi bất cứ ngày nào."""
		att = self._day("2097-09-02", status="Absent")
		trip = self._approve("2097-09-02", "2097-09-02")
		frappe.get_doc(
			{
				"doctype": "Monthly Attendance Sheet",
				"company": frappe.db.get_value("Employee", self.emp, "company"),
				"month": "9",
				"year": 2097,
			}
		).insert().submit()

		with self.assertRaisesRegex(frappe.ValidationError, "finalized"):
			apply_workflow(trip, "Duyệt")

		self.assertEqual(self._row(att.name).custom_attendance_code, "V")

	# --- print formats ---
	def test_print_qd_and_giay_di_duong_render(self):
		doc = self._approved_trip()
		frappe.db.set_value("Business Trip", doc.name, "decision_no", "01/QĐ-CT", update_modified=False)

		qd = print_like_print_view("Business Trip", doc.name, "QD Cu Di Cong Tac")
		self.assertIn("QUYẾT ĐỊNH", qd)
		self.assertIn(doc.destination, qd)

		gdd = print_like_print_view("Business Trip", doc.name, "Giay Di Duong")
		self.assertIn("GIẤY ĐI ĐƯỜNG", gdd)
		emp_name = frappe.db.get_value("Employee", self.emp, "employee_name")
		if emp_name:
			self.assertIn(emp_name, gdd)  # giấy đi đường lists each traveler by name

	# --- Expense Claim hook, trạng thái → công + chi phí ---
	def test_expense_claim_hook_is_registered(self):
		"""`link_claim_to_trip` gắn vào `after_insert` của Expense Claim, qua hooks của miyano_hrm."""
		handlers = frappe.get_hooks("doc_events", app_name="miyano_hrm")["Expense Claim"]["after_insert"]
		self.assertIn(
			"miyano_hrm.miyano_business_trip.doctype.business_trip.business_trip.link_claim_to_trip", handlers
		)

	def test_expense_claim_custom_field_links_to_business_trip(self):
		field = frappe.db.get_value(
			"Custom Field", "Expense Claim-custom_business_trip", ["fieldtype", "options"], as_dict=True
		)
		self.assertEqual((field.fieldtype, field.options), ("Link", "Business Trip"))

	def test_workflow_states_match_the_rbac_workflow(self):
		"""Tên trạng thái `business_trip.py` dùng phải khớp `WF-BT` của RBAC (`miyano_erp`)."""
		for state in BUSINESS_TRIP_STATES:
			self.assertTrue(frappe.db.exists("Workflow State", state), state)

	def test_trip_generates_ct_and_claims_on_state_change(self):
		"""Chuyến đi tới "Đã ra QĐ": mỗi người đi có ngày công `CT` và dựng được Expense Claim riêng.

		Workflow do chính test dựng (`build_test_workflow`, cùng tên trạng thái với `WF-BT`). CT sinh ở bước
		"COO đã duyệt"; đề nghị thanh toán dựng sẵn cho từng người từ "Đã ra QĐ" (`make_expense_claim`) và, khi
		lưu, hook `link_claim_to_trip` ghi ngược số chứng từ lên dòng người đi."""
		emp2 = test_employee("vn_fixture_bt2@codes.com")
		doc = self._trip(approver=self.user, from_d="2097-10-07", to_d="2097-10-08")
		doc.append("travelers", {"employee": emp2})
		doc.insert()

		apply_workflow(doc, "Gửi duyệt")
		apply_workflow(doc, "Duyệt")
		for emp in (self.emp, emp2):
			codes = frappe.get_all(
				"Attendance",
				filters={"employee": emp, "attendance_date": ["between", ["2097-10-07", "2097-10-08"]]},
				pluck="custom_attendance_code",
			)
			self.assertEqual(codes, ["CT", "CT"], f"{emp}: ngày công tác phải là CT")

		apply_workflow(doc, "Ra QĐ")
		self.assertEqual(doc.workflow_state, "Đã ra QĐ")
		claims = {}
		for emp in (self.emp, emp2):
			prefilled = doc.make_expense_claim(employee=emp)
			self.assertEqual((prefilled["custom_business_trip"], prefilled["employee"]), (doc.name, emp))
			claims[emp] = prefilled
			# hook after_insert của miyano_hrm ghi ngược lên dòng người đi (Expense Claim đầy đủ cần loại chi phí
			# và tài khoản của công ty, không phải thứ test này đo: gọi đúng hàm hook với bản ghi giả)
			link_claim_to_trip(frappe._dict(prefilled, name=f"TEST-EC-{emp}"))
		doc.reload()
		self.assertEqual(
			{t.employee: t.expense_claim for t in doc.travelers},
			{emp: f"TEST-EC-{emp}" for emp in (self.emp, emp2)},
		)

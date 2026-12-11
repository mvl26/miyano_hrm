# Copyright (c) 2026, Miyano Việt Nam.
"""Lớp `Leave Application` của Miyano (`MiyanoLeaveApplication`, Task 11) và phần còn lại của nghỉ phép.

Fork `0c2e5de` sửa hai phương thức trong lớp `LeaveApplication` (15.64 không đổi hai phương thức này):

- `update_attendance`: ngày không phải đi làm lấy từ lịch tuần + ngày lễ (`work_schedule`), không từ Holiday List
  (spec mục 5.8): đơn nghỉ không sinh ngày công cho thứ Bảy, Chủ nhật;
- `validate_attendance`: ngày công TỰ SINH của người miễn chấm công không chặn đơn nghỉ.

Kèm theo, phần fork sửa trong test upstream mà khẳng định hành vi Miyano (`test_leave_application.py`,
`test_leave_ledger.py` của fork): giới hạn ngày nghỉ liên tục và sổ phép đếm ngày làm việc, không đếm ngày lịch.
Cách đếm đó đến từ `CorePatch` `leave_application_get_holidays` (Task 6).

Compensatory Leave Request: fork chỉ thêm docstring giải thích vì sao DocType này không lập được phiếu nào tại
Miyano (không đổi hành vi), nên không có lớp con; `TestCompensatoryLeaveRequestStaysUnusable` chốt hành vi đó.
"""

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import add_days, getdate
from hrms.hr.doctype.compensatory_leave_request.compensatory_leave_request import CompensatoryLeaveRequest
from hrms.hr.doctype.leave_application.leave_application import (
	AttendanceAlreadyMarkedError,
	LeaveApplication,
)

from miyano_hrm import core_patches
from miyano_hrm.overrides.leave_application import MiyanoLeaveApplication
from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.work_calendar_fixture import build_scenario

OVERRIDE = "miyano_hrm.overrides.leave_application.MiyanoLeaveApplication"

# Tuần 07-13/06/2027 của bộ dựng cảnh (ca hành chính T2-T6, Holiday List chỉ có ngày lễ).
THURSDAY, FRIDAY, SATURDAY, SUNDAY, MONDAY = (
	getdate(d) for d in ("2027-06-10", "2027-06-11", "2027-06-12", "2027-06-13", "2027-06-14")
)

# sha256 trên `hrms` 16.60.3 (nhánh fix/loi-v16) của phương thức gốc mà lớp con chép thân rồi sửa. v16 chỉ đổi cách viết
# bộ lọc của `validate_attendance` (dict → list), không đổi điều kiện: lớp con giữ nguyên.
UPSTREAM_METHODS = {
	"update_attendance": "3d405821d7c7d4583adbeadc95e8568cb095b6822e18740cca2ad48837e48fa9",
	"validate_attendance": "5d8ace93c0925a2a1e8104d6aa722f11b3bc2a7723bfb6f786a0181bdbbf2fa6",
	# không chép, nhưng `update_attendance` của lớp con gọi nó
	"create_or_update_attendance": "a83cd157ce9e6c11f4a0870930bd40051069dcebb3ce259e48ab8c727abe7949",
}
# Hành vi "Compensatory Leave Request không lập được" dựa vào đúng thân hai hàm này của 15.64.
COMPENSATORY_UPSTREAM = {
	"validate": "5a3bba87ffd1431f62078827b1ded3e81a72dbdf0399543fe0867beff59c0848",
	"validate_holidays": "23e2fde6d5f5c66ea1ab5f43deb2469c2a524b14ee64bfc1c2dbd2b880e09875",
}


class TestLeaveApplicationOverride(FrappeTestCase):
	def test_hook_points_at_the_miyano_class(self):
		self.assertEqual(
			frappe.get_hooks("override_doctype_class", app_name="miyano_hrm").get("Leave Application"),
			[OVERRIDE],
		)
		self.assertEqual(frappe.get_hooks("override_doctype_class").get("Leave Application"), [OVERRIDE])
		self.assertIsInstance(frappe.get_doc({"doctype": "Leave Application"}), MiyanoLeaveApplication)
		self.assertTrue(issubclass(MiyanoLeaveApplication, LeaveApplication))

	def test_upstream_methods_the_override_builds_on_are_unchanged(self):
		for name, sha in UPSTREAM_METHODS.items():
			self.assertEqual(core_patches.source_hash(vars(LeaveApplication)[name]), sha, name)
		for name, sha in COMPENSATORY_UPSTREAM.items():
			self.assertEqual(core_patches.source_hash(vars(CompensatoryLeaveRequest)[name]), sha, name)

	def test_no_helper_name_starts_with_an_underscore(self):
		# chỉ xét phương thức: frappe v16 tự gắn cờ `_computed_ct_props_updated` lên lớp Document
		own = [
			n
			for n, v in vars(MiyanoLeaveApplication).items()
			if n.startswith("_") and not n.startswith("__") and (callable(v) or isinstance(v, property))
		]
		self.assertEqual(own, [])

	def test_hooks_wired_in_the_fork_order(self):
		events = frappe.get_hooks("doc_events", app_name="miyano_hrm").get("Leave Application", {})
		code = "miyano_hrm.miyano_timekeeping.leave_attendance_code."
		lock = "miyano_hrm.miyano_timekeeping.period_lock.guard_leave_application"
		# `before_validate`: nổ TRƯỚC chốt số dư phép của upstream (xem `leave_attendance_code`)
		self.assertEqual(
			events.get("before_validate"),
			[code + "validate_leave_type_has_code", code + "validate_half_day_period"],
		)
		self.assertEqual(events.get("before_submit"), [lock])
		self.assertEqual(events.get("before_cancel"), [lock])
		self.assertEqual(events.get("on_submit"), [code + "set_leave_attendance_code"])


class ScenarioCase(PerTestRollback, FrappeTestCase):
	def setUp(self):
		self.scenario = build_scenario()
		self.employee = self.scenario.employees["A"]  # ca hành chính T2-T6

	def leave_type(self, name="_Test VN Nghỉ T11", include_holiday=0, **values) -> str:
		if not frappe.db.exists("Leave Type", name):
			frappe.get_doc(
				{
					"doctype": "Leave Type",
					"leave_type_name": name,
					"include_holiday": include_holiday,
					"is_lwp": 1,
					**values,
				}
			).insert(ignore_permissions=True)
		return name

	def leave(self, from_date, to_date, leave_type=None, insert_only=False):
		doc = frappe.get_doc(
			{
				"doctype": "Leave Application",
				"employee": self.employee,
				"company": self.scenario.company,
				"leave_type": leave_type or self.leave_type(),
				"from_date": from_date,
				"to_date": to_date,
				"status": "Approved",
			}
		)
		doc.insert(ignore_permissions=True)
		if not insert_only:
			doc.submit()
		return doc

	def marked_days(self, leave):
		return sorted(
			getdate(d)
			for d in frappe.get_all(
				"Attendance", {"leave_application": leave.name, "docstatus": 1}, pluck="attendance_date"
			)
		)


class TestLeaveSkipsRestDays(ScenarioCase):
	"""`update_attendance`: Holiday List không có thứ Bảy, Chủ nhật; lịch tuần nằm ở ca (spec mục 5.8)."""

	def test_leave_spanning_a_weekend_marks_only_working_days(self):
		leave = self.leave(FRIDAY, MONDAY)
		self.assertEqual(leave.total_leave_days, 2)
		self.assertEqual(self.marked_days(leave), [FRIDAY, MONDAY])

	def test_a_leave_type_that_includes_holidays_marks_every_day(self):
		"""Đối chứng: loại nghỉ tính cả ngày nghỉ (`include_holiday`) thì cả bốn ngày là ngày nghỉ."""
		leave = self.leave(
			FRIDAY, MONDAY, self.leave_type("_Test VN Nghỉ gồm ngày nghỉ T11", include_holiday=1)
		)
		self.assertEqual(self.marked_days(leave), [FRIDAY, SATURDAY, SUNDAY, MONDAY])

	def test_the_leave_ledger_charges_only_working_days(self):
		"""Fork `test_leave_ledger.py`: đơn thứ Sáu tới thứ Hai trừ 2 ngày trong sổ phép, không phải 4."""
		leave_type = self.leave_type("_Test VN Phép T11", is_lwp=0)
		frappe.get_doc(
			{
				"doctype": "Leave Allocation",
				"employee": self.employee,
				"leave_type": leave_type,
				"from_date": "2027-01-01",
				"to_date": "2027-12-31",
				"new_leaves_allocated": 10,
			}
		).submit()
		leave = self.leave(FRIDAY, MONDAY, leave_type)
		self.assertEqual(
			frappe.get_all(
				"Leave Ledger Entry",
				{"transaction_name": leave.name, "docstatus": 1},
				pluck="leaves",
			),
			[-2],
		)


class TestMaxConsecutiveLeaves(ScenarioCase):
	"""Fork `test_leave_application.py`: giới hạn ngày nghỉ liên tục đếm ngày làm việc, không đếm ngày lịch."""

	def test_a_weekend_does_not_count_toward_the_limit(self):
		limited = self.leave_type("_Test VN Nghỉ tối đa 3 ngày T11", max_continuous_days_allowed=3)
		# thứ Năm tới thứ Hai: 5 ngày lịch, 3 ngày làm việc → trong giới hạn
		self.leave(THURSDAY, MONDAY, limited, insert_only=True)

	def test_more_working_days_than_the_limit_is_refused(self):
		limited = self.leave_type("_Test VN Nghỉ tối đa 3 ngày T11", max_continuous_days_allowed=3)
		# thứ Hai 21/06 tới thứ Năm 24/06 (tuần không có lễ): 4 ngày làm việc > 3
		monday = add_days(MONDAY, 7)
		with self.assertRaises(frappe.ValidationError):
			self.leave(monday, add_days(monday, 3), limited, insert_only=True)


class TestGeneratedDayDoesNotBlockLeave(ScenarioCase):
	"""`validate_attendance`: ngày `Present` TỰ SINH cho người miễn chấm công là giá trị máy điền, không phải bằng
	chứng đi làm. Chặn ở đây thì người miễn chấm công không bao giờ xin nghỉ được."""

	def present_day(self, auto_filled):
		att = frappe.get_doc(
			{
				"doctype": "Attendance",
				"employee": self.employee,
				"company": self.scenario.company,
				"attendance_date": FRIDAY,
				"status": "Present",
			}
		).insert()
		att.submit()
		frappe.db.set_value("Attendance", att.name, "custom_auto_filled", auto_filled, update_modified=False)
		return att.name

	def test_a_generated_day_is_overwritten_by_the_leave(self):
		att = self.present_day(auto_filled=1)
		leave = self.leave(FRIDAY, FRIDAY)
		day = frappe.db.get_value("Attendance", att, ["status", "leave_application"], as_dict=True)
		self.assertEqual((day.status, day.leave_application), ("On Leave", leave.name))

	def test_a_real_present_day_still_blocks_the_leave(self):
		self.present_day(auto_filled=0)
		with self.assertRaises(AttendanceAlreadyMarkedError):
			self.leave(FRIDAY, FRIDAY, insert_only=True)


class TestCompensatoryLeaveRequestStaysUnusable(ScenarioCase):
	"""Docstring fork thêm vào `CompensatoryLeaveRequest` (không đổi hành vi): DocType này không lập được phiếu
	nào tại Miyano. `validate_holidays` đòi MỌI ngày trong khoảng là dòng `Holiday`, mà sau khi lịch tuần tách khỏi
	Holiday List thì thứ Bảy, Chủ nhật — đúng những ngày người ta xin nghỉ bù — không còn là dòng `Holiday`. Thêm
	vào đó auto-attendance không tạo công cho ngày nghỉ, nên `validate_attendance` cũng không thoả. Quỹ "Nghỉ bù"
	cấp bằng Leave Allocation tay; mở lại vòng "đi làm ngày nghỉ → nghỉ bù" thuộc spec làm thêm giờ của fork
	(quyết định 2026-08-30: hoãn). Hàm này nằm trong nhóm "chưa vá" của mục Holiday List (giữ hành vi production).
	"""

	def test_working_on_a_saturday_is_not_a_holiday_for_it(self):
		request = frappe.get_doc(
			{
				"doctype": "Compensatory Leave Request",
				"employee": self.employee,
				"leave_type": self.leave_type("_Test VN Nghỉ bù T11", is_lwp=0, is_compensatory=1),
				"work_from_date": SATURDAY,
				"work_end_date": SATURDAY,
				"reason": "làm thứ Bảy",
			}
		)
		# chỉ gọi đúng bước đang chốt; thông báo có thể đã dịch theo ngôn ngữ của site
		with self.assertRaises(frappe.ValidationError):
			request.validate_holidays()

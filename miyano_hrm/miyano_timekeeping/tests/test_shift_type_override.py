# Copyright (c) 2026, Miyano Việt Nam.
"""Lớp `MiyanoShiftType` thay phần fork `0c2e5de` sửa trong lớp `ShiftType` (Task 8).

Hành vi Miyano mà các test upstream bị fork sửa khẳng định (`test_shift_type.py`, `test_shift_attendance.py`,
`test_employee_checkin.py`) được viết lại ở đây; phần fork chỉ đổi ngày/dữ liệu test thì bỏ (spec mục 5.3):

- ngày ngoài lịch tuần không bị chấm vắng, kể cả khi Holiday List không có cuối tuần (spec mục 5.8), lượt
  chấm vào ngày nghỉ được giữ nhưng không sinh ngày công;
- chỉ nhân viên `Active` được chấm công (fork `TestAutoAttendanceSkipsInactiveEmployees`, chép nguyên);
- huỷ / xoá ngày công đang chặn thì lượt chấm bị bỏ qua được chấm lại ở lượt sau (nhận từ Task 7);
- nửa còn lại của ngày nghỉ nửa buổi không bị ép `Absent` khi thiếu lượt chấm.

Phương thức gốc mà lớp con chép hoặc dựa vào thứ tự gọi được ghim mã băm trên `hrms` 16.60.3 (nhánh fix/loi-v16).
"""

import calendar
from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import add_days, getdate
from hrms.hr.doctype.shift_type.shift_type import ShiftType

from miyano_hrm import core_patches
from miyano_hrm.miyano_timekeeping.tests.auto_attendance_utils import (
	FRIDAY,
	MONDAY,
	SATURDAY,
	SUNDAY,
	THURSDAY,
	TUESDAY,
	WEDNESDAY,
	assign_shift,
	auto_shift,
	holiday_list_2099,
	punch,
	statuses,
)
from miyano_hrm.overrides.shift_type import MiyanoShiftType
from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.vn_test_utils import assign_holiday_list, default_company, test_employee

OVERRIDE = "miyano_hrm.overrides.shift_type.MiyanoShiftType"
SHIFT = "_Test T8 Ca Tu Dong"

# Phương thức của `hrms` 16.60.3 mà lớp con dựa vào, kèm sha256 mã nguồn. v16 đổi so với 15.64: `_process` tính hai
# ngưỡng giờ (chia đôi ngày lễ nửa buổi) rồi truyền vào `get_attendance`; `get_dates_for_attendance`,
# `should_mark_attendance`, `get_holiday_list` chọn Holiday List theo ngày. Lớp con không đọc Holiday List (lịch tuần,
# spec mục 5.8) nên không gộp phần chọn Holiday List; `get_attendance` nhận thêm tham số. Đổi thì đọc lại lớp con, đừng
# chỉ cập nhật mã băm:
# - `_process`: lớp con không chép, mà dựa vào thứ tự gọi trong nó: `should_mark_attendance` →
#   `get_attendance` → `mark_attendance_and_link_log` cho từng nhóm lượt chấm; rồi với từng nhân viên
#   `mark_absent_for_dates_with_no_attendance` → `mark_absent_for_half_day_dates`. Fork chèn hai bước vào
#   thân hàm này (15.51 còn là `process_auto_attendance`); lớp con đặt chúng ở `get_attendance` và đầu
#   `mark_absent_for_dates_with_no_attendance`, tương đương chừng nào thứ tự trên còn giữ;
# - `get_attendance`: lớp con gọi `super()` rồi mới áp luật miễn chấm công;
# - bốn phương thức chép thân 15.64 rồi chèn phần fork: `mark_absent_for_dates_with_no_attendance`,
#   `get_dates_for_attendance`, `get_assigned_employees`, `mark_absent_for_half_day_dates`;
# - `should_mark_attendance`: lớp con thay hẳn (hỏi lịch tuần, không hỏi Holiday List);
# - `get_holiday_list`: fork xoá vì hết người gọi; lớp con không gọi nữa;
# - `get_start_and_end_dates`: lớp con dùng nó để lấy khoảng ngày cho người miễn chấm công, như fork.
UPSTREAM_METHODS = {
	"_process": "0a8967f442554fd6528df7016dd100f0d3a2b559c9fd501b0036d5ed45a88e9d",
	"get_attendance": "780e12c5d5abe94ff75f765ede143f00a275a371dbfdaca512a6c87a426bfb4f",
	"mark_absent_for_dates_with_no_attendance": "67a8e54aafc68f21a830be8ea216e0fb4695a5ad5cbe28412756de44fa44c9e8",
	"get_dates_for_attendance": "0d8bfaef331792d988688d8085f2a88506d12a95df8badfa7dc4734f185a562a",
	"get_assigned_employees": "10068a155c4a88927f403e077f4faa434c37971037f213ef13f37e6bfe8490f7",
	"should_mark_attendance": "8c2fd6457b324a115b698526d8aa6656e21fa3e13404176fc3f64389b3328426",
	"mark_absent_for_half_day_dates": "262b984285b7a1aad3baec69c4497be8fef385d40112e1ec7232b1bf50176dc5",
	"get_holiday_list": "90a7b62b684e2dc67c00446f48170f5f8df6b7138fbc7db8eff86a81dff628ea",
	"get_start_and_end_dates": "5a9f6a335aff8e72c8d25d59541e1487606b4dba094eaeec6acee103202ab782",
}


class TestShiftTypeOverride(FrappeTestCase):
	def test_hook_points_at_the_miyano_class(self):
		self.assertEqual(
			frappe.get_hooks("override_doctype_class", app_name="miyano_hrm").get("Shift Type"), [OVERRIDE]
		)
		self.assertEqual(frappe.get_hooks("override_doctype_class").get("Shift Type"), [OVERRIDE])
		self.assertIsInstance(frappe.get_doc({"doctype": "Shift Type"}), MiyanoShiftType)
		self.assertTrue(issubclass(MiyanoShiftType, ShiftType))

	def test_upstream_methods_the_override_builds_on_are_unchanged(self):
		for name, sha in UPSTREAM_METHODS.items():
			self.assertEqual(core_patches.source_hash(vars(ShiftType)[name]), sha, name)

	def test_get_attendance_takes_the_thresholds_v16_passes_and_hands_them_down(self):
		"""hrms v16 `_process` gọi `get_attendance(logs, ngưỡng vắng, ngưỡng nửa ngày)` (HRM-04). Lớp con phải nhận đủ
		và chuyển nguyên xuống gốc, rồi mới áp luật miễn chấm công."""
		logs = [frappe._dict(employee="_T-EMP", shift_start=getdate("2099-06-01"))]
		absent = ("Absent", 1.0, False, False, None, None)
		shift = frappe.get_doc({"doctype": "Shift Type"})
		with patch.object(ShiftType, "get_attendance", return_value=absent) as upstream:
			with patch("miyano_hrm.overrides.shift_type.is_exempt_working_day", return_value=False):
				self.assertEqual(shift.get_attendance(logs, 6.0, 3.0), absent)
			upstream.assert_called_once_with(logs, 6.0, 3.0)
			with patch("miyano_hrm.overrides.shift_type.is_exempt_working_day", return_value=True):
				self.assertEqual(shift.get_attendance(logs, 6.0, 3.0), ("Present", *absent[1:]))

	def test_no_helper_name_starts_with_an_underscore(self):
		"""CLAUDE.md: phương thức Document bắt đầu bằng `_` là bẫy; lớp con không định nghĩa tên như vậy."""
		# chỉ xét phương thức: frappe v16 tự gắn cờ `_computed_ct_props_updated` lên lớp Document
		own = [
			n
			for n, v in vars(MiyanoShiftType).items()
			if n.startswith("_") and not n.startswith("__") and (callable(v) or isinstance(v, property))
		]
		self.assertEqual(own, [])


class AutoAttendanceCase(PerTestRollback, FrappeTestCase):
	"""Một nhân viên, ca T2-T6 phân cả tháng 6/2099, Holiday List không có cuối tuần."""

	holidays = ()

	def setUp(self):
		self.emp = test_employee(f"t8_auto_{frappe.generate_hash(length=6)}@codes.com")
		assign_holiday_list(self.emp, holiday_list_2099(self.holidays))
		frappe.clear_cache(doctype="Employee")
		self.shift = auto_shift(SHIFT)
		assign_shift(self.emp, SHIFT, "2099-06-01", "2099-06-30")


class TestRestDaysAreNotAbsent(AutoAttendanceCase):
	"""Lịch tuần nằm ở ca (`custom_working_days`), Holiday List chỉ còn ngày lễ (spec mục 5.8)."""

	def test_auto_attendance_does_not_mark_rest_day_absent(self):
		"""Ca bật chấm công tự động, lịch tuần T2-T6, Holiday List không có cuối tuần, không chấm công thứ
		Bảy: không có Attendance `Absent` cho thứ Bảy. Bản gốc hỏi Holiday List nên chấm vắng cả công ty
		mỗi cuối tuần."""
		self.shift.process_auto_attendance()

		marked = statuses(self.emp)
		self.assertNotIn(SATURDAY, marked, "thứ Bảy ngoài lịch tuần bị chấm công")
		self.assertNotIn(SUNDAY, marked)
		# chứng minh job thật sự chạy trên khoảng ngày này: ngày làm việc không chấm công vẫn bị vắng
		self.assertEqual(
			{d: marked.get(d) for d in (THURSDAY, FRIDAY, MONDAY)},
			{THURSDAY: "Absent", FRIDAY: "Absent", MONDAY: "Absent"},
		)

	def test_dates_for_absent_marking_are_only_working_days(self):
		"""Fork `test_get_start_and_end_dates`: trong cửa sổ xử lý chỉ T2-T6 bị chấm vắng."""
		dates = [getdate(d) for d in self.shift.get_dates_for_attendance(self.emp)]
		self.assertEqual(dates, [THURSDAY, FRIDAY, MONDAY])
		self.assertTrue(all(d.weekday() < calendar.SATURDAY for d in dates))

	def test_checkins_on_a_rest_day_are_kept_but_make_no_attendance(self):
		"""Fork `test_shift_attendance.test_rest_day_checkins_are_kept_but_not_reported`."""
		logs = [punch(self.emp, f"{SUNDAY} 08:00:00"), punch(self.emp, f"{SUNDAY} 12:00:00")]

		self.shift.process_auto_attendance()

		self.assertNotIn(SUNDAY, statuses(self.emp))
		for log in logs:
			row = frappe.db.get_value("Employee Checkin", log.name, ["shift", "attendance"], as_dict=True)
			self.assertEqual(row.shift, SHIFT, "lượt chấm vẫn gắn ca (OT sẽ đọc lại)")
			self.assertFalse(row.attendance)

	def test_a_shift_that_marks_holidays_still_marks_a_rest_day_checkin(self):
		"""Bất biến của cờ `mark_auto_attendance_on_holidays`: bật thì ngày nghỉ có chấm công vẫn sinh công."""
		self.shift = auto_shift(SHIFT, mark_auto_attendance_on_holidays=1)
		punch(self.emp, f"{SUNDAY} 08:00:00")
		punch(self.emp, f"{SUNDAY} 12:00:00")

		self.shift.process_auto_attendance()

		self.assertEqual(statuses(self.emp).get(SUNDAY), "Present")

	def test_working_day_checkin_is_still_marked(self):
		punch(self.emp, f"{WEDNESDAY} 08:00:00")
		punch(self.emp, f"{WEDNESDAY} 17:00:00")
		self.shift = auto_shift(SHIFT, last_sync_of_checkin=f"{add_days(WEDNESDAY, 1)} 23:00:00")

		self.shift.process_auto_attendance()

		self.assertEqual(statuses(self.emp).get(WEDNESDAY), "Present")


class TestPublicHolidayIsNotAbsent(AutoAttendanceCase):
	holidays = (FRIDAY,)

	def test_public_holiday_in_holiday_list_is_not_marked_absent(self):
		self.shift.process_auto_attendance()

		marked = statuses(self.emp)
		self.assertNotIn(FRIDAY, marked, "ngày lễ trong Holiday List bị chấm vắng")
		self.assertEqual(marked.get(THURSDAY), "Absent")


class TestResetSkippedCheckinsThroughAutoAttendance(AutoAttendanceCase):
	"""Nhận từ Task 7: fork kiểm `reset_skipped_checkins` qua `process_auto_attendance` (`test_shift_type.py`)."""

	def run_with_a_blocking_attendance(self, submit: bool):
		blocking = frappe.get_doc(
			{
				"doctype": "Attendance",
				"employee": self.emp,
				"attendance_date": WEDNESDAY,
				"company": default_company(),
				"status": "Present",
			}
		).insert()
		if submit:
			blocking.submit()
		logs = [punch(self.emp, f"{WEDNESDAY} 08:00:00"), punch(self.emp, f"{WEDNESDAY} 12:00:00")]
		self.shift = auto_shift(SHIFT, last_sync_of_checkin=f"{add_days(WEDNESDAY, 1)} 23:00:00")

		self.shift.process_auto_attendance()  # trùng ngày công có sẵn → lượt chấm bị bỏ qua

		self.assertEqual(self.skip_flags(logs), [1, 1])
		return blocking, logs

	def skip_flags(self, logs):
		return [frappe.db.get_value("Employee Checkin", log.name, "skip_auto_attendance") for log in logs]

	def test_reset_skip_auto_attendance_on_cancel(self):
		blocking, logs = self.run_with_a_blocking_attendance(submit=True)
		blocking.cancel()
		self.assertEqual(self.skip_flags(logs), [0, 0])

	def test_reset_skip_auto_attendance_on_delete(self):
		blocking, logs = self.run_with_a_blocking_attendance(submit=False)
		blocking.delete()
		self.assertEqual(self.skip_flags(logs), [0, 0])

	def test_the_next_run_marks_the_unstuck_checkins(self):
		blocking, logs = self.run_with_a_blocking_attendance(submit=True)
		blocking.cancel()

		self.shift.process_auto_attendance()

		attendance = frappe.db.get_value("Employee Checkin", logs[0].name, "attendance")
		self.assertTrue(attendance, "lượt chấm đã được bật lại phải gắn vào ngày công mới")


class TestHalfDayLeaveOtherHalf(AutoAttendanceCase):
	"""Fork `test_employee_checkin.test_modifying_half_day_attendance_when_checkins_are_absent` (HR chốt
	2026-07-28): nửa nghỉ theo đơn + nửa kia không lượt chấm = coi như đi làm."""

	def half_day_leave(self, date):
		company = default_company()
		frappe.get_doc(
			{
				"doctype": "Leave Allocation",
				"employee": self.emp,
				"leave_type": "Nghỉ phép năm",
				"from_date": "2099-01-01",
				"to_date": "2099-12-31",
				"new_leaves_allocated": 12,
				"company": company,
			}
		).submit()
		leave = frappe.get_doc(
			{
				"doctype": "Leave Application",
				"employee": self.emp,
				"company": company,
				"leave_type": "Nghỉ phép năm",
				"from_date": date,
				"to_date": date,
				"half_day": 1,
				"half_day_date": date,
				"custom_half_day_period": "Sáng",
				"status": "Approved",
			}
		)
		leave.insert()
		leave.submit()
		return frappe.db.get_value(
			"Attendance",
			{"employee": self.emp, "attendance_date": date, "docstatus": 1},
			["name", "status", "half_day_status", "modify_half_day_status"],
			as_dict=True,
		)

	def test_other_half_without_checkins_stays_present(self):
		day = self.half_day_leave(WEDNESDAY)
		self.assertEqual(
			(day.status, day.half_day_status, day.modify_half_day_status), ("Half Day", "Present", 1)
		)
		self.shift = auto_shift(SHIFT, last_sync_of_checkin=f"{add_days(WEDNESDAY, 1)} 23:00:00")

		self.shift.process_auto_attendance()

		after = frappe.db.get_value(
			"Attendance", day.name, ["half_day_status", "modify_half_day_status"], as_dict=True
		)
		self.assertEqual(after.half_day_status, "Present", "nửa kia bị ép Absent → phiếu lương trừ 0,5")
		self.assertEqual(after.modify_half_day_status, 1, "cờ phải còn để lượt chấm về sau gộp vào")

	def test_other_half_of_a_day_without_leave_is_still_forced_absent(self):
		"""Bất biến: Half Day KHÔNG có loại nghỉ vẫn đi đường gốc (ép nửa kia Absent khi thiếu lượt chấm)."""
		att = frappe.get_doc(
			{
				"doctype": "Attendance",
				"employee": self.emp,
				"attendance_date": WEDNESDAY,
				"company": default_company(),
				"status": "Half Day",
				"half_day_status": "Present",
				"shift": SHIFT,
			}
		).insert()
		att.submit()
		att.db_set("modify_half_day_status", 1)
		self.shift = auto_shift(SHIFT, last_sync_of_checkin=f"{add_days(WEDNESDAY, 1)} 23:00:00")

		self.shift.mark_absent_for_half_day_dates(self.emp)

		self.assertEqual(frappe.db.get_value("Attendance", att.name, "half_day_status"), "Absent")


class TestAutoAttendanceSkipsInactiveEmployees(PerTestRollback, FrappeTestCase):
	"""Auto-attendance chỉ chấm cho người ĐANG làm việc.

	Upstream mới chỉ trừ trạng thái `Inactive`, bỏ lọt `Left` và `Suspended` — người đã nghỉ việc
	vẫn bị chấm công (và bị chấm Vắng) hằng giờ nếu Shift Assignment của họ chưa bị đóng.

	Chép từ `hrms/hr/doctype/shift_type/test_shift_type.py` của fork `0c2e5de`, đổi import."""

	def setUp(self):
		self.shift = "VN Status Shift (test)"
		if not frappe.db.exists("Shift Type", self.shift):
			frappe.get_doc(
				{
					"doctype": "Shift Type",
					"__newname": self.shift,
					"start_time": "08:00:00",
					"end_time": "17:30:00",
					"enable_auto_attendance": 1,
				}
			).insert()

	def mk_employee(self, ten, status):
		from erpnext.setup.doctype.employee.test_employee import make_employee

		name = make_employee(f"{ten}@shiftstatus.test", company=default_company())
		frappe.db.set_value("Employee", name, {"status": status, "default_shift": self.shift})
		return name

	def assigned(self):
		return set(frappe.get_doc("Shift Type", self.shift).get_assigned_employees("2098-01-01", True))

	def test_active_employee_is_processed(self):
		self.assertIn(self.mk_employee("st_active", "Active"), self.assigned())

	def test_inactive_employee_is_skipped(self):
		self.assertNotIn(self.mk_employee("st_inactive", "Inactive"), self.assigned())

	def test_employee_who_left_is_skipped(self):
		self.assertNotIn(
			self.mk_employee("st_left", "Left"), self.assigned(), "người đã nghỉ việc không được chấm công"
		)

	def test_suspended_employee_is_skipped(self):
		self.assertNotIn(
			self.mk_employee("st_susp", "Suspended"),
			self.assigned(),
			"người bị đình chỉ không được chấm công",
		)

	def assign_shift(self, employee):
		"""Gán ca qua Shift Assignment — đường đi thật của nhân viên có ca riêng."""
		frappe.get_doc(
			{
				"doctype": "Shift Assignment",
				"employee": employee,
				"shift_type": self.shift,
				"start_date": "2098-01-01",
				"company": frappe.db.get_value("Employee", employee, "company"),
			}
		).insert().submit()

	def test_employee_who_left_is_skipped_even_with_an_open_shift_assignment(self):
		"""Lỗ hổng thật: `get_assigned_employees` lọc `status` của SHIFT ASSIGNMENT chứ không phải của
		NHÂN VIÊN, và chỉ trừ mỗi `Inactive`. Người đã nghỉ việc mà phân ca chưa đóng vẫn bị chấm."""
		emp = self.mk_employee("st_left_assigned", "Left")
		frappe.db.set_value("Employee", emp, "default_shift", None)
		self.assign_shift(emp)
		self.assertNotIn(emp, self.assigned())

	def test_suspended_employee_is_skipped_even_with_an_open_shift_assignment(self):
		emp = self.mk_employee("st_susp_assigned", "Suspended")
		frappe.db.set_value("Employee", emp, "default_shift", None)
		self.assign_shift(emp)
		self.assertNotIn(emp, self.assigned())

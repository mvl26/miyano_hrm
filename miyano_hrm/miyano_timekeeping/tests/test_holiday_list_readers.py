# Copyright (c) 2026, Miyano Việt Nam.
"""Hàm của `hrms` 15.64 đọc Holiday List mà fork đã vá (inventory mục 4, các dòng task 6).

Holiday List trên production không còn thứ Bảy, Chủ nhật: patch `remove_weekly_off_from_holiday_list`
của fork đã chạy (spec mục 5.8). Lịch tuần nằm ở Shift Type `custom_working_days` và Work Calendar
Settings. Mỗi hàm dưới đây, để nguyên như `hrms` gốc, chỉ thấy ngày lễ. Bản tách thay chúng bằng
`CorePatch` (`miyano_hrm/core_patches.py`) hoặc `override_whitelisted_methods` để hỏi `work_schedule`,
đúng như fork.

Phần chung với fork nằm ở `miyano_hrm/tests/test_work_calendar_integration.py`. File này thêm ca mà fork
không có test riêng: đơn nghỉ bắc qua cuối tuần, calendar của Đơn nghỉ, template upload, quyền của hai
endpoint override, và bản chụp mã nguồn hàm gốc mà override thay thế.
"""

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import getdate

from miyano_hrm import core_patches
from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.vn_test_utils import call_endpoint, use_reader_language
from miyano_hrm.tests.work_calendar_fixture import ALL_WEEK, COMPANY_HOLIDAY, build_scenario, ensure_shift

# Tháng 6/2027 của bộ dựng cảnh: ca hành chính T2-T6, lễ riêng công ty thứ Tư 16/06.
FRIDAY, SATURDAY, SUNDAY, MONDAY = "2027-06-11", "2027-06-12", "2027-06-13", "2027-06-14"
TUESDAY = "2027-06-15"
JUNE = ("2027-06-01", "2027-06-30")

# sha256 của mã nguồn hàm `hrms` 16.60.3 (nhánh fix/loi-v16) mà `override_whitelisted_methods` của app thay thế. v16 đổi
# `get_unmarked_days`: thêm chú thích kiểu và đọc Holiday List theo khoảng ngày; override đọc lịch tuần nên không gộp. Override
# chép cả thân hàm gốc (kể cả kiểm quyền) cộng phần sửa của fork; nâng `hrms` mà hàm gốc đổi thì test
# đỏ: đọc lại hàm gốc, chép phần mới sang override, rồi cập nhật mã băm.
OVERRIDDEN_UPSTREAM = {
	"hrms.api.get_holidays_for_employee": (
		"miyano_hrm.miyano_timekeeping.work_calendar_api.get_holidays_for_employee",
		"4a914ba4b87ebfdd0576668cd43d8b33b51d9bd18a3542cab2378e9ec1cbf3ed",
	),
	"hrms.hr.doctype.attendance.attendance.get_unmarked_days": (
		"miyano_hrm.miyano_timekeeping.work_calendar_api.get_unmarked_days",
		"aee2bdbe0e08b94c0707369154489b0d8df73a84c00f748da57ddce005a1decb",
	),
}


class HolidayReadersBase(PerTestRollback, FrappeTestCase):
	def setUp(self):
		core_patches.apply()
		self.scenario = build_scenario()
		self.employee = self.scenario.employees["A"]
		# đúng như production: Holiday List chỉ có ngày lễ
		self.assertEqual(
			frappe.db.count("Holiday", {"parent": self.scenario.holiday_list, "weekly_off": 1}), 0
		)

	def as_user(self, user):
		frappe.set_user(user)
		self.addCleanup(frappe.set_user, "Administrator")


class TestLeaveDays(HolidayReadersBase):
	"""`leave_application.get_holidays` (CorePatch): số ngày bị trừ khỏi đơn nghỉ."""

	def leave_type(self) -> str:
		name = "_Test VN Nghỉ trừ ngày nghỉ"
		if not frappe.db.exists("Leave Type", name):
			frappe.get_doc(
				{"doctype": "Leave Type", "leave_type_name": name, "include_holiday": 0, "is_lwp": 1}
			).insert(ignore_permissions=True)
		return name

	def leave_days(self, from_date, to_date) -> float:
		# hàm mà `LeaveApplication.validate_balance_leaves` dùng để ra `total_leave_days`
		from hrms.hr.doctype.leave_application.leave_application import get_number_of_leave_days

		return get_number_of_leave_days(self.employee, self.leave_type(), from_date, to_date)

	def test_leave_spanning_weekend_excludes_rest_days(self):
		"""Holiday List không có thứ Bảy, Chủ nhật. Đơn nghỉ thứ Sáu tới thứ Hai tính 2 ngày, không phải 4."""
		self.assertFalse(
			frappe.db.exists("Holiday", {"parent": self.scenario.holiday_list, "holiday_date": SATURDAY})
		)
		self.assertEqual(self.leave_days(FRIDAY, MONDAY), 2)

	def test_public_holiday_inside_a_leave_is_not_charged(self):
		"""T2 14/06 tới T6 18/06 có lễ công ty thứ Tư 16/06: 4 ngày phép."""
		self.assertEqual(self.leave_days(MONDAY, "2027-06-18"), 4)

	def test_six_day_shift_is_charged_for_saturday(self):
		"""Lịch tuần theo CA: người làm T2-T7 nghỉ từ thứ Sáu tới thứ Hai thì thứ Bảy là ngày phép."""
		from hrms.hr.doctype.leave_application.leave_application import get_number_of_leave_days

		six_day = self.scenario.employees["B"]
		self.assertEqual(get_number_of_leave_days(six_day, self.leave_type(), FRIDAY, MONDAY), 3)

	def test_leave_calendar_shows_rest_days_and_names_holidays(self):
		"""Calendar của Đơn nghỉ: không thấy cuối tuần thì người xin nghỉ dễ chọn nhầm khoảng."""
		from hrms.hr.doctype.leave_application.leave_application import add_holidays

		events = []
		add_holidays(events, *JUNE, self.employee, self.scenario.company)
		titles = {getdate(e["from_date"]): e["title"] for e in events}
		self.assertIn(getdate(SATURDAY), titles)
		self.assertIn(getdate(COMPANY_HOLIDAY), titles)
		self.assertNotIn(getdate(TUESDAY), titles)
		self.assertNotEqual(titles[getdate(SATURDAY)], titles[getdate(COMPANY_HOLIDAY)])

	def test_reader_tells_public_holidays_from_rest_days(self):
		"""Ngày lễ có lương nên lịch gọi tên riêng. Tiếng Việt và tiếng Nhật dịch cả "Holiday" lẫn "Day Off" là một chữ."""
		from hrms.hr.doctype.attendance.attendance import add_holidays as attendance_holidays
		from hrms.hr.doctype.leave_application.leave_application import add_holidays as leave_holidays

		for lang in ("vi", "ja"):
			use_reader_language(self, lang)
			events = []
			leave_holidays(events, *JUNE, self.employee, self.scenario.company)
			titles = {getdate(e["from_date"]): e["title"] for e in events}
			self.assertNotEqual(titles[getdate(SATURDAY)], titles[getdate(COMPANY_HOLIDAY)], lang)
			events = []
			attendance_holidays(events, *JUNE, self.employee)
			titles = {getdate(e["attendance_date"]): e["title"] for e in events}
			self.assertNotEqual(titles[getdate(SATURDAY)], titles[getdate(COMPANY_HOLIDAY)], lang)


class TestPwaAttendanceCalendar(HolidayReadersBase):
	"""`api.get_holidays_for_calendar` (CorePatch) qua endpoint PWA `get_attendance_calendar_events`."""

	def test_pwa_calendar_events_mark_rest_days(self):
		from hrms.api import get_attendance_calendar_events

		self.as_user(frappe.db.get_value("Employee", self.employee, "user_id"))
		events = get_attendance_calendar_events(*JUNE)
		self.assertEqual(events.get(SATURDAY), "Holiday")
		self.assertEqual(events.get(COMPANY_HOLIDAY), "Holiday")
		self.assertNotIn(TUESDAY, events)


class TestUpcomingHolidays(HolidayReadersBase):
	"""`api.get_holidays_for_employee` (override): ngày LỄ sắp tới của PWA, theo lịch của năm hiện tại."""

	def test_upcoming_holidays_follow_the_year_of_today(self):
		"""Mỗi năm một Holiday List: nhân viên còn trỏ list 2027 thì hôm nay vẫn phải đọc list năm nay."""
		today = getdate()
		this_year = f"VN {self.scenario.company} {today.year}"
		if frappe.db.exists("Holiday List", this_year):
			frappe.delete_doc("Holiday List", this_year, force=True, ignore_permissions=True)
		frappe.get_doc(
			{
				"doctype": "Holiday List",
				"holiday_list_name": this_year,
				"from_date": f"{today.year}-01-01",
				"to_date": f"{today.year}-12-31",
				"holidays": [{"holiday_date": f"{today.year}-01-01", "description": "Tết Dương lịch"}],
			}
		).insert(ignore_permissions=True)

		holidays = call_endpoint("hrms.api.get_holidays_for_employee", employee=self.employee)
		self.assertEqual([getdate(h["holiday_date"]) for h in holidays], [getdate(f"{today.year}-01-01")])

	def test_upcoming_holidays_still_check_employee_permission(self):
		"""Kiểm quyền của `hrms` 15.64 phải đi theo sang override."""
		self.as_user("Guest")
		with self.assertRaises(frappe.PermissionError):
			call_endpoint("hrms.api.get_holidays_for_employee", employee=self.employee)


class TestUnmarkedDaysEndpoint(HolidayReadersBase):
	"""`attendance.get_unmarked_days` (override): hộp thoại *Mark Attendance*."""

	def test_unmarked_days_still_check_employee_permission(self):
		self.as_user("Guest")
		with self.assertRaises(frappe.PermissionError):
			call_endpoint(
				"hrms.hr.doctype.attendance.attendance.get_unmarked_days",
				employee=self.employee,
				from_date=JUNE[0],
				to_date=JUNE[1],
				exclude_holidays=1,
			)

	def test_without_exclude_holidays_every_unmarked_day_is_listed(self):
		days = call_endpoint(
			"hrms.hr.doctype.attendance.attendance.get_unmarked_days",
			employee=self.employee,
			from_date=JUNE[0],
			to_date=JUNE[1],
		)
		self.assertEqual(len(days), 30)


class TestEmployeesWorkingOnAHoliday(HolidayReadersBase):
	"""Report chuẩn `Employees working on a holiday` (CorePatch `get_columns`, `get_data`).

	Viết lại `test_employees_working_on_a_holiday.py` mà fork sửa trong `hrms`: lịch tuần theo ca của
	từng người, Holiday List chỉ có ngày lễ, cột cuối gọi tên loại ngày.
	"""

	def make_shift_with_day_off(self, day_off: str) -> str:
		return ensure_shift(f"_Test WOH {day_off} Off", [d for d in ALL_WEEK if d != day_off])

	def mark(self, employee, day, status="Present"):
		att = frappe.get_doc(
			{
				"doctype": "Attendance",
				"employee": employee,
				"attendance_date": getdate(day),
				"company": self.scenario.company,
				"status": status,
			}
		)
		att.flags.ignore_validate = True
		att.insert(ignore_permissions=True)
		att.submit()

	def run_report(self):
		from hrms.hr.report.employees_working_on_a_holiday.employees_working_on_a_holiday import execute

		filters = frappe._dict(company=self.scenario.company, from_date=JUNE[0], to_date=JUNE[1])
		return execute(filters)

	def test_column_names_the_kind_of_day(self):
		columns, _data = self.run_report()
		self.assertEqual(columns[-1]["label"], "Day Type")

	def test_status_column_follows_the_reader_language(self):
		"""Cột Status là kiểu Data: Desk không dịch, report phải tự dịch."""
		employee = self.scenario.employees["C"]
		self.mark(employee, COMPANY_HOLIDAY, status="Work From Home")

		use_reader_language(self, "vi")
		_columns, data = self.run_report()

		self.assertIn((employee, "Làm việc tại nhà"), {(r[0], r[3]) for r in data})

	def test_report_follows_each_employees_shift(self):
		emp_sun, emp_mon, emp_tue = (self.scenario.employees[k] for k in ("A", "B", "C"))
		for employee, day_off in ((emp_sun, "Sunday"), (emp_mon, "Monday"), (emp_tue, "Tuesday")):
			frappe.db.set_value(
				"Employee",
				employee,
				"default_shift",
				self.make_shift_with_day_off(day_off),
				update_modified=False,
			)
		frappe.clear_cache(doctype="Employee")

		# đi làm đúng ngày nghỉ tuần của mình
		self.mark(emp_sun, SUNDAY)
		self.mark(emp_mon, MONDAY)
		self.mark(emp_tue, TUESDAY)
		# đi làm ngày lễ (thứ Tư là ngày làm việc của cả ba ca)
		self.mark(emp_tue, COMPANY_HOLIDAY)
		# ngày làm việc bình thường của từng người: không vào báo cáo
		self.mark(emp_sun, MONDAY)
		self.mark(emp_mon, SUNDAY)
		self.mark(emp_tue, MONDAY)
		# vắng ngày nghỉ thì không phải "đi làm ngày nghỉ"
		self.mark(emp_sun, SATURDAY, status="Absent")

		_columns, data = self.run_report()
		mine = {(r[0], getdate(r[2]), r[4]) for r in data if r[0] in (emp_sun, emp_mon, emp_tue)}
		self.assertEqual(
			mine,
			{
				(emp_sun, getdate(SUNDAY), "Weekend Off"),
				(emp_mon, getdate(MONDAY), "Weekend Off"),
				(emp_tue, getdate(TUESDAY), "Weekend Off"),
				(emp_tue, getdate(COMPANY_HOLIDAY), "Public Holiday"),
			},
		)


# Bản vá `CorePatch` của Task 6: mỗi hàm "fork đã vá" ở mục Holiday List của inventory mà còn được gọi
# trong Python. Mã băm và việc áp được kiểm chung ở `test_core_patches`; hành vi ở các test bên trên.
# hrms v16 bỏ Upload Attendance nên hai bản vá của nó (`upload_attendance_*`) cũng bỏ (HRM-05).
TASK6_CORE_PATCHES = {
	"api_get_holidays_for_calendar": "hrms.api.get_holidays_for_calendar",
	"attendance_add_holidays": "hrms.hr.doctype.attendance.attendance.add_holidays",
	"leave_application_get_holidays": "hrms.hr.doctype.leave_application.leave_application.get_holidays",
	"leave_application_add_holidays": "hrms.hr.doctype.leave_application.leave_application.add_holidays",
	"employees_working_on_a_holiday_get_columns": (
		"hrms.hr.report.employees_working_on_a_holiday.employees_working_on_a_holiday.get_columns"
	),
	"employees_working_on_a_holiday_get_data": (
		"hrms.hr.report.employees_working_on_a_holiday.employees_working_on_a_holiday.get_data"
	),
}


class TestHolidayCorePatchesApplied(FrappeTestCase):
	def test_every_task6_patch_is_registered_and_applied(self):
		core_patches.apply()
		registered = {p.key: f"{p.module}.{p.attr}" for p in core_patches.PATCHES}
		for key, target in TASK6_CORE_PATCHES.items():
			self.assertEqual(registered.get(key), target, key)
			self.assertEqual(getattr(frappe.get_attr(target), "_miyano_core_patch", None), key, key)
		self.assertEqual(core_patches.FAILED, {})

	def test_patched_leave_get_holidays_stays_whitelisted(self):
		"""Bản vá biên dịch lại cả decorator: endpoint vẫn gọi được qua `/api/method`."""
		core_patches.apply()
		frappe.is_whitelisted(
			frappe.get_attr("hrms.hr.doctype.leave_application.leave_application.get_holidays")
		)


class TestOverridesTrackUpstream(FrappeTestCase):
	"""`override_whitelisted_methods` không có mã băm như `CorePatch`, nên chụp ở đây."""

	def test_overrides_are_wired(self):
		overrides = frappe.get_hooks("override_whitelisted_methods", app_name="miyano_hrm")
		for original, (override, _sha) in OVERRIDDEN_UPSTREAM.items():
			self.assertEqual(overrides.get(original), [override], original)

	def test_overridden_upstream_functions_are_unchanged(self):
		for original, (_override, sha) in OVERRIDDEN_UPSTREAM.items():
			self.assertEqual(core_patches.source_hash(frappe.get_attr(original)), sha, original)

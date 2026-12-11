# Copyright (c) 2026, Miyano Việt Nam.
"""Lớp `Attendance Request` của Miyano (`MiyanoAttendanceRequest`) ghép với `hrms` 15.64 (Task 11).

Fork `0c2e5de` sửa lớp `AttendanceRequest` của 15.51; 15.64 đổi lớp đó khá nhiều (dò ca theo ngày, ghi ca lên
ngày công, đơn nửa ngày trên ngày có đơn nghỉ nửa ngày). File này kiểm phần GHÉP mà test của fork không có:

- lịch tuần tách khỏi Holiday List (spec mục 5.8): `get_shifts_by_date` (mới ở 15.64), `should_mark_attendance`,
  `get_attendance_warnings` hỏi `work_schedule.is_working_day` chứ không hỏi `is_holiday` của `erpnext`
  (Holiday List trên production không có thứ Bảy, Chủ nhật);
- `test_attendance_request.py` của fork: dải chỉ gồm ngày nghỉ tuần bị từ chối vì không có gì để chấm, không phải
  vì trùng đơn;
- phần 15.64 giữ lại: ca tự điền từ phân ca, ngày công chưa có ca nhận ca của đơn khi đơn ghi lên nó;
- một ngày công một người, không xét ca (fork, C-T11-1, `docs/cho-nguoi-dung.md` Q-T11-1): đơn tìm ngày công của
  ngày đó dù ngày công thuộc ca khác (15.64 chỉ khớp cùng ca hoặc không ca, vẫn được ưu tiên), và đơn trùng bị chặn
  dù đơn cũ khác ca hoặc không ghi ca (15.64 chỉ chặn cùng ca);
- luật đơn nghỉ của fork: ngày có đơn nghỉ nửa ngày chỉ cho buổi CÒN LẠI (`works_other_half_of_leave`), kể cả
  khi dò ca;
- script form (`doctype_js`): nửa ngày chỉ dành cho đơn một ngày, ngày nửa buổi = Từ ngày.

Dữ liệu: bộ dựng cảnh 2027 (`work_calendar_fixture.build_scenario`): ca hành chính T2-T6, ca sáu ngày T2-T7,
Holiday List chỉ có ngày lễ, lễ riêng công ty thứ Tư 16/06/2027.
"""

import json
import shutil
import subprocess

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import getdate
from hrms.hr.doctype.attendance_request.attendance_request import (
	AttendanceRequest,
	OverlappingAttendanceRequestError,
)

from miyano_hrm import core_patches
from miyano_hrm.overrides.attendance_request import MiyanoAttendanceRequest
from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.vn_test_utils import use_fixed_approver
from miyano_hrm.tests.work_calendar_fixture import (
	ALL_WEEK,
	COMPANY_HOLIDAY,
	build_scenario,
	set_weekday_rows,
)

OVERRIDE = "miyano_hrm.overrides.attendance_request.MiyanoAttendanceRequest"

# Tuần 07-13/06/2027 của bộ dựng cảnh.
FRIDAY, SATURDAY, SUNDAY, MONDAY = (
	getdate(d) for d in ("2027-06-11", "2027-06-12", "2027-06-13", "2027-06-14")
)
TUESDAY, THURSDAY = getdate("2027-06-15"), getdate("2027-06-17")

# sha256 trên `hrms` 16.60.3 (giống v15.64.12) của phương thức gốc mà lớp con chép thân rồi sửa (hoặc thay hẳn). Nâng `hrms` mà
# một phương thức đổi thì test đỏ: đọc lại bản gốc, chép phần mới sang lớp con, rồi cập nhật mã băm.
UPSTREAM_METHODS = {
	"validate": "0c48266705d3be476a74225081f65824c957c8e160f7828563acff4c16455634",
	"validate_half_day": "e611968e59fb253c87be21917ce091d458e9f971efd61bdcdc5607351c15d245",
	"get_shifts_by_date": "2513a298ae6a7e91a92cd98b6dd26d0ca50e9c2cf9c2b0078c33da321034decd",
	"on_cancel": "dc50562ab84855b89c56e0733626b2b3746bac158e231dbb75e315b1669cc06d",
	"create_or_update_attendance": "531a9a0a0a26d642b47d3bf653590a61aadf27fc2077c2917e84505e05642bf0",
	"should_mark_attendance": "b2fc507b6612e2bcdd85fbabf4fe21c6d4525fecf9a7907428bedccd3d2c6af2",
	"has_leave_record": "5eae2879bc924cbd4c2e7eb79806c9a4404dbe48eb6df5bdee29784c3798a780",
	"status_unchanged": "404b51bd8466639acfb3ccd966a0fc15dcb09f01549039ae4d7b13dd3e2a7273",
	"get_attendance_warnings": "c061d9d8547329f2a2bc8de3336b0c698afc4d5b50e6d77a2a67cd95cdd876aa",
	# lớp con gọi bản gốc (`super()`, khớp theo ca của 15.64) rồi mới rơi về luật fork
	"get_attendance_doc": "e5f58405ccf114f1b523a581dec93b5b43da01cf590bd9f718a033cfd45b2106",
	# lớp con thay bằng bản fork (15.51): 15.64 chỉ thêm bộ lọc ca
	"validate_request_overlap": "f1ab13883e022a20d9fe90e19814958bd00ab856690395b6172afd56ac7042d3",
	# không chép, nhưng gọi phương thức của lớp con (hoặc lớp con gọi nó) nên đổi là phải xem lại
	"validate_shifts": "9181395d2eff957dd061aa80648706bb1f995d3c12ddbe318fdce6dd8cfb06e1",
	"onload": "848fe72f32bf2e7541c83f02d3d0f5357b6590f579b1d523573c64e63a89e966",
	"validate_no_attendance_to_create": "8b228ce2d82a47f7937bb10aadc879ede608f8c321510adbd03f188ffc5099aa",
	"throw_overlap_error": "6b9f590a7b4c19701dc96c7f2b7624b78588f6fcc75556b0fc8345b3da0e9587",
}


class TestAttendanceRequestOverride(FrappeTestCase):
	def test_hook_points_at_the_miyano_class(self):
		self.assertEqual(
			frappe.get_hooks("override_doctype_class", app_name="miyano_hrm").get("Attendance Request"),
			[OVERRIDE],
		)
		self.assertEqual(frappe.get_hooks("override_doctype_class").get("Attendance Request"), [OVERRIDE])
		self.assertIsInstance(frappe.get_doc({"doctype": "Attendance Request"}), MiyanoAttendanceRequest)
		self.assertTrue(issubclass(MiyanoAttendanceRequest, AttendanceRequest))

	def test_upstream_methods_the_override_builds_on_are_unchanged(self):
		for name, sha in UPSTREAM_METHODS.items():
			self.assertEqual(core_patches.source_hash(vars(AttendanceRequest)[name]), sha, name)

	def test_no_helper_name_starts_with_an_underscore(self):
		"""CLAUDE.md: phương thức Document bắt đầu bằng `_` là bẫy; lớp con không định nghĩa tên như vậy."""
		# chỉ xét phương thức: frappe v16 tự gắn cờ `_computed_ct_props_updated` lên lớp Document
		own = [
			n
			for n, v in vars(MiyanoAttendanceRequest).items()
			if n.startswith("_") and not n.startswith("__") and (callable(v) or isinstance(v, property))
		]
		self.assertEqual(own, [])

	def test_the_warnings_the_form_asks_for_are_still_whitelisted(self):
		"""Form gọi `frm.call("get_attendance_warnings")`: phương thức chép sang lớp con phải còn whitelist."""
		frappe.is_whitelisted(MiyanoAttendanceRequest.get_attendance_warnings)


class ScenarioCase(PerTestRollback, FrappeTestCase):
	def setUp(self):
		self.scenario = build_scenario()
		# người duyệt cố định của production là một User chỉ có trên production, mà đơn mới giao ToDo cho người
		# duyệt: tắt luật đó (Task 16)
		use_fixed_approver(self, None)
		self.office = self.scenario.employees["A"]  # ca hành chính T2-T6
		self.six_day = self.scenario.employees["B"]  # ca T2-T7
		# đúng như production: Holiday List không có dòng nghỉ tuần
		self.assertEqual(
			frappe.db.count("Holiday", {"parent": self.scenario.holiday_list, "weekly_off": 1}), 0
		)

	def request(self, employee, from_date, to_date, reason="Work From Home", **values):
		return frappe.get_doc(
			{
				"doctype": "Attendance Request",
				"employee": employee,
				"company": self.scenario.company,
				"from_date": from_date,
				"to_date": to_date,
				"reason": reason,
				**values,
			}
		)

	def marked_days(self, request):
		return sorted(
			getdate(d)
			for d in frappe.get_all(
				"Attendance", {"attendance_request": request.name, "docstatus": 1}, pluck="attendance_date"
			)
		)


class TestRestDaysFromWorkSchedule(ScenarioCase):
	"""Ba chỗ 15.64 gọi `is_holiday` của `erpnext` hỏi lịch tuần + ngày lễ (`work_schedule`), như fork."""

	def test_request_spanning_weekend_skips_rest_days(self):
		"""Thứ Sáu tới thứ Hai, WFH, không tick "Gồm ngày không phải đi làm": chỉ thứ Sáu và thứ Hai có ngày công,
		và chỉ hai ngày đó được dò ca (`get_shifts_by_date`, mới ở 15.64)."""
		request = self.request(self.office, FRIDAY, MONDAY, include_holidays=0)
		request.insert()

		shifts_by_date, allowed = request.get_shifts_by_date()
		self.assertEqual(sorted(shifts_by_date), [FRIDAY, MONDAY])
		self.assertEqual(shifts_by_date[FRIDAY], {self.scenario.shifts["office"]})
		self.assertEqual(allowed, {self.scenario.shifts["office"]})

		request.submit()
		self.assertEqual(self.marked_days(request), [FRIDAY, MONDAY])

	def test_ticking_non_working_days_marks_the_weekend_too(self):
		"""Đối chứng: tick "Gồm ngày không phải đi làm" thì cả bốn ngày được dò ca và có ngày công."""
		request = self.request(self.office, FRIDAY, MONDAY, include_holidays=1)
		request.insert()
		self.assertEqual(sorted(request.get_shifts_by_date()[0]), [FRIDAY, SATURDAY, SUNDAY, MONDAY])

		request.submit()
		self.assertEqual(self.marked_days(request), [FRIDAY, SATURDAY, SUNDAY, MONDAY])

	def test_the_weekly_schedule_is_per_shift(self):
		"""Người làm ca T2-T7 có thứ Bảy là ngày làm việc: đơn thứ Sáu tới thứ Hai chấm thứ Bảy."""
		request = self.request(self.six_day, FRIDAY, MONDAY)
		request.insert()
		self.assertEqual(sorted(request.get_shifts_by_date()[0]), [FRIDAY, SATURDAY, MONDAY])

		request.submit()
		self.assertEqual(self.marked_days(request), [FRIDAY, SATURDAY, MONDAY])

	def test_a_public_holiday_is_skipped(self):
		"""Lễ riêng công ty thứ Tư 16/06: đơn thứ Ba tới thứ Năm chỉ chấm thứ Ba và thứ Năm."""
		request = self.request(self.office, TUESDAY, THURSDAY)
		request.insert()
		self.assertNotIn(getdate(COMPANY_HOLIDAY), request.get_shifts_by_date()[0])

		request.submit()
		self.assertEqual(self.marked_days(request), [TUESDAY, THURSDAY])

	def test_the_form_warns_that_the_weekend_is_skipped(self):
		request = self.request(self.office, FRIDAY, MONDAY)
		warnings = {getdate(w["date"]): (w["reason"], w["action"]) for w in request.get_attendance_warnings()}
		self.assertEqual(warnings, {SATURDAY: ("Holiday", "Skip"), SUNDAY: ("Holiday", "Skip")})

	def test_rest_days_only_request_is_rejected_not_an_overlap(self):
		"""Fork `test_attendance_request.py`: dải chỉ gồm T7-CN (ngoài lịch tuần) không trùng đơn nào; bị từ chối
		vì không có ngày công nào để tạo."""
		with self.assertRaises(frappe.ValidationError) as rejected:
			self.request(self.office, SATURDAY, SUNDAY, reason="On Duty").insert()
		self.assertNotIsInstance(rejected.exception, OverlappingAttendanceRequestError)


class TestUpstreamShiftsStillWork(ScenarioCase):
	"""Phần 15.64 thêm vào lớp vẫn chạy trên lớp của Miyano."""

	def test_the_shift_is_filled_from_the_employee_schedule(self):
		request = self.request(self.office, FRIDAY, MONDAY)
		request.insert()
		self.assertEqual(request.shift, self.scenario.shifts["office"])

	def test_a_day_without_a_shift_takes_the_shift_of_the_request(self):
		"""15.64: ngày công chưa có ca nhận ca của đơn khi đơn ghi lên nó, để đơn của ca khác không khớp lại."""
		absent = frappe.get_doc(
			{
				"doctype": "Attendance",
				"employee": self.office,
				"company": self.scenario.company,
				"attendance_date": FRIDAY,
				"status": "Absent",
			}
		).insert()
		absent.submit()
		frappe.db.set_value("Attendance", absent.name, "shift", None, update_modified=False)

		request = self.request(self.office, FRIDAY, FRIDAY)
		request.insert()
		request.submit()

		day = frappe.db.get_value(
			"Attendance", absent.name, ["status", "shift", "attendance_request"], as_dict=True
		)
		self.assertEqual(day.status, "Work From Home")
		self.assertEqual(day.shift, self.scenario.shifts["office"])
		self.assertEqual(day.attendance_request, request.name)


class TestOneAttendancePerDayRegardlessOfShift(ScenarioCase):
	"""Fork (production): một người một ngày công; đơn tìm ngày công và đơn trùng KHÔNG xét ca (C-T11-1, Q-T11-1).

	15.64 chỉ khớp ngày công có ca trống hoặc cùng ca với đơn (`get_attendance_doc`), chỉ chặn đơn trùng CÙNG ca
	(`validate_request_overlap`), mà đơn mới lại luôn được tự điền ca. Ngày công thuộc ca khác (ngày tự sinh của
	người miễn chấm công theo ca mặc định, trong khi phân ca là ca khác) thì đơn không thấy: không cảnh báo ghi đè,
	và lúc duyệt sinh ngày công thứ hai (hoặc lỗi trùng ca, không duyệt được). Đơn cũ không ghi ca (đa số đơn trên
	production, 15.51 không tự điền ca) thì không chặn đơn mới cùng ngày. Lớp của Miyano: ưu tiên khớp của 15.64,
	không có thì nhận ngày công bất kỳ chưa huỷ của ngày đó (fork); đơn trùng bị chặn dù khác ca hay không ca."""

	NIGHT_SHIFT = "_Test T11 Ca Toi"

	def assign(self, employee, shift, date):
		doc = frappe.get_doc(
			{
				"doctype": "Shift Assignment",
				"employee": employee,
				"shift_type": shift,
				"start_date": date,
				"end_date": date,
				"status": "Active",
				"company": self.scenario.company,
			}
		)
		doc.insert()
		doc.submit()

	def days(self, employee, date):
		return frappe.get_all(
			"Attendance",
			{"employee": employee, "attendance_date": date, "docstatus": ("<", 2)},
			["name", "shift", "status", "attendance_request"],
		)

	def absent_day(self, employee, date, shift):
		day = frappe.get_doc(
			{
				"doctype": "Attendance",
				"employee": employee,
				"company": self.scenario.company,
				"attendance_date": date,
				"shift": shift,
				"status": "Absent",
			}
		).insert()
		day.submit()
		return day.name

	def night_shift(self):
		"""Ca không chồng giờ với ca hành chính (08:00-17:00), để một ngày có được hai ngày công theo 15.64."""
		if not frappe.db.exists("Shift Type", self.NIGHT_SHIFT):
			frappe.get_doc(
				{
					"doctype": "Shift Type",
					"__newname": self.NIGHT_SHIFT,
					"start_time": "18:00:00",
					"end_time": "22:00:00",
				}
			).insert(ignore_permissions=True)
		set_weekday_rows(self.NIGHT_SHIFT, "Shift Type", "custom_working_days", ALL_WEEK)
		return self.NIGHT_SHIFT

	def test_request_lands_on_the_exempt_day_of_the_default_shift(self):
		"""Người miễn chấm công: ngày tự sinh theo ca mặc định (ca hành chính), phân ca của ngày đó là ca sáu ngày →
		đơn tự điền ca sáu ngày. Đơn vẫn ghi lên ngày tự sinh: cảnh báo ghi đè, duyệt được, không có ngày công thứ
		hai, ngày công giữ ca của nó."""
		from miyano_hrm.miyano_timekeeping.attendance_exempt import ensure_full_day

		exempt = self.scenario.employees["D"]  # miễn chấm công, ca mặc định = ca hành chính
		office, six_day = self.scenario.shifts["office"], self.scenario.shifts["six_day"]
		self.assign(exempt, six_day, FRIDAY)
		generated = ensure_full_day(exempt, FRIDAY)
		self.assertEqual(frappe.db.get_value("Attendance", generated, "shift"), office)

		request = self.request(exempt, FRIDAY, FRIDAY, reason="On Duty")
		request.insert()
		self.assertEqual(request.shift, six_day, "kịch bản: đơn tự điền ca khác ca của ngày tự sinh")
		self.assertEqual(request.get_attendance_doc(FRIDAY).name, generated)
		self.assertEqual(
			[(w["reason"], w.get("record")) for w in request.get_attendance_warnings()],
			[("Attendance already marked", generated)],
		)

		request.submit()
		days = self.days(exempt, FRIDAY)
		self.assertEqual(len(days), 1, "đơn sinh ngày công thứ hai cho cùng ngày")
		self.assertEqual((days[0].name, days[0].shift), (generated, office))
		self.assertEqual(days[0].attendance_request, request.name)

	def test_a_day_of_the_same_shift_is_still_preferred(self):
		"""15.64 giữ lại: ngày có hai ngày công của hai ca không chồng giờ thì đơn ghi lên ngày công cùng ca với đơn,
		không lên ngày công bất kỳ."""
		office, night = self.scenario.shifts["office"], self.night_shift()
		office_day = self.absent_day(self.office, FRIDAY, office)
		night_day = self.absent_day(self.office, FRIDAY, night)
		self.assign(self.office, night, FRIDAY)

		request = self.request(self.office, FRIDAY, FRIDAY)
		request.insert()
		self.assertEqual(request.shift, night)
		self.assertEqual(request.get_attendance_doc(FRIDAY).name, night_day)

		request.submit()
		self.assertEqual(frappe.db.get_value("Attendance", night_day, "status"), "Work From Home")
		self.assertEqual(frappe.db.get_value("Attendance", office_day, "status"), "Absent")

	def older_request(self, shift):
		"""Đơn nháp Thứ Sáu-Thứ Hai của nhân viên ca hành chính; `shift` ghi thẳng như dữ liệu cũ của production."""
		older = self.request(self.office, FRIDAY, MONDAY)
		older.insert()
		frappe.db.set_value("Attendance Request", older.name, "shift", shift, update_modified=False)
		return older

	def assert_new_request_is_an_overlap(self):
		request = self.request(self.office, MONDAY, MONDAY)
		request.validate_shifts()
		self.assertEqual(request.shift, self.scenario.shifts["office"], "kịch bản: đơn mới tự điền ca")
		with self.assertRaises(OverlappingAttendanceRequestError):
			request.insert()

	def test_an_older_request_without_a_shift_still_blocks_the_day(self):
		self.older_request(None)
		self.assert_new_request_is_an_overlap()

	def test_an_older_request_for_another_shift_still_blocks_the_day(self):
		self.older_request(self.scenario.shifts["six_day"])
		self.assert_new_request_is_an_overlap()

	def test_an_older_request_for_the_same_shift_still_blocks_the_day(self):
		"""15.64 cũng chặn trường hợp này."""
		self.older_request(self.scenario.shifts["office"])
		self.assert_new_request_is_an_overlap()

	def test_a_request_of_another_employee_does_not_block(self):
		self.older_request(None)
		request = self.request(self.six_day, MONDAY, MONDAY)
		request.insert()
		self.assertTrue(request.name)


class TestHalfDayLeaveOtherHalfShifts(ScenarioCase):
	"""Ngày có đơn nghỉ nửa ngày: đơn cho buổi còn lại vẫn được dò ca ở ngày đó; trùng buổi thì không.

	15.64 tự bỏ qua MỘT đơn nghỉ nửa ngày khi đơn này cũng nửa ngày cùng ngày, không xét buổi. Fork xét buổi
	(`works_other_half_of_leave`): trùng đúng buổi đã nghỉ thì vẫn chặn (production đang chạy như vậy). Lớp của
	Miyano giữ luật fork cho cả ba chỗ hỏi đơn nghỉ, kể cả `get_shifts_by_date`."""

	def half_day_leave(self, period):
		leave_type = "_Test VN Nghỉ nửa ngày (T11)"
		if not frappe.db.exists("Leave Type", leave_type):
			frappe.get_doc(
				{"doctype": "Leave Type", "leave_type_name": leave_type, "is_lwp": 1, "include_holiday": 0}
			).insert(ignore_permissions=True)
		leave = frappe.get_doc(
			{
				"doctype": "Leave Application",
				"employee": self.office,
				"company": self.scenario.company,
				"leave_type": leave_type,
				"from_date": TUESDAY,
				"to_date": TUESDAY,
				"half_day": 1,
				"half_day_date": TUESDAY,
				"custom_half_day_period": period,
				"status": "Approved",
			}
		)
		leave.insert(ignore_permissions=True)
		leave.submit()

	def half_day_request(self, session, **values):
		return self.request(
			self.office,
			TUESDAY,
			TUESDAY,
			"Remote Work",
			half_day=1,
			custom_half_day_session=session,
			**values,
		)

	def test_the_other_half_counts_for_the_shift(self):
		"""Không nhập Half Day Date (form ẩn ô đó): luật nửa ngày của fork điền nó TRƯỚC khi 15.64 dò ca, nên ngày
		có đơn nghỉ buổi sáng vẫn cho ra ca của đơn buổi chiều."""
		self.half_day_leave("Sáng")
		request = self.half_day_request("Chiều")
		request.insert()
		self.assertEqual(str(request.half_day_date), str(TUESDAY))
		self.assertEqual(request.shift, self.scenario.shifts["office"])
		self.assertEqual(sorted(request.get_shifts_by_date()[0]), [TUESDAY])

	def test_the_same_half_is_still_blocked(self):
		self.half_day_leave("Sáng")
		request = self.half_day_request("Sáng", half_day_date=TUESDAY)
		self.assertEqual(request.get_shifts_by_date()[0], {})
		with self.assertRaises(frappe.ValidationError):
			request.insert()


class TestAttendanceRequestFormScript(FrappeTestCase):
	"""`public/js/attendance_request.js` (doctype_js): phần fork thêm vào script form của Yêu cầu chấm công."""

	SCRIPT = "public/js/attendance_request.js"

	def test_the_script_is_hooked_and_exists(self):
		self.assertEqual(
			frappe.get_hooks("doctype_js", app_name="miyano_hrm").get("Attendance Request"), [self.SCRIPT]
		)

	def run_form(self, doc: dict, steps: str) -> dict:
		"""Nạp script gốc của `hrms` rồi script của app vào node, với `frappe.ui.form.on` và `frm` giả tối thiểu;
		`frm.set_value` gọi lại sự kiện của trường như Desk."""
		node = shutil.which("node")
		self.assertTrue(node, "cần node (bench nào cũng có) để chạy script Desk")
		upstream = frappe.get_app_path("hrms", "hr", "doctype", "attendance_request", "attendance_request.js")
		ours = frappe.get_app_path("miyano_hrm", *self.SCRIPT.split("/"))
		program = f"""
const vm = require("vm"), fs = require("fs");
const handlers = [];
const ctx = {{ __: (s) => s, frappe: {{ ui: {{ form: {{ on: (dt, h) => handlers.push([dt, h]) }} }} }} }};
vm.createContext(ctx);
for (const file of [{json.dumps(upstream)}, {json.dumps(ours)}]) vm.runInContext(fs.readFileSync(file, "utf8"), ctx);
const frm = {{
	doc: {json.dumps(doc)},
	trigger(event) {{ for (const [dt, h] of handlers) if (dt === "Attendance Request" && h[event]) h[event](this); }},
	set_value(field, value) {{ this.doc[field] = value; this.trigger(field); }},
}};
{steps}
console.log(JSON.stringify(frm.doc));
"""
		out = subprocess.run([node, "-e", program], capture_output=True, text=True, timeout=60)
		self.assertEqual(out.returncode, 0, out.stderr)
		return json.loads(out.stdout)

	def test_a_one_day_half_day_takes_the_request_date(self):
		doc = self.run_form(
			{"from_date": "2027-06-15", "to_date": "2027-06-15", "half_day": 0},
			'frm.set_value("half_day", 1);',
		)
		self.assertEqual((doc["half_day"], doc["half_day_date"]), (1, "2027-06-15"))

	def test_the_half_day_date_follows_the_request_date(self):
		"""Ngày nửa buổi cũ (khác ngày của đơn) được thay bằng Từ ngày khi ô ngày đổi."""
		doc = self.run_form(
			{
				"from_date": "2027-06-16",
				"to_date": "2027-06-16",
				"half_day": 1,
				"half_day_date": "2027-06-15",
			},
			'frm.trigger("to_date");',
		)
		self.assertEqual((doc["half_day"], doc["half_day_date"]), (1, "2027-06-16"))

	def test_a_multi_day_request_drops_the_half_day(self):
		doc = self.run_form(
			{
				"from_date": "2027-06-15",
				"to_date": "2027-06-15",
				"half_day": 1,
				"half_day_date": "2027-06-15",
			},
			'frm.set_value("to_date", "2027-06-17");',
		)
		self.assertEqual((doc["half_day"], doc["half_day_date"]), (0, None))

	def test_unticking_half_day_clears_the_date(self):
		doc = self.run_form(
			{
				"from_date": "2027-06-15",
				"to_date": "2027-06-15",
				"half_day": 1,
				"half_day_date": "2027-06-15",
			},
			'frm.set_value("half_day", 0);',
		)
		self.assertEqual((doc["half_day"], doc["half_day_date"]), (0, None))

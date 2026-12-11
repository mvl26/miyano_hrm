# Copyright (c) 2026, Miyano Việt Nam.
"""Phần fork `0c2e5de` sửa ở `employee_checkin.py`, `shift_location` và `hr/utils.py` (Task 8).

- Lớp `MiyanoEmployeeCheckin`: cờ "ngoài lịch làm việc" (test hành vi ở `test_outside_schedule.py`).
- Hai `CorePatch` của hàm cấp module:
  - `mark_attendance_and_link_log`: lượt chấm thiếu giờ ở nửa đi làm của ngày nghỉ nửa buổi không lật
    nửa đó thành `Absent` (fork `test_half_day_attendance_when_checkins_exists_but_threshold_is_unmet`);
  - `get_existing_half_day_attendance`: lượt chấm về sau gộp vào ngày nửa buổi do Yêu cầu chấm công sinh.
- Geofence: Shift Location có bán kính thì vẽ thành vòng tròn (lớp `MiyanoShiftLocation`), và
  `get_checkin_geofence` cho bản đồ của Employee Checkin (fork `test_employee_checkin.py`, 6 test).
"""

import json

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import add_days, get_datetime
from hrms.hr.doctype.employee_checkin import employee_checkin as upstream_checkin
from hrms.hr.doctype.employee_checkin.employee_checkin import EmployeeCheckin
from hrms.hr.doctype.employee_checkin.test_employee_checkin import make_checkin, make_shift_location
from hrms.hr.doctype.shift_location.shift_location import ShiftLocation

from miyano_hrm import core_patches
from miyano_hrm.miyano_timekeeping.geofence import get_checkin_geofence
from miyano_hrm.miyano_timekeeping.tests.auto_attendance_utils import (
	WEDNESDAY,
	assign_shift,
	auto_shift,
	holiday_list_2099,
	punch,
)
from miyano_hrm.overrides.employee_checkin import MiyanoEmployeeCheckin
from miyano_hrm.overrides.shift_location import MiyanoShiftLocation
from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.vn_test_utils import (
	assign_holiday_list,
	default_company,
	test_employee,
	use_fixed_approver,
)

SHIFT = "_Test T8 Ca Nua Ngay"

# sha256 trên `hrms` 16.60.3 (giống v15.64.12) của phương thức gốc mà lớp con gọi `super()` rồi nối thêm:
# - `EmployeeCheckin.validate`: fork chèn `set_outside_schedule_flag()` ở CUỐI;
# - `ShiftLocation.set_geolocation`: gọi `set_geolocation_from_coordinates` của `hr/utils.py`; lớp con vẽ
#   vòng tròn SAU hàm đó, cùng hai điều kiện thoát sớm của nó, nên mã băm của hàm đó cũng được ghim. hrms v16 chỉ
#   thêm chú thích kiểu `doc: Document` cho hàm đó, logic không đổi.
UPSTREAM = {
	(EmployeeCheckin, "validate"): "46ffeabd0ec81901ddfd3ecddb4047dfa44be9e2ff28f7083087c75a4fc038ac",
	(ShiftLocation, "validate"): "da8d44e10c1795dd60806ebb696cb056180240796f334c66e8b7d634ba85da2f",
	(ShiftLocation, "set_geolocation"): "d4182f499053e6223deb1dd5f163f6cb1938c9d8302bcb33eb58d552388e5af5",
}
SET_GEOLOCATION_FROM_COORDINATES = "4ad99dd4fb8a8fcad9f5d54ad44c60b1e5ffda1e5bb0ff3ba25fa69f0a3ed82a"


def set_geolocation_tracking(value: int):
	"""Bật/tắt theo dõi vị trí trong transaction của test (rollback dọn), không qua `HR Settings.save`."""
	frappe.db.set_single_value("HR Settings", "allow_geolocation_tracking", value)
	frappe.clear_document_cache("HR Settings", "HR Settings")


class TestCheckinOverrides(FrappeTestCase):
	def test_hooks_point_at_the_miyano_classes(self):
		hooks = frappe.get_hooks("override_doctype_class")
		self.assertEqual(
			hooks.get("Employee Checkin"), ["miyano_hrm.overrides.employee_checkin.MiyanoEmployeeCheckin"]
		)
		self.assertEqual(
			hooks.get("Shift Location"), ["miyano_hrm.overrides.shift_location.MiyanoShiftLocation"]
		)
		self.assertIsInstance(frappe.get_doc({"doctype": "Employee Checkin"}), MiyanoEmployeeCheckin)
		self.assertIsInstance(frappe.get_doc({"doctype": "Shift Location"}), MiyanoShiftLocation)

	def test_upstream_methods_the_overrides_build_on_are_unchanged(self):
		from hrms.hr.utils import set_geolocation_from_coordinates

		for (cls, name), sha in UPSTREAM.items():
			self.assertEqual(core_patches.source_hash(vars(cls)[name]), sha, f"{cls.__name__}.{name}")
		self.assertEqual(
			core_patches.source_hash(set_geolocation_from_coordinates), SET_GEOLOCATION_FROM_COORDINATES
		)

	def test_no_helper_name_starts_with_an_underscore(self):
		for cls in (MiyanoEmployeeCheckin, MiyanoShiftLocation):
			# chỉ xét phương thức: frappe v16 tự gắn cờ `_computed_ct_props_updated` lên lớp Document
			own = [
				n
				for n, v in vars(cls).items()
				if n.startswith("_") and not n.startswith("__") and (callable(v) or isinstance(v, property))
			]
			self.assertEqual(own, [], cls.__name__)

	def test_checkin_core_patches_are_applied_where_auto_attendance_calls_them(self):
		from hrms.hr.doctype.shift_type import shift_type as upstream_shift_type

		core_patches.apply()
		for key in (
			"employee_checkin_mark_attendance_and_link_log",
			"employee_checkin_get_existing_half_day_attendance",
		):
			self.assertIn(key, core_patches.APPLIED, key)
		# `shift_type.py` import thẳng tên hàm: bản vá phải gắn cả ở đó (`also_bound_in`)
		self.assertIs(
			upstream_shift_type.mark_attendance_and_link_log, upstream_checkin.mark_attendance_and_link_log
		)
		self.assertEqual(
			getattr(upstream_checkin.mark_attendance_and_link_log, "_miyano_core_patch", None),
			"employee_checkin_mark_attendance_and_link_log",
		)


class HalfDayCase(PerTestRollback, FrappeTestCase):
	def setUp(self):
		self.company = default_company()
		self.emp = test_employee(f"t8_half_{frappe.generate_hash(length=6)}@codes.com")
		assign_holiday_list(self.emp, holiday_list_2099())
		frappe.clear_cache(doctype="Employee")
		self.shift = auto_shift(
			SHIFT,
			working_hours_threshold_for_half_day=4,
			working_hours_threshold_for_absent=2,
			last_sync_of_checkin=f"{add_days(WEDNESDAY, 1)} 23:00:00",
		)
		assign_shift(self.emp, SHIFT, "2099-06-01", "2099-06-30")

	def day(self):
		return frappe.db.get_value(
			"Attendance",
			{"employee": self.emp, "attendance_date": WEDNESDAY, "docstatus": 1},
			["name", "status", "half_day_status", "modify_half_day_status", "working_hours", "in_time"],
			as_dict=True,
		)


class TestHalfDayLeaveWithShortCheckins(HalfDayCase):
	"""Fork `test_half_day_attendance_when_checkins_exists_but_threshold_is_unmet` (HR chốt 2026-11-03, mã
	công là chuẩn): ngưỡng VẮNG của ca đặt cho CẢ ngày, nên thiếu giờ ở nửa đi làm của ngày nghỉ nửa buổi
	không lật nửa đó thành Absent. Giờ làm thật vẫn ghi để bước soát công bắt thiếu giờ."""

	def half_day_leave(self):
		frappe.get_doc(
			{
				"doctype": "Leave Allocation",
				"employee": self.emp,
				"leave_type": "Nghỉ phép năm",
				"from_date": "2099-01-01",
				"to_date": "2099-12-31",
				"new_leaves_allocated": 12,
				"company": self.company,
			}
		).submit()
		leave = frappe.get_doc(
			{
				"doctype": "Leave Application",
				"employee": self.emp,
				"company": self.company,
				"leave_type": "Nghỉ phép năm",
				"from_date": WEDNESDAY,
				"to_date": WEDNESDAY,
				"half_day": 1,
				"half_day_date": WEDNESDAY,
				"custom_half_day_period": "Sáng",
				"status": "Approved",
			}
		)
		leave.insert()
		leave.submit()

	def test_short_hours_on_the_worked_half_do_not_flip_it_absent(self):
		self.half_day_leave()
		in_log = punch(self.emp, f"{WEDNESDAY} 08:00:00")
		punch(self.emp, f"{WEDNESDAY} 09:00:00")  # 1h < ngưỡng vắng 2h

		self.shift.process_auto_attendance()

		d = self.day()
		self.assertEqual(d.status, "Half Day")
		self.assertEqual(d.half_day_status, "Present", "nửa đi làm bị lật Absent → phiếu lương trừ thêm 0,5")
		self.assertEqual(d.modify_half_day_status, 0, "lượt chấm đã gộp vào ngày nghỉ nửa buổi")
		self.assertEqual(d.working_hours, 1)
		self.assertEqual(get_datetime(d.in_time), get_datetime(in_log.time))
		# hrms v16 ghi chú "marked Absent" ở `mark_attendance_and_link_log` theo trạng thái truyền vào; bản vá phải
		# đổi trạng thái trước bước đó, như v15 (HRM-05)
		self.assertFalse(
			frappe.db.exists(
				"Comment",
				{
					"reference_doctype": "Attendance",
					"reference_name": d.name,
					"content": ["like", "%marked Absent for not meeting%"],
				},
			)
		)

	def test_short_hours_without_a_leave_are_still_absent(self):
		"""Bất biến: ngày thường thiếu giờ vẫn là Absent theo ngưỡng của ca."""
		punch(self.emp, f"{WEDNESDAY} 08:00:00")
		punch(self.emp, f"{WEDNESDAY} 09:00:00")

		self.shift.process_auto_attendance()

		self.assertEqual(self.day().status, "Absent")


class TestHalfDayRequestThenCheckin(HalfDayCase):
	"""Fork `get_existing_half_day_attendance`: ngày nửa buổi do Yêu cầu chấm công sinh (sáng ra ngoài), chưa
	có lượt chấm. Lượt chấm chiều về sau phải GỘP vào đúng ngày đó; không thì nó đâm vào bản ghi có sẵn, bị
	bỏ qua, và buổi chiều đã làm mãi là nửa vắng không lương.

	Mã công của ngày (`set_attendance_request_code`, đoạn thứ hai của `CorePatch`
	`employee_checkin_mark_attendance_and_link_log`, Task 11) kiểm ở `miyano_hrm/tests/test_half_day_request_with_checkin.py`;
	ở đây chỉ kiểm phần chấm công: ngày được gộp, nửa kia thành Present, giờ vào/ra ghi lại."""

	def half_day_request(self):
		request = frappe.get_doc(
			{
				"doctype": "Attendance Request",
				"employee": self.emp,
				"company": self.company,
				"from_date": WEDNESDAY,
				"to_date": WEDNESDAY,
				"half_day": 1,
				"half_day_date": WEDNESDAY,
				"reason": "On Duty",
				"explanation": "Ra ngoài gặp khách hàng",
			}
		)
		# Luật người duyệt cố định của production (Task 16) ghi một User chỉ có trên production, mà đơn mới giao
		# ToDo cho người duyệt (Task 11): tắt luật đó.
		use_fixed_approver(self, None)
		request.insert()
		request.submit()
		return request

	def test_afternoon_checkins_merge_into_the_request_day(self):
		request = self.half_day_request()
		before = self.day()
		self.assertEqual((before.status, before.half_day_status), ("Half Day", "Absent"))
		self.assertFalse(before.in_time)

		logs = [punch(self.emp, f"{WEDNESDAY} 13:00:00"), punch(self.emp, f"{WEDNESDAY} 17:00:00")]
		self.shift.process_auto_attendance()

		after = self.day()
		self.assertEqual(after.name, before.name, "lượt chấm đẻ ra bản ghi ngày công thứ hai")
		self.assertEqual((after.status, after.half_day_status), ("Half Day", "Present"))
		self.assertIsNotNone(after.in_time, "lượt chấm chiều phải gắn vào ngày công của đơn")
		self.assertEqual(frappe.db.get_value("Attendance", after.name, "attendance_request"), request.name)
		for log in logs:
			row = frappe.db.get_value(
				"Employee Checkin", log.name, ["attendance", "skip_auto_attendance"], as_dict=True
			)
			self.assertEqual((row.attendance, row.skip_auto_attendance), (after.name, 0))


class TestShiftLocationGeofence(PerTestRollback, FrappeTestCase):
	"""Chép từ fork `test_employee_checkin.py` (bản đồ geofence, spec `geofence-map-and-default-setup.md`)."""

	def setUp(self):
		set_geolocation_tracking(1)

	def test_shift_location_geolocation_is_a_circle(self):
		# A Shift Location with a positive checkin radius renders as a circle feature so the
		# Geolocation control draws the geofence area; an Employee Checkin stays a plain point.
		location = make_shift_location("Geofence Loc", 24.5, 72.5, checkin_radius=300)
		feature = json.loads(location.geolocation)["features"][0]
		self.assertEqual(feature["properties"]["point_type"], "circle")
		self.assertEqual(feature["properties"]["radius"], 300)
		self.assertEqual(feature["geometry"]["coordinates"], [72.5, 24.5])

		employee = test_employee("t8_geo_point@codes.com")
		checkin = make_checkin(employee, latitude=24.5, longitude=72.5)
		checkin_feature = json.loads(checkin.geolocation)["features"][0]
		self.assertEqual(checkin_feature["properties"], {})
		self.assertEqual(checkin_feature["geometry"]["type"], "Point")

	def test_circle_is_exactly_what_the_fork_wrote(self):
		"""Chuỗi JSON lưu xuống trùng từng ký tự với bản fork ghi (fork dựng thẳng `properties`)."""
		location = make_shift_location("Geofence Exact Loc", 21.02776, 105.83416, checkin_radius=250)
		fork = json.dumps(
			{
				"type": "FeatureCollection",
				"features": [
					{
						"type": "Feature",
						"properties": {"point_type": "circle", "radius": 250},
						"geometry": {"type": "Point", "coordinates": [105.83416, 21.02776]},
					}
				],
			}
		)
		self.assertEqual(location.geolocation, fork)

	def test_shift_location_circle_is_redrawn_when_radius_or_coordinates_change(self):
		# The Shift Location map JS reacts to checkin_radius/latitude/longitude by re-calling
		# set_geolocation, so the server must rebuild the circle from the *current* values.
		location = make_shift_location("Geofence Redraw Loc", 24.5, 72.5, checkin_radius=300)

		location.checkin_radius = 500
		location.save()
		feature = json.loads(location.geolocation)["features"][0]
		self.assertEqual(feature["properties"]["radius"], 500)

		location.latitude, location.longitude = 21.02776, 105.83416
		location.save()
		feature = json.loads(location.geolocation)["features"][0]
		self.assertEqual(feature["geometry"]["coordinates"], [105.83416, 21.02776])
		self.assertEqual(feature["properties"]["radius"], 500)

	def test_clearing_the_radius_drops_the_circle_back_to_a_plain_point(self):
		# Guards the `if checkin_radius and checkin_radius > 0` branch: a location whose radius is
		# cleared must stop advertising a geofence area rather than keep a stale circle.
		location = make_shift_location("Geofence Cleared Loc", 24.5, 72.5, checkin_radius=300)
		self.assertEqual(json.loads(location.geolocation)["features"][0]["properties"]["radius"], 300)

		location.checkin_radius = 0
		location.save()

		feature = json.loads(location.geolocation)["features"][0]
		self.assertEqual(feature["properties"], {})
		self.assertEqual(feature["geometry"]["coordinates"], [72.5, 24.5])

	def test_the_form_button_redraws_through_the_whitelisted_method(self):
		"""`shift_location.js` gọi `frm.call("set_geolocation")`: phương thức của lớp con phải whitelisted."""
		location = make_shift_location("Geofence Button Loc", 24.5, 72.5, checkin_radius=300)
		location.checkin_radius = 450
		# `run_doc_method` kiểm whitelist trên hàm (`__func__`) của phương thức lấy từ doc
		frappe.is_whitelisted(location.set_geolocation.__func__)
		location.set_geolocation()
		self.assertEqual(json.loads(location.geolocation)["features"][0]["properties"]["radius"], 450)

	def test_tracking_off_leaves_geolocation_untouched(self):
		set_geolocation_tracking(0)
		location = make_shift_location("Geofence Off Loc", 24.5, 72.5, checkin_radius=300)
		self.assertFalse(location.geolocation)


class TestCheckinGeofence(PerTestRollback, FrappeTestCase):
	def setUp(self):
		set_geolocation_tracking(1)
		self.shift = auto_shift("_Test T8 Ca Geofence")

	def assign(self, employee, location):
		doc = frappe.get_doc(
			{
				"doctype": "Shift Assignment",
				"employee": employee,
				"shift_type": self.shift.name,
				"start_date": add_days(frappe.utils.getdate(), -1),
				"company": frappe.db.get_value("Employee", employee, "company"),
				"shift_location": location,
			}
		)
		doc.insert()
		doc.submit()

	def test_get_checkin_geofence(self):
		employee = test_employee("t8_geofence_helper@codes.com")
		location = make_shift_location("Helper Loc", 24, 72, checkin_radius=400)
		self.assign(employee, location.name)

		geofence = get_checkin_geofence(employee)
		self.assertIsNotNone(geofence)
		self.assertEqual(geofence["location_name"], location.name)
		self.assertEqual(geofence["checkin_radius"], 400)
		self.assertEqual(geofence["latitude"], 24)
		self.assertEqual(geofence["longitude"], 72)

		# An employee with no shift assignment has no geofence
		other = test_employee("t8_geofence_none@codes.com")
		self.assertIsNone(get_checkin_geofence(other))

	def test_get_checkin_geofence_none_when_radius_zero(self):
		employee = test_employee("t8_geofence_zero@codes.com")
		location = make_shift_location("Zero Radius Loc", 24, 72, checkin_radius=0)
		self.assign(employee, location.name)
		self.assertIsNone(get_checkin_geofence(employee))

	def test_get_checkin_geofence_none_when_tracking_off(self):
		set_geolocation_tracking(0)
		employee = test_employee("t8_geofence_off@codes.com")
		self.assertIsNone(get_checkin_geofence(employee))

	def test_endpoint_is_whitelisted_at_the_path_the_form_calls(self):
		js = frappe.get_app_path("miyano_hrm", "public", "js", "employee_checkin.js")
		with open(js, encoding="utf-8") as f:
			self.assertIn('"miyano_hrm.miyano_timekeeping.geofence.get_checkin_geofence"', f.read())
		frappe.is_whitelisted(frappe.get_attr("miyano_hrm.miyano_timekeeping.geofence.get_checkin_geofence"))


class TestDoctypeJs(FrappeTestCase):
	def test_geofence_scripts_are_hooked_and_exist(self):
		hooks = frappe.get_hooks("doctype_js", app_name="miyano_hrm")
		for doctype, path in (
			("Employee Checkin", "public/js/employee_checkin.js"),
			("Shift Location", "public/js/shift_location.js"),
		):
			self.assertEqual(hooks.get(doctype), [path], doctype)
			with open(frappe.get_app_path("miyano_hrm", *path.split("/")), encoding="utf-8") as f:
				self.assertIn(f'frappe.ui.form.on("{doctype}"', f.read())

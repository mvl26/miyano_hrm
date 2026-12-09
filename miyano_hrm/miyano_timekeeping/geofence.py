# Copyright (c) 2026, Miyano Việt Nam.
"""Bản đồ geofence: vòng tròn bán kính chấm công của Shift Location, vòng tròn đó trên bản đồ Employee Checkin.

Chuyển từ fork `0c2e5de` (Task 8, spec fork `geofence-map-and-default-setup.md` phần A):
- `get_checkin_geofence` (hàm mới của fork trong `employee_checkin.py`, whitelisted): đường dẫn mới
  `miyano_hrm.miyano_timekeeping.geofence.get_checkin_geofence`, `public/js/employee_checkin.js` gọi;
- `draw_checkin_radius`: phần fork sửa trong `hrms/hr/utils.py::set_geolocation_from_coordinates`. Chỉ Shift
  Location có `checkin_radius`, nên thay vì vá hàm dùng chung đó, `MiyanoShiftLocation.set_geolocation` gọi hàm
  gốc rồi gọi hàm này. Employee Checkin không có bán kính: điểm chấm công giữ nguyên là một Point.
"""

import json

import frappe
from frappe.utils import today


def draw_checkin_radius(doc) -> None:
	"""Đổi điểm của Shift Location thành vòng tròn bán kính `checkin_radius` trên control Geolocation.

	Control Geolocation của Frappe (`point_to_layer`) vẽ feature có `properties.point_type == "circle"` kèm
	`radius` thành `L.circle`, nên admin thấy đúng vùng được phép chấm công.

	Chạy NGAY SAU `set_geolocation_from_coordinates` của `hrms` và giữ đúng hai điều kiện thoát sớm của hàm đó
	(tắt theo dõi vị trí, thiếu toạ độ): khi hàm gốc không ghi `geolocation` thì ở đây cũng không đụng. Chuỗi
	JSON ra trùng từng ký tự với bản fork ghi.
	"""
	if not frappe.db.get_single_value("HR Settings", "allow_geolocation_tracking"):
		return

	if not (doc.latitude and doc.longitude):
		return

	checkin_radius = getattr(doc, "checkin_radius", 0)
	if not (checkin_radius and checkin_radius > 0):
		return

	geolocation = json.loads(doc.geolocation)
	geolocation["features"][0]["properties"] = {"point_type": "circle", "radius": checkin_radius}
	doc.geolocation = json.dumps(geolocation)  # `frappe.json` của hàm gốc chính là module `json`


@frappe.whitelist()
def get_checkin_geofence(employee: str) -> dict | None:
	"""Return the geofence circle for the employee's current Shift Location, or None.

	Read-only helper used by the Employee Checkin map to overlay the allowed area around a
	check-in. Returns ``{location_name, latitude, longitude, checkin_radius}`` for the employee's
	active, submitted Shift Assignment that has a Shift Location, when geolocation tracking is on
	and the location has a positive radius; otherwise ``None``.
	"""
	if not frappe.db.get_single_value("HR Settings", "allow_geolocation_tracking"):
		return None

	as_of = today()
	assignment_locations = frappe.get_all(
		"Shift Assignment",
		filters={
			"employee": employee,
			"start_date": ["<=", as_of],
			"shift_location": ["is", "set"],
			"docstatus": 1,
			"status": "Active",
		},
		or_filters=[["end_date", ">=", as_of], ["end_date", "is", "not set"]],
		pluck="shift_location",
	)
	if not assignment_locations:
		return None

	location = frappe.db.get_value(
		"Shift Location",
		assignment_locations[0],
		["location_name", "latitude", "longitude", "checkin_radius"],
		as_dict=True,
	)
	if not location or not location.checkin_radius or location.checkin_radius <= 0:
		return None

	return location

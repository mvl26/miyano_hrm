// Copyright (c) 2026, Miyano Việt Nam.
// Bản đồ geofence trên form Employee Checkin (Task 8, fork 0c2e5de `employee_checkin.js`).
// Nạp qua `doctype_js`, chạy SAU script gốc của hrms: script gốc ẩn bản đồ và dừng khi tắt theo dõi vị trí,
// nên ở đây cũng chỉ vẽ khi bật. Endpoint chuyển sang `miyano_hrm.miyano_timekeeping.geofence`.

frappe.ui.form.on("Employee Checkin", {
	refresh: async (frm) => {
		const allow_geolocation_tracking = await frappe.db.get_single_value(
			"HR Settings",
			"allow_geolocation_tracking"
		);
		if (!allow_geolocation_tracking) return;

		// Overlay the applicable geofence circle so HR sees the check-in point in/out of the allowed area.
		overlay_geofence(frm);
	},
});

// Fetch the employee's current geofence and draw a read-only circle on the check-in map.
// Polls briefly for the Leaflet map instance created by the Geolocation control.
async function overlay_geofence(frm, attempts = 0) {
	if (frm.doc.__islocal || !frm.doc.employee) return;

	const field = frm.get_field("geolocation");
	const map = field && field.map;
	if (!map) {
		if (attempts < 20) setTimeout(() => overlay_geofence(frm, attempts + 1), 250);
		return;
	}
	if (map._geofence_overlaid) return;
	map._geofence_overlaid = true;

	const geofence = await frappe.xcall(
		"miyano_hrm.miyano_timekeeping.geofence.get_checkin_geofence",
		{ employee: frm.doc.employee }
	);
	if (!(geofence && geofence.latitude && geofence.longitude && geofence.checkin_radius)) return;

	const center = [geofence.latitude, geofence.longitude];
	const circle = L.circle(center, {
		radius: geofence.checkin_radius,
		color: frappe.ui.color.get("blue"),
		weight: 1,
		fillOpacity: 0.08,
	}).addTo(map);
	circle.bindTooltip(
		__("Allowed area: {0} ({1} m)", [geofence.location_name, geofence.checkin_radius])
	);

	// Show both the geofence and the check-in point.
	const bounds = circle.getBounds();
	if (frm.doc.latitude && frm.doc.longitude)
		bounds.extend([frm.doc.latitude, frm.doc.longitude]);
	try {
		map.fitBounds(bounds, { padding: [30, 30], maxZoom: 17 });
	} catch (e) {
		// ignore fit errors on degenerate bounds
	}
}

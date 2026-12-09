// Copyright (c) 2026, Miyano Việt Nam.
//
// Bộ lọc "Working Hours By" (Tháng / Tuần) của report chuẩn Monthly Attendance Sheet (`hrms`) — fork 0c2e5de
// thêm vào cuối danh sách bộ lọc của `monthly_attendance_sheet.js`. Cột giờ làm, định mức, chênh lệch tính
// ở server (`miyano_timekeeping/monthly_attendance_sheet_hours.py`, gắn qua `core_patches`).
//
// Report không có hook `doctype_js`, và script của report chỉ được tải khi mở report: Desk eval file gốc, file
// đó gán `frappe.query_reports["Monthly Attendance Sheet"] = {...}`. File này nạp ở mọi trang Desk
// (`app_include_js`) và gài một setter đúng vào khoá đó, nên bộ lọc được thêm ngay khi script gốc gán — trước
// khi Desk dựng ô lọc. Desk gán lại cùng khoá sau khi eval, và eval lại khi mở lại report: chỉ thêm khi chưa có.
// Không `const`/`let` ở top-level: file có thể bị nạp hai lần.
frappe.provide("frappe.query_reports");
frappe.provide("miyano_hrm");

miyano_hrm.add_working_hours_filter = function (settings) {
	if (!settings || !Array.isArray(settings.filters)) return;
	if (settings.filters.some((f) => f.fieldname === "working_hours_period")) return;
	settings.filters.push({
		fieldname: "working_hours_period",
		label: __("Working Hours By"),
		fieldtype: "Select",
		options: ["Month", "Week"],
		default: "Month",
	});
};

(function () {
	const report = "Monthly Attendance Sheet";
	const reports = frappe.query_reports;
	const current = Object.getOwnPropertyDescriptor(reports, report);
	if (current && current.set) return; // đã gài

	let settings = reports[report];
	miyano_hrm.add_working_hours_filter(settings);
	Object.defineProperty(reports, report, {
		configurable: true,
		enumerable: true,
		get: () => settings,
		set: (value) => {
			settings = value;
			miyano_hrm.add_working_hours_filter(value);
		},
	});
})();

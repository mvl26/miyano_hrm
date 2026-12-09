// Copyright (c) 2026, Miyano Việt Nam.
// Phần fork `0c2e5de` thêm vào `hrms/hr/doctype/attendance_request/attendance_request.js` (Task 11). Nạp qua
// `doctype_js` trong `miyano_hrm/hooks.py`, cùng script gốc (cảnh báo ca, cảnh báo ngày công của 15.64 giữ nguyên).
frappe.ui.form.on("Attendance Request", {
	// Miyano: nửa ngày chỉ dành cho yêu cầu ĐÚNG MỘT ngày; ngày nửa buổi chính là ngày đó (ô Half
	// Day Date đã ẩn, server tự điền). Đổi sang nhiều ngày thì bỏ tick, để ô Half Day đang ẩn không
	// mang theo một lựa chọn người dùng không còn nhìn thấy.
	from_date(frm) {
		frm.trigger("sync_half_day");
	},

	to_date(frm) {
		frm.trigger("sync_half_day");
	},

	half_day(frm) {
		frm.trigger("sync_half_day");
	},

	sync_half_day(frm) {
		const one_day = frm.doc.from_date && frm.doc.from_date === frm.doc.to_date;
		if (frm.doc.half_day && !one_day) {
			frm.set_value("half_day", 0);
			return;
		}
		frm.set_value("half_day_date", frm.doc.half_day ? frm.doc.from_date : null);
	},
});

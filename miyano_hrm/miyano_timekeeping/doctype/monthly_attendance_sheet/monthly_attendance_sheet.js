// Copyright (c) 2026, Miyano Việt Nam.
// {% include 'miyano_hrm/miyano_timekeeping/employee_picker.js' %}
//
// Chặng 3-4 của luồng chấm công: CHỐT CÔNG -> LƯƠNG.
// Nháp thì lấy dữ liệu + quay lại soát; đã chốt thì đi tiếp sang phiếu lương.

frappe.ui.form.on("Monthly Attendance Sheet", {
	refresh(frm) {
		show_selection_headline(frm);
		// Thêm / bớt người chỉ qua nút "Lấy nhân viên": xoá tay một dòng ở lưới thì danh sách "Bỏ nhân
		// viên" không biết → bảng cả phòng vẫn khoá người đó mà họ không nằm trên bảng nào (lương kẹt).
		frm.set_df_property("employees", "cannot_add_rows", true);
		frm.set_df_property("employees", "cannot_delete_rows", true);

		if (frm.doc.docstatus === 0) {
			frm.add_custom_button(__("Get Employees", null, "Monthly Attendance Sheet"), () =>
				pick_employees(frm)
			);

			frm.add_custom_button(__("Get Attendance Data"), () => {
				frm.call({
					doc: frm.doc,
					method: "populate_from_attendance",
					freeze: true,
					freeze_message: __("Fetching attendance data..."),
				}).then((r) => {
					frm.refresh_field("employees");
					frappe.show_alert({
						message: __("Added {0} employees to the attendance sheet.", [
							r.message || 0,
						]),
						indicator: "green",
					});
				});
			});

			// còn nháp thì vẫn sửa được — cho quay lại bước soát cho nhanh
			frm.add_custom_button(__("Review Attendance"), () => {
				frappe.route_options = {
					month: frm.doc.month,
					year: frm.doc.year,
					company: frm.doc.company,
					department: frm.doc.department,
					...sheet_selection(frm),
				};
				frappe.set_route("attendance-review");
			});
		}

		if (frm.doc.docstatus === 1) {
			frm.add_custom_button(__("Calculate Salary"), () => run_payroll(frm), __("Salary"));
			frm.add_custom_button(
				__("View Salary Slips"),
				() => {
					frappe.set_route("List", "Salary Slip", {
						start_date: frm.doc.from_date,
						end_date: frm.doc.to_date,
					});
				},
				__("Salary")
			);
			frm.page.set_inner_btn_group_as_primary(__("Salary"));
		}

		frm.add_custom_button(
			__("Monthly Attendance Sheet", null, "Monthly Attendance Sheet"),
			() => {
				frappe.route_options = {
					month: frm.doc.month,
					year: frm.doc.year,
					company: frm.doc.company,
					department: frm.doc.department,
					...sheet_selection(frm),
				};
				frappe.set_route("query-report", "Monthly Attendance Report");
			}
		);
	},
});

// Danh sách chọn/bỏ/xếp nhân viên của bảng — đi theo sang Soát công và báo cáo bảng công.
function sheet_selection(frm) {
	const ids = (v) =>
		(v || "")
			.split("\n")
			.map((s) => s.trim())
			.filter(Boolean);
	return {
		only_employees: ids(frm.doc.only_employees),
		excluded_employees: ids(frm.doc.excluded_employees),
		sort_by: frm.doc.sort_by || "Họ và tên",
	};
}

// Hộp "Lấy nhân viên": mọi người trong phạm vi (công ty / phòng ban / tháng) của bảng — đúng danh sách
// báo cáo Bảng chấm công tháng đưa ra khi không lọc ai. Tick = có tên trên bảng, bỏ tick = bỏ khỏi bảng
// (vd tài khoản chỉ dùng hệ thống, không chấm công). Áp dụng → lấy lại dữ liệu chấm công rồi lưu.
function pick_employees(frm) {
	frm.call({
		doc: frm.doc,
		method: "employee_choices",
		freeze: true,
		freeze_message: __("Fetching the employee list..."),
	}).then((r) => {
		const data = r.message || {};
		const people = data.employees || [];
		if (!people.length) {
			frappe.msgprint(
				__("There are no employees in the company / department / month of this sheet.")
			);
			return;
		}
		miyano_hrm.employee_picker.open({
			title: __("Get Employees - Month {0}/{1}", [frm.doc.month, frm.doc.year]),
			people: people,
			note: data.carried_from
				? __(
						"People excluded from sheet {0} (previous month) are already unticked. Review, then click Apply.",
						[`<b>${frappe.utils.escape_html(data.carried_from)}</b>`]
				  )
				: "",
			on_apply: (keep) => apply_employee_choice(frm, keep, people.length),
		});
	});
}

function apply_employee_choice(frm, keep, total) {
	frm.call({
		doc: frm.doc,
		method: "apply_employee_choice",
		args: { employees: keep },
		freeze: true,
		freeze_message: __("Fetching attendance data again..."),
	}).then((r) => {
		frm.dirty();
		return frm.save().then(() => {
			frappe.show_alert({
				message: __("The attendance sheet has {0} employees ({1} excluded).", [
					r.message || 0,
					total - keep.length,
				]),
				indicator: "green",
			});
		});
	});
}

// Bảng chốt MỘT PHẦN khoá kỳ khác bảng cả phòng — nói rõ ngay đầu form để người chốt khỏi nhầm.
function show_selection_headline(frm) {
	const { only_employees, excluded_employees } = sheet_selection(frm);
	if (!only_employees.length && !excluded_employees.length) {
		frm.dashboard.clear_headline(); // vừa tick lại đủ cả phòng → bỏ dòng báo "bảng một phần"
		return;
	}
	const parts = [];
	if (only_employees.length)
		parts.push(__("only the {0} selected employees", [only_employees.length]));
	if (excluded_employees.length)
		parts.push(__("{0} employees excluded", [excluded_employees.length]));
	frm.dashboard.set_headline(
		__(
			"This sheet {0}. On finalizing, only the people on this sheet have their period locked; excluded people must be finalized on another sheet.",
			[parts.join(", ")]
		),
		"blue"
	);
}

function run_payroll(frm) {
	frm.call({
		doc: frm.doc,
		method: "create_salary_slips",
		freeze: true,
		freeze_message: __("Calculating salary from the finalized attendance sheet..."),
	}).then((r) => {
		const m = r.message || {};
		const lines = [];
		if (m.created?.length)
			lines.push(__("Newly created: <b>{0}</b> slips", [m.created.length]));
		if (m.refreshed?.length)
			lines.push(__("Workdays refreshed for: <b>{0}</b> draft slips", [m.refreshed.length]));
		if (m.submitted?.length)
			lines.push(
				__(
					"Skipped <b>{0}</b> SUBMITTED slips (cancel a slip first to change an amount already paid): {1}",
					[m.submitted.length, m.submitted.join(", ")]
				)
			);
		if (m.failed?.length)
			lines.push(
				__("<span class='text-danger'>Could not calculate {0} slips:</span><br>{1}", [
					m.failed.length,
					m.failed.join("<br>"),
				])
			);

		frappe.msgprint({
			title: __("Salary Calculation Result"),
			message: lines.join("<br>") || __("Nothing to calculate."),
			indicator: m.failed?.length ? "red" : "green",
		});
	});
}

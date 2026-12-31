// Copyright (c) 2026, Miyano Việt Nam.
// Khối "Chữ ký" trong tab Hồ sơ của Employee. Phần hồ sơ phía trên là thành phần Vue đóng gói của `hrms`, không có chỗ
// chèn, nên khối này đứng ngay dưới nó. Chủ hồ sơ ký tại đây; IT (System Manager) xem và mở bản ghi để kiểm.

frappe.ui.form.on("Employee", {
	refresh: show_signature,
});

const SIGNATURE_STATUS = {
	Active: () => __("In use"),
	Disabled: () => __("Turned off by IT"),
	Pending: () => __("Waiting for IT to check"),
};

async function show_signature(frm) {
	frm.$wrapper.find(".miyano-signature").remove();
	const user = frm.doc.user_id;
	const own = user === frappe.session.user;
	const field = frm.fields_dict.employee_profile;
	if (frm.is_new() || !user || !field || !(own || frappe.user.has_role("System Manager"))) return;

	const employee = frm.doc.name;
	const row = (
		await frappe.db.get_value("User Signature", { user }, ["name", "status", "signature_image"])
	).message;
	// đã chuyển sang hồ sơ khác, hoặc một lần refresh sau đã vẽ xong khối này
	if (frm.doc.name !== employee || frm.$wrapper.find(".miyano-signature").length) return;

	const saved = row && row.name;
	const $box = $(`
		<div class="miyano-signature" style="max-width:72rem;margin:24px auto;padding:0 20px">
			<div class="text-muted small" style="margin-bottom:8px">${__("Signature")}</div>
			<div style="display:flex;flex-wrap:wrap;align-items:center;gap:16px;border:1px solid var(--border-color);border-radius:12px;padding:14px 16px">
				<img alt="${__("Current signature")}" style="width:150px;height:64px;object-fit:contain;background:#fff;border-radius:8px">
				<div style="flex:1;min-width:150px">
					<div class="signature-status" style="font-weight:500"></div>
					<div class="text-muted small">${__("Printed on payment requests after they are approved.")}</div>
				</div>
				<div class="signature-actions" style="display:flex;gap:8px"></div>
			</div>
		</div>`);
	const $image = $box.find("img");
	if (saved && row.signature_image) $image.attr("src", row.signature_image);
	else $image.remove();
	$box.find(".signature-status").text(
		saved ? SIGNATURE_STATUS[row.status]() : __("No signature yet")
	);

	const button = (label, icon, action) =>
		$(`<button type="button" class="btn btn-default btn-sm">${frappe.utils.icon(icon, "sm")} </button>`)
			.append(document.createTextNode(label))
			.on("click", action)
			.appendTo($box.find(".signature-actions"));
	if (saved) {
		button(__("Open signature record"), "external-link", () => frappe.set_route("Form", "User Signature", row.name));
	}
	if (own) {
		button(saved ? __("Sign again") : __("Add signature"), saved ? "signature" : "plus", async () => {
			await frappe.require("/assets/miyano_hrm/js/signature_dialog.js");
			miyano_hrm.draw_signature(() => show_signature(frm));
		});
	}
	$(field.wrapper || field.$wrapper).after($box);
}

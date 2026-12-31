// Copyright (c) 2026, Miyano Việt Nam.

frappe.ui.form.on("User Signature", {
	refresh(frm) {
		// chỉ ký được cho chính mình
		if (frm.doc.user !== frappe.session.user) return;
		frm.add_custom_button(__("Draw Signature"), async () => {
			await frappe.require("/assets/miyano_hrm/js/signature_dialog.js");
			miyano_hrm.draw_signature(() =>
				frm.is_new()
					? frappe.set_route("Form", "User Signature", frappe.session.user)
					: frm.reload_doc()
			);
		});
	},
});

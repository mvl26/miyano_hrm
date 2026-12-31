// Copyright (c) 2026, Miyano Việt Nam.

frappe.listview_settings["User Signature"] = {
	async onload(listview) {
		await frappe.require("/assets/miyano_hrm/js/signature_dialog.js");
		// chưa có chữ ký thì mở khung ký luôn
		if (frappe.session.user === "Administrator") return;
		const own = await frappe.db.exists("User Signature", frappe.session.user);
		if (!own) miyano_hrm.draw_signature(() => listview.refresh());
	},
	refresh(listview) {
		listview.page.set_primary_action(__("Draw Signature"), async () => {
			await frappe.require("/assets/miyano_hrm/js/signature_dialog.js");
			miyano_hrm.draw_signature(() => listview.refresh());
		});
		if (frappe.user.has_role("System Manager") && !listview.miyano_add_item) {
			listview.miyano_add_item = listview.page.add_menu_item(__("Upload for another account"), () =>
				frappe.new_doc("User Signature")
			);
		}
	},
};

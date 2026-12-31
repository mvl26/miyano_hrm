// Copyright (c) 2026, Miyano Việt Nam.
// Hộp thoại ký trong Desk: vẽ rồi lưu vào kho chữ ký của chính người đang đăng nhập.

frappe.provide("miyano_hrm");

miyano_hrm.draw_signature = async (on_saved) => {
	await frappe.require("/assets/miyano_hrm/js/signature_pad.js");
	const current = await frappe.db.get_value(
		"User Signature",
		{ user: frappe.session.user },
		"status"
	);
	const active = current.message && current.message.status === "Active";
	let pad;
	const dialog = new frappe.ui.Dialog({
		title: __("My Signature"),
		// chạm ra ngoài khung không được làm mất nét đang vẽ
		static: true,
		fields: [
			{ fieldtype: "HTML", fieldname: "pad" },
			{
				fieldtype: "HTML",
				fieldname: "note",
				options: `<p class="text-muted small" style="margin:10px 0 0">${
					active
						? __(
								"Your current signature will stop being printed until IT checks the new one."
						  )
						: __("IT checks a new signature before it is printed on payment requests.")
				}</p>`,
			},
		],
		primary_action_label: __("Save signature"),
		primary_action: async () => {
			if (!pad.ready) return;
			pad.lock(true);
			dialog.disable_primary_action();
			try {
				await frappe.xcall("miyano_hrm.miyano_hrm.signature_pad.save_drawn_signature", {
					image: pad.image(),
				});
				dialog.hide();
				frappe.show_alert({
					message: __("Saved. IT will check it before it is printed."),
					indicator: "green",
				});
				on_saved && on_saved();
			} catch {
				// Frappe đã báo lỗi; nét vẽ còn nguyên để bấm lưu lại
				pad.lock(false);
			}
		},
		secondary_action_label: __("Clear drawing"),
		secondary_action: () => pad.clear(),
	});
	dialog.show();
	// `static` giấu luôn nút đóng, mà điện thoại không có phím Esc
	dialog.get_close_btn().show();
	pad = new window.MiyanoSignaturePad(dialog.fields_dict.pad.$wrapper[0], {
		hint: __("Sign here with your finger"),
		warning: __("The signature goes outside the frame. Clear it and draw again."),
		onchange: (p) =>
			p.ready ? dialog.enable_primary_action() : dialog.disable_primary_action(),
	});
};

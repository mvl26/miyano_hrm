// Copyright (c) 2026, Miyano Việt Nam.
// Phần fork `0c2e5de` sửa trong `hrms/hr/doctype/leave_type/leave_type.js` (Task 7): bước tour "Is
// Compensatory Leave" bỏ câu "Click {0} to know more" cùng đường dẫn tới tài liệu Frappe. Nạp qua
// `doctype_js` trong `miyano_hrm/hooks.py`, chạy sau script gốc nên `frappe.tour["Leave Type"]` đã có.
(frappe.tour["Leave Type"] || []).forEach((step) => {
	if (step.fieldname === "is_compensatory") {
		step.description = __(
			"Leaves you can avail against a holiday you worked on. You can claim Compensatory Off Leave using Compensatory Leave Request."
		);
	}
});

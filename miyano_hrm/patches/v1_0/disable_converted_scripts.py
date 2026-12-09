# Copyright (c) 2026, Miyano Việt Nam.
"""Tắt (không xoá) 7 script của production đã viết lại thành code trong `miyano_hrm` (spec mục 5.1, Task 16).

Code và script cùng chạy thì cùng một việc làm hai lần (email nhắc hết hạn HĐLĐ gửi hai lần, người duyệt ghi hai
lần). Làm như patch `tat_script_cu` của `miyano_erp`: Server Script đặt `disabled`, Scheduled Job Type của nó đặt
`stopped`, Client Script đặt `enabled = 0`, xoá cache `server_script_map`. Không xoá bản ghi, để còn quay lại được.
Script không có trên site thì bỏ qua; chạy lại không sao.

Ba việc đi cùng một bản phát hành (spec mục 5.1): code trong `miyano_hrm`, 7 tên này trong danh sách loại của công cụ
xuất 04/12 (không thì fixtures bật lại script ngay trong lần migrate đó), và dòng `post_model_sync` của patch này trong
`patches.txt` (ghi cùng Task 19; nhánh tách chưa có dòng nào).
"""

import frappe

# Tên lấy từ `SERVER_SCRIPTS`, `CLIENT_SCRIPTS` của `miyano_erp/miyano_hr/patches/v1_0/tat_script_cu.py`, đã khớp
# kiểm kê cloud 04/12. Dùng chung cho patch và test (`test_single_owner`, `test_disable_converted_scripts`).
CONVERTED_SCRIPTS = {
	"Server Script": (
		# 3 script HĐLĐ → `miyano_hrm.miyano_hrm.hop_dong_lao_dong`
		"HĐLĐ - Kiểm tra và trạng thái",
		"HĐLĐ - Cập nhật hồ sơ nhân viên",
		"HĐLĐ - Trạng thái và nhắc hết hạn hằng ngày",
		# người duyệt mặc định → `attendance_request_miyano.set_default_approver`
		"Yêu cầu chấm công - Người duyệt mặc định Lan",
		# API `mg_lich_thang` → `miyano_hrm.miyano_hrm.lich_thang`
		"Lịch tháng - dữ liệu theo người",
	),
	"Client Script": (
		# → `public/js/travel_request.js`
		"Action travel request",
		# → `public/js/expense_claim_list.js`
		"Expense Claim List - Do rong cot",
	),
}


def execute():
	for name in CONVERTED_SCRIPTS["Server Script"]:
		if not frappe.db.exists("Server Script", name):
			continue
		frappe.db.set_value("Server Script", name, "disabled", 1)
		for job in frappe.get_all("Scheduled Job Type", filters={"server_script": name}, pluck="name"):
			frappe.db.set_value("Scheduled Job Type", job, "stopped", 1)
	for name in CONVERTED_SCRIPTS["Client Script"]:
		if frappe.db.exists("Client Script", name):
			frappe.db.set_value("Client Script", name, "enabled", 0)
	frappe.cache.delete_value("server_script_map")
	frappe.clear_cache()

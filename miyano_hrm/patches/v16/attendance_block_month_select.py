"""Khối HTML "Attendance" chọn tháng bằng hai ô tháng, năm có dịch (người dùng báo ngày 22/12/2026).

Ô cũ là `<input type="month">`: trình duyệt vẽ cả giá trị ("December 2026") lẫn bảng chọn theo ngôn ngữ của trình
duyệt, nên `__()` không với tới. Bản gieo thay bằng hai ô chọn, tên tháng dùng `__("January", null, "HR Workspace
Block")`… như khối "Biểu đồ chấm công của tôi". Ô ẩn `monthPicker` vẫn giữ "YYYY-MM" cho phần xem và xuất Excel. Tên
sheet và tên tệp Excel cũng dịch (`__("Attendance Sheet")`).

Khối gieo chỉ được tạo khi site chưa có. Patch thay HTML và script bằng bản gieo, từng phần, khi phần đó trên site còn
là bản trước (mã băm dưới) hoặc đã là bản gieo. Site chưa chạy `translate_html_blocks` thì patch đó vừa đưa script gieo
hiện tại, còn HTML vẫn cũ. Script mới vẫn chạy với HTML cũ (thiếu hai ô thì dùng ô tháng cũ). Phần đã sửa trên site thì
giữ nguyên và in tên.
"""

import hashlib

import frappe

from miyano_hrm.miyano_hrm import hr_workspaces

DOCTYPE = "Custom HTML Block"
NAME = "Attendance"
# sha1 của HTML và script khối "Attendance" trước khi đổi ô chọn tháng (seed_data tại commit 387ba1a)
PREVIOUS_SHA1 = {
	"html": "d87fdb595618ed8eee50f9db7ae84b8979f96b21",
	"script": "3fb15f766164761be8f82e6ef74bc5c97f5a5a51",
}


def sha1(text: str | None) -> str:
	return hashlib.sha1((text or "").encode("utf-8"), usedforsecurity=False).hexdigest()


def execute():
	if not frappe.db.exists(DOCTYPE, NAME):
		return
	seed = next(b for b in hr_workspaces.load_data()["custom_html_blocks"] if b["name"] == NAME)
	for part, previous in PREVIOUS_SHA1.items():
		value = frappe.db.get_value(DOCTYPE, NAME, part) or ""
		if value == (seed.get(part) or ""):
			continue
		if sha1(value) == previous:
			frappe.db.set_value(DOCTYPE, NAME, part, seed.get(part), update_modified=False)
		else:
			print(
				f"attendance_block_month_select: {part} của khối {NAME!r} đã sửa trên site, KHÔNG thay. "
				"So với seed_data/hr_workspaces.json."
			)

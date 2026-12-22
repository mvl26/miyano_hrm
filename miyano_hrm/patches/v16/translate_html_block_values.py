"""Khối HTML của workspace dịch cả giá trị dữ liệu chèn vào (kiểm toán bản dịch ngày 22/12/2026).

Đợt dịch đầu (`translate_html_blocks`) chỉ bọc `__()` cho chữ tĩnh. Script còn chèn thô trạng thái tạm ứng, loại nghỉ,
ca, loại sự kiện, tên DocType, tên ngày lễ và chữ Check-in/Check-out. Bản gieo nay bọc cả các giá trị đó.

Khối gieo chỉ được tạo khi site chưa có. Site đã chạy `translate_html_blocks` giữ script của đợt đầu: patch này thay bằng
bản gieo hiện tại khi script trên site còn đúng bản đợt đầu (mã băm dưới). Site chưa chạy `translate_html_blocks` thì
patch đó đã đưa thẳng bản gieo hiện tại. Khối đã sửa trên site thì giữ nguyên và in tên.
"""

import hashlib

import frappe

from miyano_hrm.miyano_hrm import hr_customizations, hr_workspaces

# sha1 của script khối ở đợt dịch đầu (seed_data tại commit 15a429e); chỉ những khối có đổi
PREVIOUS_SCRIPT_SHA1 = {
	"Chi phí (Tạm ứng + hoàn ứng)": "c17417225e398db9505f1b1097bcc4ed4422ee0b",
	"Chưa chấm công hôm nay + nghỉ hôm nay + công tác tuần + sinh nhật tháng": "42cbe020a63f0fd9a95a0fb76b2b1dc6ede692df",
	"Phần dưới module nhân sự": "d9a7c133aaac63e57033f13dc6bed542bfe0bbfd",
	"Lịch tháng dạng lưới": "37861c5816bb53121dee617fbbbde82b6336988f",
}


def script_sha1(script: str | None) -> str:
	return hashlib.sha1((script or "").encode("utf-8")).hexdigest()


def seed_blocks():
	yield from hr_workspaces.load_data()["custom_html_blocks"]
	yield hr_customizations.load_data()["custom_html_block"]


def execute():
	for block in seed_blocks():
		name = block["name"]
		if name not in PREVIOUS_SCRIPT_SHA1 or not frappe.db.exists("Custom HTML Block", name):
			continue
		script = frappe.db.get_value("Custom HTML Block", name, "script") or ""
		if script == block.get("script"):
			continue
		if script_sha1(script) == PREVIOUS_SCRIPT_SHA1[name]:
			frappe.db.set_value("Custom HTML Block", name, "script", block["script"], update_modified=False)
		else:
			print(
				f"translate_html_block_values: khối {name!r} khác bản đợt dịch đầu, KHÔNG thay. "
				"So với seed_data (hr_workspaces.json / hr_customizations.json)."
			)

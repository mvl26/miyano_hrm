# Copyright (c) 2026, Miyano Việt Nam.
"""Chữ của tám mẫu in gieo đi qua `_()`: chọn tiếng Anh hay tiếng Nhật ở màn in thì in ra bản dịch.

`hr_customizations` chỉ tạo mẫu in gieo khi site chưa có, nên site đã cài app vẫn giữ bản cũ (chữ tĩnh tiếng Việt).
Patch thay `html` và `format_data` bằng bản trong `seed_data/hr_customizations.json` khi bản trên site còn đúng bản gốc
(mã băm dưới đây), và đặt `default_print_language` theo bản gieo (`vi`): bản in mặc định vẫn tiếng Việt như trước. Mẫu
đã sửa trên site thì giữ nguyên và in cảnh báo.

Cùng đường này đưa bản sửa của "Mẫu in lương" lên site: bản chép từ site chính gọi `doc.get_component_totals()` không
tham số (hàm của hrms đòi `component_type`, trả về một số) nên lỗi khi in ở mọi bản hrms; bản gieo nay lấy số theo tên
thành phần lương MVL như "Phiếu lương MVL".

Bốn mẫu in chuẩn (`*/print_format/*/*.json`) không cần patch: `migrate` đồng bộ lại chúng từ JSON.
"""

import hashlib
import json

import frappe

from miyano_hrm.miyano_hrm import hr_customizations

# Mã băm `template_sha1` của từng mẫu gieo trước khi bọc `_()` (seed_data ở commit 52fef16)
ORIGINAL_TEMPLATE_SHA1 = {
	"HĐLĐ Miyano": "1ec2de0fc88770c3b14f1535e05e5a70fa38b877",
	"Giấy đề nghị tạm ứng": "737ed170a9b6107e47900c4b1157ff86c5f03cd3",
	"Giấy thanh toán tiền tạm ứng": "00bc260cb2b81df5859a7e80f2b84fd828e33312",
	"Mẫu in lương": "cd4e9b117781f7ee8384d63dee096cd1cb6bb175",
	"Giấy đề nghị đi công tác": "e0f0d64b162f52aee840b64cd27ea7bc42e1fdc0",
	"Giấy đề nghị đi công tác 2.0": "6e1561d2a0130c0a8abc85ab20b1c693325538ac",
	"Giấy đi đường ( quản lý tạo cho nhân viên)": "09a745ddc3433f7eb784f0117528dbf0e5cc5e86",
	"Quyết định của ban giám đốc": "1b74cf3f41758d11bad98be101dbfe3e2d157b80",
}


def template_sha1(print_format: dict) -> str:
	"""Mã băm phần mẫu Jinja của một Print Format: `html` và `format_data`."""
	key = json.dumps(
		[print_format.get("html") or "", print_format.get("format_data") or ""], ensure_ascii=False
	)
	return hashlib.sha1(key.encode("utf-8")).hexdigest()


def seeded_print_formats():
	data = hr_customizations.load_data()
	yield data["print_format"]
	yield from data["print_formats"]


def execute():
	for seed in seeded_print_formats():
		name = seed["name"]
		if name not in ORIGINAL_TEMPLATE_SHA1 or not frappe.db.exists("Print Format", name):
			continue
		site = frappe.db.get_value("Print Format", name, ["html", "format_data"], as_dict=True)
		if template_sha1(site) == template_sha1(seed):
			continue
		if template_sha1(site) != ORIGINAL_TEMPLATE_SHA1[name]:
			print(
				f"translate_print_formats: mẫu in {name!r} khác bản gốc, KHÔNG thay. "
				"So nó với seed_data/hr_customizations.json."
			)
			continue
		frappe.db.set_value(
			"Print Format",
			name,
			{
				"html": seed.get("html"),
				"format_data": seed.get("format_data"),
				"default_print_language": seed.get("default_print_language"),
			},
			update_modified=False,
		)

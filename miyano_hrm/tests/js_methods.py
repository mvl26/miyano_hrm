# Copyright (c) 2026, Miyano Việt Nam.
"""Kiểm đường dẫn hàm server mà JS của app gọi tới (`method: "..."`, `cmd: "..."`).

Chuyển code từ `hrms` sang `miyano_hrm` đổi mọi đường dẫn whitelisted. JS gọi sai đường dẫn chỉ vỡ lúc người
dùng bấm nút, nên test đọc file JS, lấy từng đường dẫn rồi import và kiểm whitelist.
"""

import re

import frappe

METHOD = re.compile(r"""(?:method|cmd):\s*["']([\w.]+)["']""")


def server_methods(js_path: str) -> set[str]:
	"""Mọi đường dẫn hàm server mà file JS (đường dẫn trong app `miyano_hrm`) gọi."""
	with open(frappe.get_app_path("miyano_hrm", *js_path.split("/")), encoding="utf-8") as f:
		return set(METHOD.findall(f.read()))


def assert_methods_resolve(case, js_path: str, allowed_outside=frozenset()):
	"""Mọi lời gọi server của file JS trỏ vào `miyano_hrm`, import được và được whitelist.

	`allowed_outside`: đường dẫn của app khác mà file cố ý gọi (hàm của `hrms`/`frappe` không chuyển)."""
	methods = server_methods(js_path)
	case.assertTrue(methods, f"{js_path}: không thấy lời gọi server nào")
	for method in sorted(methods):
		if method not in allowed_outside:
			case.assertTrue(method.startswith("miyano_hrm."), f"{js_path} còn gọi đường dẫn cũ: {method}")
		frappe.is_whitelisted(frappe.get_attr(method))
	return methods

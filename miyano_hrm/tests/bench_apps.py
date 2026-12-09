# Copyright (c) 2026, Miyano Việt Nam.
"""Đọc mã nguồn của app khác trên cùng bench, cho test kiểm một chủ giữa hai app (Task 16).

Tìm app theo thư mục `apps/` của bench, không `import`: test chỉ đọc file, không chạy code của app kia, và app không cần
được cài trên site. Bench không có app đó (CI của `miyano_hrm` chỉ có `frappe`, `erpnext`, `hrms`, `miyano_hrm`) thì
test gọi `skip_unless_on_bench` bỏ qua, có ghi lý do.
"""

import ast
import importlib.util
import os

from frappe.utils import get_bench_path

OTHER_APP = "miyano_erp"


def app_package_dir(app: str) -> str:
	"""Thư mục package Python của app trên bench (`apps/<app>/<app>`), có thể không tồn tại."""
	return os.path.join(get_bench_path(), "apps", app, app)


def is_on_bench(app: str) -> bool:
	return os.path.isfile(os.path.join(app_package_dir(app), "hooks.py"))


def skip_unless_on_bench(case, app: str = OTHER_APP) -> None:
	if not is_on_bench(app):
		case.skipTest(
			f"`{app}` không có trên bench này (CI chỉ cài `miyano_hrm`): phần kiểm hai app chỉ chạy trên bench2"
		)


def load_hooks(app: str):
	"""Nạp `hooks.py` của app từ file, như một module rời (không qua `frappe.get_hooks`, không cần cài trên site)."""
	spec = importlib.util.spec_from_file_location(
		f"_hooks_of_{app}", os.path.join(app_package_dir(app), "hooks.py")
	)
	module = importlib.util.module_from_spec(spec)
	spec.loader.exec_module(module)
	return module


def module_constants(path: str) -> dict:
	"""Các hằng gán ở cấp module của một file Python (giá trị literal), đọc bằng `ast`, không chạy file."""
	with open(path, encoding="utf-8") as f:
		tree = ast.parse(f.read())
	constants = {}
	for node in tree.body:
		if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
			try:
				constants[node.targets[0].id] = ast.literal_eval(node.value)
			except ValueError:
				continue
	return constants


def doctype_json_names(package_dir: str) -> dict[str, str]:
	"""{tên DocType: đường dẫn JSON} của mọi DocType trong các module của một app (`<module>/doctype/<x>/<x>.json`)."""
	import json

	names = {}
	for root, dirs, files in os.walk(package_dir):
		dirs[:] = [d for d in dirs if d not in ("node_modules", "__pycache__", ".git", "public")]
		if os.path.basename(os.path.dirname(root)) != "doctype":
			continue
		json_file = os.path.join(root, os.path.basename(root) + ".json")
		if json_file.split(os.sep)[-1] in files:
			with open(json_file, encoding="utf-8") as f:
				data = json.load(f)
			if data.get("doctype") == "DocType":
				names[data["name"]] = json_file
	return names

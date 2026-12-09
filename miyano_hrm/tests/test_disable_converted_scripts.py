# Copyright (c) 2026, Miyano Việt Nam.
"""Patch `disable_converted_scripts` (spec mục 5.1, Task 16): tắt, không xoá, 7 script của production đã viết lại thành
code trong `miyano_hrm`.

Script trong test do test tự dựng, cùng tên và loại với production, thân script giả (`pass`): patch chỉ đọc tên. Script
kiểu DocType Event gắn vào `Note` để không chạy khi test lưu chứng từ nhân sự. Patch chưa có dòng trong `patches.txt`
(ghi cùng Task 19), test gọi thẳng `execute()`.
"""

import os

import frappe
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.patches.v1_0 import disable_converted_scripts as patch_module
from miyano_hrm.patches.v1_0.disable_converted_scripts import CONVERTED_SCRIPTS
from miyano_hrm.tests.bench_apps import OTHER_APP, app_package_dir, module_constants, skip_unless_on_bench
from miyano_hrm.tests.isolation import PerTestRollback

SERVER, CLIENT = CONVERTED_SCRIPTS["Server Script"], CONVERTED_SCRIPTS["Client Script"]
DAILY = "HĐLĐ - Trạng thái và nhắc hết hạn hằng ngày"
API = "Lịch tháng - dữ liệu theo người"
OTHER_SERVER, OTHER_CLIENT = "Test T16 script khác (server)", "Test T16 script khác (client)"


def make_server_script(name):
	if name == DAILY:
		kind = {"script_type": "Scheduler Event", "event_frequency": "Cron", "cron_format": "5 7 * * *"}
	elif name == API:
		kind = {"script_type": "API", "api_method": "mg_lich_thang"}
	else:
		kind = {"script_type": "DocType Event", "reference_doctype": "Note", "doctype_event": "Before Save"}
	return frappe.get_doc({"doctype": "Server Script", "name": name, "script": "pass", **kind}).insert(
		ignore_permissions=True
	)


def make_client_script(name):
	return frappe.get_doc(
		{"doctype": "Client Script", "name": name, "dt": "Note", "view": "Form", "enabled": 1, "script": ""}
	).insert(ignore_permissions=True)


class TestDisableConvertedScripts(PerTestRollback, FrappeTestCase):
	def setUp(self):
		# Bản đồ Server Script nằm trong cache Redis, không theo rollback: xoá sau khi lớp đã rollback xong.
		self.addClassCleanup(frappe.cache.delete_value, "server_script_map")
		for name in (*SERVER, *CLIENT, OTHER_SERVER, OTHER_CLIENT):
			doctype = "Client Script" if name in (*CLIENT, OTHER_CLIENT) else "Server Script"
			frappe.db.delete(doctype, {"name": name})
		frappe.db.delete("Scheduled Job Type", {"server_script": ["in", [*SERVER, OTHER_SERVER]]})

	def state(self):
		return {
			"server": {
				n: frappe.db.get_value("Server Script", n, "disabled") for n in (*SERVER, OTHER_SERVER)
			},
			"client": {
				n: frappe.db.get_value("Client Script", n, "enabled") for n in (*CLIENT, OTHER_CLIENT)
			},
			"job": frappe.db.get_value("Scheduled Job Type", {"server_script": DAILY}, "stopped"),
		}

	def test_disable_converted_scripts(self):
		for name in (*SERVER, OTHER_SERVER):
			make_server_script(name)
		for name in (*CLIENT, OTHER_CLIENT):
			make_client_script(name)
		# Script lịch chạy hằng ngày có Scheduled Job Type riêng, đang chạy.
		self.assertEqual(self.state()["job"], 0)

		patch_module.execute()

		expected = {
			"server": {**dict.fromkeys(SERVER, 1), OTHER_SERVER: 0},
			"client": {**dict.fromkeys(CLIENT, 0), OTHER_CLIENT: 1},
			"job": 1,
		}
		self.assertEqual(self.state(), expected)
		self.assertIsNone(frappe.cache.get_value("server_script_map"))
		# Tắt, không xoá: còn quay lại được.
		self.assertEqual(frappe.db.count("Server Script", {"name": ["in", SERVER]}), 5)
		self.assertEqual(frappe.db.count("Client Script", {"name": ["in", CLIENT]}), 2)

		# Chạy lại không lỗi, không đổi gì.
		patch_module.execute()
		self.assertEqual(self.state(), expected)

	def test_scripts_missing_on_the_site_are_skipped(self):
		make_server_script(SERVER[0])
		make_client_script(CLIENT[0])
		counts = (frappe.db.count("Server Script"), frappe.db.count("Client Script"))

		patch_module.execute()
		patch_module.execute()

		self.assertEqual(frappe.db.get_value("Server Script", SERVER[0], "disabled"), 1)
		self.assertEqual(frappe.db.get_value("Client Script", CLIENT[0], "enabled"), 0)
		self.assertEqual((frappe.db.count("Server Script"), frappe.db.count("Client Script")), counts)
		self.assertIsNone(frappe.db.get_value("Scheduled Job Type", {"server_script": DAILY}))

	def test_names_match_the_old_patch_of_miyano_erp(self):
		"""Tên lấy từ `tat_script_cu` của `miyano_erp` (đã khớp kiểm kê 04/12): sai một ký tự là patch bỏ qua script đó."""
		skip_unless_on_bench(self)
		path = os.path.join(app_package_dir(OTHER_APP), "miyano_hr", "patches", "v1_0", "tat_script_cu.py")
		if not os.path.exists(path):
			self.skipTest("`tat_script_cu` đã gỡ khỏi `miyano_erp` (cùng phần cấu hình, sau bản xuất 04/12)")
		old = module_constants(path)
		self.assertEqual(sorted(SERVER), sorted(old["SERVER_SCRIPTS"]))
		self.assertEqual(sorted(CLIENT), sorted(old["CLIENT_SCRIPTS"]))

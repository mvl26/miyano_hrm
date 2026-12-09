# Copyright (c) 2026, Miyano Việt Nam.

"""Test của `scripts/inventory_fork.py` (Task 3). Chỉ dùng thư viện chuẩn, không cần git hay site.

Chạy từ gốc repo: ``python3 -m unittest discover -s scripts/tests -t .``
"""

import textwrap
import unittest

from scripts import inventory_fork as inv


def diff_cua(path: str, *body: str) -> str:
	"""Dựng đoạn ``git diff -U0`` của một file từ các dòng thân (đã có dấu +/-)."""
	head = [
		f"diff --git a/{path} b/{path}",
		"index 1111111..2222222 100644",
		f"--- a/{path}",
		f"+++ b/{path}",
		"@@ -1,3 +1,0 @@",
	]
	return "\n".join(head + list(body)) + "\n"


class TestCopyrightNoise(unittest.TestCase):
	def test_copyright_only_change_is_ignored(self):
		"""File chỉ khác dòng copyright, license hoặc dòng trắng thì không vào bảng."""
		diff = diff_cua(
			"hrms/hr/doctype/appraisal/appraisal.py",
			"-# Copyright (c) 2018, Frappe Technologies Pvt. Ltd. and contributors",
			"-# For license information, please see license.txt",
			"-",
			"+# Copyright (c) 2026, Miyano Việt Nam.",
		) + diff_cua(
			"hrms/hr/doctype/job_offer/job_offer_list.js",
			"-// Copyright (c) 2020, Frappe Technologies Pvt. Ltd. and Contributors",
			"-// License: GNU General Public License v3. See license.txt",
			"+   ",
		)
		changes = [
			inv.Change("M", "hrms/hr/doctype/appraisal/appraisal.py"),
			inv.Change("M", "hrms/hr/doctype/job_offer/job_offer_list.js"),
		]
		rows = inv.build_rows(changes, inv.split_diff(diff))
		self.assertEqual(rows, [])

	def test_real_change_counts_only_non_noise_lines(self):
		diff = diff_cua(
			"hrms/hr/utils.py",
			"-# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors",
			"-",
			"-def a():",
			"+def a(x):",
			"+	return x",
		)
		rows = inv.build_rows([inv.Change("M", "hrms/hr/utils.py")], inv.split_diff(diff))
		self.assertEqual(len(rows), 1)
		self.assertEqual(rows[0].lines, "3")

	def test_markdown_heading_is_not_noise(self):
		"""Trong file .md, dấu # là tiêu đề chứ không phải comment: `## License` là thay đổi thật."""
		self.assertFalse(inv.is_noise_line("## License", "README.md"))
		self.assertTrue(inv.is_noise_line("# License: GNU General Public License v3", "hrms/setup.py"))
		self.assertTrue(inv.is_noise_line("   ", "README.md"))

	def test_binary_change_is_kept(self):
		diff = (
			"diff --git a/hrms/public/manifest/favicon-196.png b/hrms/public/manifest/favicon-196.png\n"
			"index 1111111..2222222 100644\n"
			"Binary files a/hrms/public/manifest/favicon-196.png and "
			"b/hrms/public/manifest/favicon-196.png differ\n"
		)
		rows = inv.build_rows([inv.Change("M", "hrms/public/manifest/favicon-196.png")], inv.split_diff(diff))
		self.assertEqual([r.lines for r in rows], ["nhị phân"])


class TestExclusion(unittest.TestCase):
	def test_excluded_paths(self):
		for path in (
			".github/workflows/ci.yml",
			"frontend/node_modules/x/index.js",
			"frappe-ui/src/a.vue",
			"frontend/frappe-ui/src/a.vue",
		):
			self.assertTrue(inv.is_excluded(path), path)
		self.assertFalse(inv.is_excluded("hrms/hooks.py"))

	def test_name_status_parsing_keeps_rename_target(self):
		text = "A\thrms/a.py\nM\thrms/b.py\nD\thrms/c.py\nR100\thrms.png\tdocs/hrms.png\nM\t.github/x.yml\n"
		changes = inv.parse_name_status(text)
		self.assertEqual(
			[(c.status, c.path, c.old_path) for c in changes],
			[
				("A", "hrms/a.py", None),
				("M", "hrms/b.py", None),
				("D", "hrms/c.py", None),
				("R", "docs/hrms.png", "hrms.png"),
			],
		)


class TestTaskRules(unittest.TestCase):
	def test_task_assigned_by_path_rules(self):
		self.assertEqual(inv.assign_task("hrms/vn_payroll/mvl.py"), "13")
		self.assertEqual(inv.assign_task("hrms/hr/doctype/business_trip/business_trip.py", "A"), "12")
		self.assertEqual(inv.assign_task("hrms/hr/doctype/business_trip/business_trip.json", "A"), "12")
		self.assertEqual(
			inv.assign_task("hrms/hr/doctype/work_calendar_day/work_calendar_day.json", "A"), "6"
		)
		self.assertEqual(inv.assign_task("hrms/hr/doctype/attendance_code/attendance_code.py", "A"), "7")
		self.assertEqual(
			inv.assign_task("hrms/payroll/report/mvl_salary_register/mvl_salary_register.py"), "13"
		)
		self.assertEqual(inv.assign_task("hrms/hr/working_hours.py", "A"), "14")
		self.assertEqual(inv.assign_task("frontend/src/views/leave/Form.vue"), "18")

	def test_standard_doctype_json_goes_to_task_5(self):
		"""JSON của DocType chuẩn bị fork sửa thuộc Task 5, JSON của DocType mới thuộc task nghiệp vụ."""
		self.assertEqual(inv.assign_task("hrms/payroll/doctype/salary_slip/salary_slip.json", "M"), "5")
		self.assertEqual(inv.assign_task("hrms/hr/doctype/shift_type/shift_type.json", "M"), "5")
		self.assertEqual(inv.assign_task("hrms/hr/doctype/shift_type/shift_type.py", "M"), "8")

	def test_unknown_path_gets_question_mark(self):
		self.assertEqual(inv.assign_task("khong_ai_biet/x.py", "A", overrides={}), "?")


class TestCarryManualCells(unittest.TestCase):
	def test_rerun_keeps_cells_filled_by_later_tasks(self):
		"""Chạy lại script không được xoá đích/cách/xong mà các task sau đã điền."""
		old = textwrap.dedent(
			"""\
			<!-- bang:files -->
			| trạng thái (A/M/D/R) | đường dẫn | số dòng đổi thật | task | đích | cách | xong |
			|---|---|---|---|---|---|---|
			| M | `hrms/hr/utils.py` | 11 | 8 | `miyano_hrm/x.py` | CorePatch | 09/12 |
			| A | `hrms/a.py` | 3 | 5 |  |  |  |
			<!-- /bang:files -->
			"""
		)
		kept = inv.read_manual_cells(old, "files", key_cols=(1,), cell_cols=(4, 5, 6))
		self.assertEqual(kept[("`hrms/hr/utils.py`",)], ("`miyano_hrm/x.py`", "CorePatch", "09/12"))
		self.assertNotIn(("`hrms/a.py`",), kept)

	def test_hand_written_tail_is_preserved(self):
		old = "# Tiêu đề\nsinh ra\n" + inv.HAND_MARKER + "\n## Cloud\nviết tay\n"
		self.assertEqual(inv.hand_written_tail(old), inv.HAND_MARKER + "\n## Cloud\nviết tay\n")
		self.assertEqual(inv.hand_written_tail(None), "")


class TestHolidayReaders(unittest.TestCase):
	SRC = textwrap.dedent(
		"""\
		import frappe
		from erpnext.setup.doctype.employee.employee import is_holiday


		def get_holiday_dates(employee, start, end):
			return frappe.get_all("Holiday", filters={"parent": "HL"}, pluck="holiday_date")


		def count_days(employee, start, end):
			return len(get_holiday_dates(employee, start, end))


		def calls_dispatcher(employee):
			return count_days(employee, 1, 2)


		class Req:
			def should_mark(self, day):
				return not is_holiday(self.employee, day)

			def unrelated(self):
				return 1
		"""
	)

	def test_readers_found_directly_via_helpers_and_holiday_named_wrappers(self):
		found = inv.holiday_readers({"hrms/x.py": self.SRC})
		self.assertEqual(
			sorted(found),
			[
				("hrms/x.py", "Req.should_mark"),
				("hrms/x.py", "count_days"),
				("hrms/x.py", "get_holiday_dates"),
			],
		)
		self.assertEqual(found[("hrms/x.py", "get_holiday_dates")], "trực tiếp")
		self.assertEqual(found[("hrms/x.py", "Req.should_mark")], "`is_holiday`")
		self.assertEqual(found[("hrms/x.py", "count_days")], "`get_holiday_dates`")

	def test_callee_resolved_by_import_not_by_name_alone(self):
		"""Hai hàm cùng tên ở hai file: hàm gọi chỉ trỏ tới hàm mà nó import, không đoán theo tên."""
		keys = {
			("hrms/api.py", "get_holidays_for_employee"),
			("hrms/hr/utils.py", "get_holidays_for_employee"),
		}
		imports = inv.imported_from("from hrms.hr.utils import get_holidays_for_employee\n")
		self.assertEqual(
			inv.resolve_callee(("hrms/reminders.py", "send"), "get_holidays_for_employee", keys, imports),
			[("hrms/hr/utils.py", "get_holidays_for_employee")],
		)
		self.assertEqual(inv.resolve_callee(("hrms/x.py", "f"), "get_holidays_for_employee", keys, {}), [])

	def test_fork_status(self):
		base = {"hrms/x.py": self.SRC}
		fork_src = self.SRC.replace("return not is_holiday(self.employee, day)", "return is_working_day(day)")
		fork = {"hrms/x.py": fork_src.replace("def count_days", "def count_days_renamed")}
		self.assertEqual(inv.fork_status(("hrms/x.py", "Req.should_mark"), base, fork), "fork đã vá")
		self.assertEqual(inv.fork_status(("hrms/x.py", "get_holiday_dates"), base, fork), "chưa vá")
		self.assertEqual(inv.fork_status(("hrms/x.py", "count_days"), base, fork), "fork đã vá")
		self.assertEqual(inv.fork_status(("hrms/x.py", "moi_o_1564"), base, fork), "mới ở 15.64")


if __name__ == "__main__":
	unittest.main()

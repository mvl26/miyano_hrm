#!/usr/bin/env python3
# Copyright (c) 2026, Miyano Việt Nam.

"""Kiểm kê fork `hrms` so với bản gốc (Task 3 của plan tách `hrms`).

Sinh ``docs/inventory-tach-hrms.md``: mỗi file fork đổi một dòng, cùng các mục đo được từ git (tổng số,
"upstream sửa trùng", "Holiday List"). Chỉ dùng thư viện chuẩn và ``git``.

Lệnh::

    python3 scripts/inventory_fork.py --ref $REF --base v15.51.0 --fork 0c2e5de \\
        --out docs/inventory-tach-hrms.md

Chạy lại an toàn:

- ô ``đích``/``cách``/``xong`` mà các task sau đã điền được giữ lại theo đường dẫn (hoặc theo hàm, ở bảng
  Holiday List);
- mọi thứ từ dòng ``HAND_MARKER`` trở xuống (mục viết tay: Cloud, Từ ``miyano_erp``) được chép nguyên.

Muốn đổi task của một file thì sửa ``TASK_RULES`` hoặc ``GAN_TAY`` ở dưới, không sửa tay trong bảng.
"""

import argparse
import ast
import fnmatch
import functools
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_UP = "v15.64.12"
HAND_MARKER = "<!-- viet-tay: script giu nguyen moi thu tu dong nay tro xuong -->"
FILES_HEADER = "| trạng thái (A/M/D/R) | đường dẫn | số dòng đổi thật | task | đích | cách | xong |"
BINARY = "nhị phân"

# ---------------------------------------------------------------------------------------------------
# Lọc
# ---------------------------------------------------------------------------------------------------

EXCLUDED_PREFIXES = (".github/",)
EXCLUDED_PARTS = ("node_modules/", "frappe-ui/")

COMMENT_START = re.compile(r"^\s*(#|//|/\*|\*|<!--)")
COPYRIGHT_WORD = re.compile(r"copyright|license", re.IGNORECASE)


def is_excluded(path: str) -> bool:
	"""Bỏ ``node_modules/``, ``frappe-ui/`` (ở bất kỳ tầng nào) và ``.github/``."""
	if path.startswith(EXCLUDED_PREFIXES):
		return True
	return any(path.startswith(part) or f"/{part}" in path for part in EXCLUDED_PARTS)


def is_noise_line(line: str, path: str) -> bool:
	"""Dòng nhiễu: dòng trắng, hoặc dòng comment nhắc copyright/license (``# Copyright…``,
	``// License…``, ``# For license information…``, ``# See license.txt``).

	Trong file ``.md``, ``#`` là tiêu đề chứ không phải comment, nên chỉ dòng trắng là nhiễu.
	"""
	if not line.strip():
		return True
	if path.endswith(".md"):
		return False
	return bool(COMMENT_START.match(line) and COPYRIGHT_WORD.search(line))


# ---------------------------------------------------------------------------------------------------
# Đọc diff
# ---------------------------------------------------------------------------------------------------


@dataclass
class Change:
	"""Một dòng của ``git diff --name-status``. ``old_path`` chỉ có khi đổi tên."""

	status: str
	path: str
	old_path: str | None = None


@dataclass
class FileDiff:
	"""Thân diff ``-U0`` của một file: các dòng +/- (bỏ header), và cờ nhị phân."""

	lines: list[str] = field(default_factory=list)
	binary: bool = False


@dataclass
class Row:
	status: str
	path: str
	lines: str
	task: str
	old_path: str | None = None

	@property
	def shown_path(self) -> str:
		if self.old_path:
			return f"`{self.old_path}` → `{self.path}`"
		return f"`{self.path}`"


def parse_name_status(text: str) -> list[Change]:
	"""Đọc ``git diff --name-status -M``; bỏ đường dẫn bị loại (``is_excluded``)."""
	changes = []
	for line in text.splitlines():
		if not line.strip():
			continue
		parts = line.split("\t")
		status = parts[0][0]
		if status == "R":
			change = Change("R", parts[2], parts[1])
		else:
			change = Change(status, parts[1])
		if not is_excluded(change.path):
			changes.append(change)
	return changes


def path_from_diff_header(line: str) -> str | None:
	"""``diff --git a/P b/P`` -> ``P`` khi hai vế bằng nhau (không đổi tên)."""
	rest = line[len("diff --git a/") :]
	half = (len(rest) - len(" b/")) // 2
	left, right = rest[:half], rest[half + len(" b/") :]
	if rest[half : half + len(" b/")] == " b/" and left == right:
		return left
	return None


def split_diff(text: str) -> dict[str, FileDiff]:
	"""Tách output ``git diff -U0`` thành từng file, khoá theo đường dẫn mới (vế ``b/``)."""
	diffs: dict[str, FileDiff] = {}
	current: FileDiff | None = None
	in_header = False
	for line in text.splitlines():
		if line.startswith("diff --git "):
			current = FileDiff()
			in_header = True
			path = path_from_diff_header(line)
			if path:
				diffs[path] = current
			continue
		if current is None:
			continue
		if in_header:
			if line.startswith("rename to "):
				diffs[line[len("rename to ") :]] = current
			elif line.startswith("+++ b/"):
				diffs[line[len("+++ b/") :]] = current
			elif line.startswith("--- a/") and not any(v is current for v in diffs.values()):
				diffs[line[len("--- a/") :]] = current
			elif line.startswith("Binary files "):
				current.binary = True
				match = re.search(r" and (?:b/(.*)|/dev/null) differ$", line)
				if match and match.group(1):
					diffs[match.group(1)] = current
				elif line.startswith("Binary files a/"):
					diffs[line[len("Binary files a/") :].split(" and ")[0]] = current
			elif line.startswith("@@"):
				in_header = False
			continue
		if line.startswith(("+", "-")):
			current.lines.append(line[1:])
	return diffs


def count_real_lines(diff: FileDiff | None, path: str) -> str:
	"""Số dòng +/- không phải nhiễu; ``nhị phân`` với file nhị phân."""
	if diff is None:
		return "0"
	if diff.binary:
		return BINARY
	return str(sum(1 for line in diff.lines if not is_noise_line(line, path)))


def build_rows(changes: list[Change], diffs: dict[str, FileDiff]) -> list[Row]:
	"""Một dòng cho mỗi file đổi thật. File sửa (M) chỉ khác nhiễu copyright thì bỏ."""
	rows = []
	for change in changes:
		if is_excluded(change.path):
			continue
		lines = count_real_lines(diffs.get(change.path), change.path)
		if change.status == "M" and lines == "0":
			continue
		rows.append(
			Row(change.status, change.path, lines, assign_task(change.path, change.status), change.old_path)
		)
	return rows


# ---------------------------------------------------------------------------------------------------
# Gán task
# ---------------------------------------------------------------------------------------------------

# Quy tắc lấy từ danh sách "Nguồn:" của Task 5-18 trong plan. Thứ tự quan trọng: khớp đầu tiên thắng.
# `*` của fnmatch khớp cả dấu "/". Nhiều task cùng sửa một file thì ghi "6,7".
TASK_RULES: list[tuple[str, str]] = [
	# Task 5: cấu hình nền
	("hrms/fixtures/*", "5"),
	("hrms/seed_data/*", "5"),
	("hrms/setup_vn_defaults.py", "5"),
	("hrms/db_utils.py", "5"),
	("hrms/tests/test_setup_vn_defaults.py", "5"),
	("hrms/tests/test_employee_identity_fields.py", "5"),
	# Task 6: lịch làm việc, ngày lễ
	("hrms/hr/doctype/work_calendar_settings/*", "6"),
	("hrms/hr/doctype/work_calendar_day/*", "6"),
	("hrms/hr/work_schedule.py", "6"),
	("hrms/hr/tests/test_work_schedule.py", "6"),
	("hrms/setup_vn_holiday.py", "6"),
	("hrms/utils/holiday_list.py", "6"),
	("hrms/api/__init__.py", "6"),
	("hrms/hr/doctype/attendance/attendance.py", "6,7"),
	("hrms/hr/doctype/leave_application/leave_application.py", "6,11"),
	("hrms/hr/doctype/upload_attendance/*", "6"),
	("hrms/hr/report/employees_working_on_a_holiday/*", "6"),
	("hrms/tests/work_calendar_fixture.py", "6"),
	("hrms/tests/test_work_calendar_fixture.py", "6"),
	("hrms/tests/test_work_calendar_integration.py", "6"),
	("hrms/tests/test_holiday_separation_e2e.py", "6"),
	("hrms/tests/test_setup_vn_holiday.py", "6"),
	("hrms/tests/test_leave_on_public_holiday.py", "6"),
	("hrms/tests/test_manual_attendance_on_rest_day.py", "6"),
	# Task 7: mã công
	("hrms/hr/doctype/attendance_code/*", "7"),
	("hrms/hr/doctype/attendance_correction_log/*", "7"),
	("hrms/hr/doctype/attendance/*", "7"),
	("hrms/hr/attendance_code_sync.py", "7"),
	("hrms/hr/attendance_category.py", "7"),
	("hrms/hr/attendance_legend.py", "7"),
	("hrms/hr/leave_type_code.py", "7"),
	("hrms/hr/doctype/leave_type/leave_type.js", "7"),
	("hrms/tests/test_backfill_attendance_codes.py", "7"),
	("hrms/tests/test_half_day_leave_other_half.py", "7,11"),
	# Task 8: chấm công tự động
	("hrms/hr/doctype/employee_checkin/*", "8"),
	("hrms/hr/doctype/shift_type/*", "8"),
	("hrms/hr/attendance_exempt.py", "8"),
	("hrms/hr/period_lock.py", "8"),
	("hrms/rebuild_attendance_from_checkin.py", "8"),
	("hrms/skip_attendance_diag.py", "8"),
	("hrms/hr/doctype/shift_location/shift_location.js", "8"),
	("hrms/hr/utils.py", "8"),
	("hrms/tests/test_rebuild_attendance_from_checkin.py", "8"),
	("hrms/tests/test_skip_attendance_diag.py", "8"),
	("hrms/tests/test_half_day_request_with_checkin.py", "8"),
	("hrms/tests/test_flex_shift_payroll_gate.py", "8,13"),
	# Task 9: báo cáo và soát chấm công
	("hrms/hr/report/monthly_attendance_report/*", "9"),
	("hrms/hr/report/monthly_attendance_sheet/*", "9"),
	("hrms/hr/page/attendance_review/*", "9"),
	("hrms/hr/attendance_review.py", "9"),
	("hrms/hr/attendance_xlsx.py", "9"),
	("hrms/miyano_xlsx.py", "9"),
	("hrms/hr/employee_picker.js", "9"),
	("hrms/tests/test_timekeeping_api_permissions.py", "9"),
	("hrms/tests/test_timekeeping_e2e.py", "9"),
	# Task 10: Bảng Công Tháng
	("hrms/hr/doctype/monthly_attendance_sheet/*", "10"),
	("hrms/hr/doctype/monthly_attendance_sheet_detail/*", "10"),
	("hrms/hr/print_format/monthly_attendance_sheet/*", "10"),
	# Task 11: yêu cầu chấm công, nghỉ phép
	("hrms/hr/doctype/attendance_request/*", "11"),
	("hrms/hr/doctype/leave_application/*", "11"),
	("hrms/hr/doctype/compensatory_leave_request/compensatory_leave_request.py", "11"),
	("hrms/setup_vn_leave.py", "11"),
	("hrms/tests/test_setup_vn_leave.py", "11"),
	# Task 12: công tác
	("hrms/hr/doctype/business_trip/*", "12"),
	("hrms/hr/doctype/business_trip_traveler/*", "12"),
	("hrms/hr/doctype/expense_invoice/*", "12"),
	("hrms/hr/print_format/giay_di_duong/*", "12"),
	("hrms/hr/print_format/qd_cu_di_cong_tac/*", "12"),
	# Task 13: lương MVL
	("hrms/vn_payroll/*", "13"),
	("hrms/hr/doctype/mvl_tax_bracket/*", "13"),
	("hrms/hr/doctype/mvl_grossup_bracket/*", "13"),
	("hrms/payroll/doctype/payroll_settings/payroll_settings.py", "13"),
	("hrms/payroll/doctype/salary_slip/*", "13"),
	("hrms/payroll/doctype/payroll_entry/*", "13"),
	("hrms/payroll/report/mvl_salary_register/*", "13"),
	("hrms/hr/print_format/phieu_luong_mvl/*", "13"),
	("hrms/payroll_gate.py", "13"),
	("hrms/attendance_payroll_consistency.py", "13"),
	("hrms/payroll/report/income_tax_deductions/*", "13"),
	("hrms/tests/test_payroll_gate.py", "13"),
	# Task 14: giờ làm
	("hrms/hr/working_hours.py", "14"),
	("hrms/hr/report/employee_working_hours/*", "14"),
	("hrms/hr/dashboard_chart_source/working_hours_*", "14"),
	("hrms/hr/dashboard_chart/working_hours_*", "14"),
	("hrms/hr/number_card/*", "14"),
	("hrms/hr/hr_dashboard/working_hours/*", "14"),
	("hrms/hr/tests/test_working_hours.py", "14"),
	# Task 15: phần sửa lẻ còn lại của core
	("hrms/controllers/employee_boarding_controller.py", "15"),
	("hrms/overrides/company.py", "15"),
	("hrms/install.py", "15"),
	("hrms/uninstall.py", "15"),
	("hrms/setup.py", "15"),
	("hrms/patches/post_install/create_country_fixtures.py", "15"),
	("hrms/patches/v15_0/check_version_compatibility_with_frappe.py", "15"),
	("hrms/regional/*", "15"),
	("hrms/subscription_utils.py", "15"),
	# Task 17: workspace, bản dịch, branding
	("hrms/hr/workspace/*", "17"),
	("hrms/payroll/workspace/*", "17"),
	("hrms/translations/*", "17"),
	("hrms/tests/test_vn_translations.py", "17"),
	("hrms/tests/test_workspace_links.py", "17"),
	# Task 18: PWA và roster
	("frontend/*", "18"),
	("roster/*", "18"),
]

# Gán tay ở Step 4 cho file không khớp quy tắc nào ở trên (lý do ở comment). Khớp trước TASK_RULES.
GAN_TAY: dict[str, str] = {
	# Harness test đã chép ở Task 2.
	"hrms/tests/isolation.py": "2",
	"hrms/tests/test_isolation.py": "2",
	"hrms/tests/vn_test_utils.py": "2",
	# Test của tính năng nằm trong thư mục chung.
	"hrms/hr/tests/test_attendance_category.py": "7",
	"hrms/hr/tests/test_attendance_code_sync.py": "7",
	"hrms/hr/tests/test_leave_type_code.py": "7",
	"hrms/hr/tests/test_custom_leave_type_end_to_end.py": "7",
	"hrms/hr/tests/test_attendance_exempt.py": "8",
	"hrms/hr/tests/test_period_lock.py": "8",
	"hrms/hr/tests/test_attendance_review.py": "9",
	"hrms/hr/tests/test_standard_hours.py": "6",  # work_schedule.standard_hours_between
	"hrms/tests/test_holiday_separation_migration.py": "6",  # test của patch tách lịch tuần
	"hrms/tests/test_merge_mvl_payroll_settings.py": "13",
	"hrms/tests/test_utils.py": "6",  # set_work_calendar_defaults cho site test
	# Test upstream bị fork sửa để chạy với dữ liệu Miyano (lịch tuần, erpnext fork, bỏ India/UAE).
	"hrms/hr/doctype/employee_advance/test_employee_advance.py": "12",
	"hrms/hr/doctype/expense_claim/test_expense_claim.py": "12",
	"hrms/hr/doctype/employee_transfer/test_employee_transfer.py": "15",
	"hrms/hr/doctype/full_and_final_statement/test_full_and_final_statement.py": "15",
	"hrms/hr/doctype/shift_assignment_tool/test_shift_assignment_tool.py": "8",
	"hrms/hr/report/shift_attendance/test_shift_attendance.py": "8",
	"hrms/hr/report/leave_ledger/test_leave_ledger.py": "11",
	"hrms/payroll/doctype/bulk_salary_structure_assignment/test_bulk_salary_structure_assignment.py": "15",
	"hrms/payroll/doctype/employee_tax_exemption_declaration/test_employee_tax_exemption_declaration.py": "15",
	"hrms/payroll/doctype/employee_tax_exemption_proof_submission/test_employee_tax_exemption_proof_submission.py": "15",
	"hrms/payroll/doctype/gratuity/test_gratuity.py": "15",
	# Mẫu in và onboarding chuẩn bị sửa.
	"hrms/payroll/print_format/salary_slip_standard/salary_slip_standard.json": "13",
	"hrms/payroll/module_onboarding/payroll/payroll.json": "15",
	# Hook gom nhiều nghiệp vụ: mỗi task chuyển phần hook của mình (fixtures ở 5, branding ở 17).
	"hrms/hooks.py": "5-17",
	# 14 patch v15_0 đã chạy trên production: không chuyển (spec 5.3); task nghiệp vụ xét logic
	# khởi tạo cho site mới. patches.txt: patch tách ở Task 19.
	"hrms/patches.txt": "19",
	"hrms/patches/v15_0/backfill_attendance_codes.py": "7",
	"hrms/patches/v15_0/recompute_work_credit_as_paid_cong.py": "7",
	"hrms/patches/v15_0/rename_custom_cong.py": "7",
	"hrms/patches/v15_0/remove_weekly_off_from_holiday_list.py": "6",
	"hrms/patches/v15_0/rename_lunar_holiday_doctype.py": "6",
	"hrms/patches/v15_0/rename_bang_cham_cong_thang_report.py": "9",
	"hrms/patches/v15_0/backfill_sheet_total_paid_days.py": "10",
	"hrms/patches/v15_0/rename_bang_cong_thang_doctypes.py": "10",
	"hrms/patches/v15_0/rename_sheet_detail_fields.py": "10",
	"hrms/patches/v15_0/repair_half_day_leave_other_half_absent.py": "11",
	"hrms/patches/v15_0/rename_cong_tac_doctypes.py": "12",
	"hrms/patches/v15_0/setup_cong_tac_workflow.py": "12",
	"hrms/patches/v15_0/merge_mvl_payroll_settings.py": "13",
	"hrms/patches/v15_0/rename_bang_luong_mvl_report.py": "13",
	# Patch India bị fork xoá: theo phần xoá regional ở Task 15.
	"hrms/patches/*/create_marginal_relief_field_for_india_localisation.py": "15",
	# Branding: logo của app (app_logo_url), ảnh README.
	"hrms/public/images/*": "17",
	"hrms/hrms.png": "17",
	"docs/hrms.png": "17",
	# Ảnh PWA (manifest, splash) thuộc giao diện /hrms.
	"hrms/public/manifest/*": "18",
	# Cấu hình repo, tên gói, giấy phép: Task 15 xếp loại "bỏ, theo upstream".
	".pre-commit-config.yaml": "15",
	"README.md": "15",
	"commitlint.config.js": "15",
	"package.json": "15",
	"pyproject.toml": "15",
	"yarn.lock": "15",
	"license.txt": "15",
	"CODE_OF_CONDUCT.md": "15",
	# Tài liệu, spec, công cụ AI và công cụ kiểm của fork: giữ ở fork làm kho tra cứu; Task 21 chốt.
	"CLAUDE.md": "21",
	".claude/*": "21",
	"docs/*": "21",
	"scripts/*": "21",
}

STANDARD_DOCTYPE_JSON = re.compile(r"^hrms/[^/]+/doctype/([^/]+)/\1\.json$")


def assign_task(path: str, status: str = "M", overrides: dict[str, str] | None = None) -> str:
	"""Task của một file: gán tay trước, rồi JSON DocType chuẩn bị sửa (Task 5), rồi ``TASK_RULES``.

	Không khớp gì thì ``?``.
	"""
	for pattern, task in (GAN_TAY if overrides is None else overrides).items():
		if fnmatch.fnmatchcase(path, pattern):
			return task
	if status == "M" and STANDARD_DOCTYPE_JSON.match(path):
		return "5"
	for pattern, task in TASK_RULES:
		if fnmatch.fnmatchcase(path, pattern):
			return task
	return "?"


# ---------------------------------------------------------------------------------------------------
# Holiday List (spec mục 5.8)
# ---------------------------------------------------------------------------------------------------

# Hàm của erpnext mà hrms gọi để đọc Holiday List: `is_holiday` (employee.py và holiday_list.py),
# `get_holiday_list_for_employee`. Hàm của chính hrms có chữ "holiday" trong tên và đọc Holiday List
# (như `hr.utils.get_holidays_for_employee`) được thêm dần khi tìm thấy.
HOLIDAY_SEEDS = frozenset({"is_holiday", "get_holiday_list_for_employee"})
HOLIDAY_DOCTYPES = frozenset({"Holiday", "Holiday List"})
DB_READ_CALLS = frozenset(
	{
		"get_all",
		"get_list",
		"get_doc",
		"get_cached_doc",
		"get_value",
		"get_cached_value",
		"get_values",
		"exists",
		"count",
		"DocType",
	}
)

# Hàm mà fork có sửa nhưng KHÔNG sửa phần đọc ngày nghỉ: vẫn tính là "chưa vá".
HOLIDAY_STATUS_OVERRIDES: dict[tuple[str, str], tuple[str, str]] = {
	(
		"hrms/controllers/employee_boarding_controller.py",
		"EmployeeBoardingController.create_task_and_notify_user",
	): ("chưa vá", "fork chỉ sửa mô tả task (`activity_name`), không sửa phần ngày nghỉ"),
	("hrms/hr/report/monthly_attendance_sheet/monthly_attendance_sheet.py", "get_data"): (
		"chưa vá",
		"fork chỉ thêm `net_hours_map`, không sửa phần ngày nghỉ",
	),
}

# Task của hàm "fork đã vá" / "mới ở 15.64" theo lớp (theo danh sách Nguồn của plan). Hàm cấp module lấy
# task đầu tiên của file.
HOLIDAY_TASK_BY_CLASS = {
	"AttendanceRequest": "11",
	"LeaveApplication": "11",
	"ShiftType": "8",
	"SalarySlip": "13",
	"EmployeeBoardingController": "15",
}


def is_python_source_to_scan(path: str) -> bool:
	"""File ``.py`` của ``hrms/`` trừ test và patch (patch đã chạy, không phải hành vi)."""
	name = path.rsplit("/", 1)[-1]
	return (
		path.startswith("hrms/")
		and path.endswith(".py")
		and "/tests/" not in path
		and not name.startswith("test_")
		and not path.startswith("hrms/patches/")
	)


def functions_of(src: str) -> dict[str, ast.AST]:
	"""Mọi hàm trong mã nguồn, khoá theo tên đầy đủ: ``f``, ``Lop.f``, ``f.g`` (hàm lồng)."""
	out: dict[str, ast.AST] = {}

	def visit(node: ast.AST, prefix: str) -> None:
		for child in ast.iter_child_nodes(node):
			if isinstance(child, ast.FunctionDef | ast.AsyncFunctionDef):
				out[prefix + child.name] = child
				visit(child, f"{prefix}{child.name}.")
			elif isinstance(child, ast.ClassDef):
				visit(child, f"{prefix}{child.name}.")

	visit(ast.parse(src), "")
	return out


def call_name(node: ast.Call) -> str | None:
	if isinstance(node.func, ast.Attribute):
		return node.func.attr
	if isinstance(node.func, ast.Name):
		return node.func.id
	return None


def reads_holiday_directly(fn: ast.AST) -> bool:
	"""Hàm tự đọc bảng Holiday / Holiday List: ``frappe.get_all("Holiday"…)``, ``qb.DocType("Holiday")``,
	``get_value("Holiday List"…)``… hoặc SQL có ``tabHoliday``."""
	for node in ast.walk(fn):
		if isinstance(node, ast.Constant) and isinstance(node.value, str) and "tabHoliday" in node.value:
			return True
		if isinstance(node, ast.Call) and call_name(node) in DB_READ_CALLS and node.args:
			first = node.args[0]
			if isinstance(first, ast.Constant) and first.value in HOLIDAY_DOCTYPES:
				return True
	return False


def calls_of(fn: ast.AST) -> set[str]:
	return {name for node in ast.walk(fn) if isinstance(node, ast.Call) and (name := call_name(node))}


def holiday_readers(sources: dict[str, str]) -> dict[tuple[str, str], str]:
	"""Hàm đọc Holiday List, và đọc qua đâu.

	Một hàm được tính nếu nó:

	1. tự đọc bảng Holiday / Holiday List (``trực tiếp``); hoặc
	2. gọi ``is_holiday`` hay ``get_holiday_list_for_employee`` của erpnext; hoặc
	3. gọi một hàm đã được tính mà tên có chữ ``holiday`` (``get_holidays_for_employee``,
	   ``get_holiday_dates_for_employee``, ``add_holidays``…). Lặp tới khi không thêm được hàm nào.

	Không lan qua hàm không mang tên ``holiday`` (ví dụ ``validate`` gọi ``validate_holidays`` thì
	được tính, nhưng hàm gọi ``validate`` thì không), để danh sách dừng ở chỗ thật sự dùng dữ liệu
	ngày nghỉ. Gọi theo tên, không phân giải import.
	"""
	info: dict[tuple[str, str], tuple[bool, set[str]]] = {}
	for path, src in sources.items():
		for qual, fn in functions_of(src).items():
			info[(path, qual)] = (reads_holiday_directly(fn), calls_of(fn))

	readers = {key for key, (direct, _) in info.items() if direct}
	while True:
		helper_names = HOLIDAY_SEEDS | {
			qual.rsplit(".", 1)[-1] for _, qual in readers if "holiday" in qual.rsplit(".", 1)[-1].lower()
		}
		added = {key for key, (_, calls) in info.items() if key not in readers and calls & helper_names}
		if not added:
			break
		readers |= added

	out = {}
	for key in readers:
		direct, calls = info[key]
		via = [f"`{name}`" for name in sorted(calls & helper_names)]
		out[key] = "; ".join((["trực tiếp"] if direct else []) + via)
	return out


def fork_status(
	key: tuple[str, str],
	base_sources: dict[str, str],
	fork_sources: dict[str, str],
	base_readers: set[tuple[str, str]] | None = None,
) -> str:
	"""``mới ở 15.64`` nếu bản gốc 15.51 chưa có hàm (hoặc hàm chưa đọc Holiday List); ``fork đã vá``
	nếu fork sửa thân hàm hoặc bỏ hàm; còn lại ``chưa vá``. So bằng ``ast.dump`` nên bỏ qua khác biệt
	về comment và định dạng."""
	path, qual = key
	base_fn = functions_cached(base_sources, path).get(qual)
	if base_fn is None or (base_readers is not None and key not in base_readers):
		return "mới ở 15.64"
	fork_fn = functions_cached(fork_sources, path).get(qual)
	if fork_fn is None or ast.dump(fork_fn) != ast.dump(base_fn):
		return "fork đã vá"
	return "chưa vá"


@functools.cache
def functions_of_text(src: str) -> dict[str, ast.AST]:
	return functions_of(src)


def functions_cached(sources: dict[str, str], path: str) -> dict[str, ast.AST]:
	src = sources.get(path)
	return functions_of_text(src) if src else {}


def holiday_task(path: str, qual: str) -> str:
	cls = qual.split(".", 1)[0] if "." in qual else None
	if cls in HOLIDAY_TASK_BY_CLASS:
		return HOLIDAY_TASK_BY_CLASS[cls]
	return assign_task(path).split(",")[0]


@dataclass
class HolidayRow:
	path: str
	qual: str
	via: str
	status: str
	task: str
	note: str = ""


def imported_from(src: str) -> dict[str, str]:
	"""``from a.b import c`` -> ``{"c": "a/b.py"}`` (chỉ import tuyệt đối)."""
	out = {}
	for node in ast.walk(ast.parse(src)):
		if isinstance(node, ast.ImportFrom) and node.module and not node.level:
			for alias in node.names:
				out[alias.asname or alias.name] = node.module.replace(".", "/") + ".py"
	return out


def resolve_callee(
	key: tuple[str, str], name: str, keys: set[tuple[str, str]], imports: dict[str, str]
) -> list[tuple[str, str]]:
	"""Hàm tên ``name`` mà ``key`` gọi: cùng lớp, rồi cùng file, rồi file mà tên đó được import từ.
	Không xác định được thì trả rỗng (không đoán)."""
	path, qual = key
	cls = qual.rsplit(".", 1)[0] if "." in qual else ""
	same = [k for k in keys if k[1].rsplit(".", 1)[-1] == name]
	for pick in (
		[k for k in same if k[0] == path and cls and k[1] == f"{cls}.{name}"],
		[k for k in same if k[0] == path and "." not in k[1]],
		[k for k in same if name in imports and k[0] == imports[name] and "." not in k[1]],
	):
		if pick:
			return pick
	return []


def build_holiday_rows(
	base_sources: dict[str, str], up_sources: dict[str, str], fork_sources: dict[str, str]
) -> list[HolidayRow]:
	up = holiday_readers(up_sources)
	base_readers = set(holiday_readers(base_sources))
	rows = []
	for key in sorted(up):
		status = fork_status(key, base_sources, fork_sources, base_readers)
		note = ""
		if key in HOLIDAY_STATUS_OVERRIDES:
			status, note = HOLIDAY_STATUS_OVERRIDES[key]
		task = holiday_task(*key) if status != "chưa vá" else "—"
		rows.append(HolidayRow(key[0], key[1], up[key], status, task, note))

	# Hàm "chưa vá" mà dữ liệu ngày nghỉ đến từ một hàm đã vá: ghi ra để task sau khỏi vá lại.
	patched = {(r.path, r.qual) for r in rows if r.status == "fork đã vá"}
	for row in rows:
		if row.status != "chưa vá":
			continue
		names = re.findall(r"`([^`]+)`", row.via)
		imports = imported_from(up_sources[row.path])
		via_patched = sorted(
			{
				callee[1]
				for name in names
				for callee in resolve_callee((row.path, row.qual), name, set(up), imports)
				if callee in patched
			}
		)
		if via_patched:
			extra = "đi theo " + ", ".join(f"`{q}`" for q in via_patched) + " (đã vá)"
			row.note = f"{row.note}; {extra}" if row.note else extra
	return rows


# ---------------------------------------------------------------------------------------------------
# Giữ phần viết tay khi chạy lại
# ---------------------------------------------------------------------------------------------------


def table_block(text: str, table_id: str) -> list[str]:
	start, end = f"<!-- bang:{table_id} -->", f"<!-- /bang:{table_id} -->"
	if start not in text or end not in text:
		return []
	return text.split(start, 1)[1].split(end, 1)[0].splitlines()


def split_row(line: str) -> list[str]:
	return [cell.strip() for cell in line.strip().strip("|").split("|")]


def read_manual_cells(
	text: str | None, table_id: str, key_cols: tuple[int, ...], cell_cols: tuple[int, ...]
) -> dict[tuple[str, ...], tuple[str, ...]]:
	"""Ô do người/task sau điền trong bảng cũ, khoá theo các cột khoá. Bỏ dòng mà các ô đều trống."""
	kept: dict[tuple[str, ...], tuple[str, ...]] = {}
	for line in table_block(text or "", table_id):
		if not line.startswith("|") or set(line.replace("|", "").strip()) <= {"-"}:
			continue
		cells = split_row(line)
		if len(cells) <= max(cell_cols) or cells[key_cols[0]] in ("đường dẫn", "file"):
			continue
		values = tuple(cells[i] for i in cell_cols)
		if any(values):
			kept[tuple(cells[i] for i in key_cols)] = values
	return kept


def hand_written_tail(text: str | None) -> str:
	"""Phần viết tay: từ ``HAND_MARKER`` tới hết file cũ."""
	if not text or HAND_MARKER not in text:
		return ""
	return HAND_MARKER + text.split(HAND_MARKER, 1)[1]


# ---------------------------------------------------------------------------------------------------
# Git
# ---------------------------------------------------------------------------------------------------


def git(ref: str, *args: str) -> str:
	return subprocess.run(
		["git", "-c", "core.quotepath=false", "-C", ref, *args],
		capture_output=True,
		text=True,
		check=True,
	).stdout


def read_blobs(ref: str, rev: str, paths: list[str]) -> dict[str, str]:
	"""Đọc nhiều file ở một bản bằng một tiến trình ``git cat-file --batch``."""
	proc = subprocess.run(
		["git", "-C", ref, "cat-file", "--batch"],
		input="".join(f"{rev}:{p}\n" for p in paths).encode(),
		capture_output=True,
		check=True,
	)
	out, data, pos = {}, proc.stdout, 0
	for path in paths:
		end = data.index(b"\n", pos)
		header = data[pos:end].decode()
		pos = end + 1
		if header.endswith("missing"):
			continue
		size = int(header.split()[2])
		out[path] = data[pos : pos + size].decode("utf-8", errors="replace")
		pos += size + 1
	return out


def python_sources(ref: str, rev: str) -> dict[str, str]:
	paths = [
		p for p in git(ref, "ls-tree", "-r", "--name-only", rev).splitlines() if is_python_source_to_scan(p)
	]
	sources = {}
	for path, src in read_blobs(ref, rev, paths).items():
		try:
			ast.parse(src)
		except SyntaxError:
			print(f"bỏ qua (không parse được): {rev}:{path}", file=sys.stderr)
			continue
		sources[path] = src
	return sources


def upstream_numstat(ref: str, base: str, up: str) -> dict[str, str]:
	"""Số dòng upstream đổi từ ``base`` tới ``up`` cho mỗi file (cộng + trừ; ``nhị phân``)."""
	out = {}
	for line in git(ref, "diff", "--numstat", "--no-renames", base, up).splitlines():
		added, deleted, path = line.split("\t", 2)
		out[path] = BINARY if added == "-" else str(int(added) + int(deleted))
	return out


# ---------------------------------------------------------------------------------------------------
# Viết markdown
# ---------------------------------------------------------------------------------------------------


def task_sort_key(task: str) -> tuple[int, str]:
	head = re.match(r"\d+", task)
	return (int(head.group()) if head else 99, task)


def render(
	args: argparse.Namespace,
	changes: list[Change],
	rows: list[Row],
	noise_count: int,
	up_stat: dict[str, str],
	up_files: set[str],
	holiday_rows: list[HolidayRow],
	old_text: str | None,
) -> str:
	by_status: dict[str, int] = {}
	for change in changes:
		by_status[change.status] = by_status.get(change.status, 0) + 1
	real_m = sum(1 for r in rows if r.status == "M")
	binary_m = sum(1 for r in rows if r.status == "M" and r.lines == BINARY)
	unassigned = sum(1 for r in rows if r.task == "?")
	per_task: dict[str, int] = {}
	for row in rows:
		per_task[row.task] = per_task.get(row.task, 0) + 1

	out = [
		"# Kiểm kê fork `hrms` `0c2e5de` so với bản gốc (Task 3)",
		"",
		"> **Phần sinh tự động** (mục 1 tới 4): chạy lại bằng",
		f"> `python3 scripts/inventory_fork.py --ref $REF --base {args.base} --fork {args.fork} "
		f"--out docs/inventory-tach-hrms.md`",
		f"> (`$REF` = `/home/miyano/frappe-ref/hrms`, bản upstream so trùng: `{args.up}`). Không sửa tay mục",
		"> 1-4 ngoài ba cột `đích`, `cách`, `xong`: script giữ ba cột này khi chạy lại (khoá theo đường dẫn,",
		"> hoặc theo hàm ở mục 4). Muốn đổi task của một file thì sửa `TASK_RULES` / `GAN_TAY` trong script.",
		"> **Phần viết tay** (mục 5 trở đi, sau dấu `viet-tay`): script chép nguyên khi chạy lại.",
		"",
		"## 1. Tổng số",
		"",
		f"So `{args.fork}` với `{args.base}`, bỏ `node_modules/`, `frappe-ui/`, `.github/`.",
		"",
		"| hạng mục | số file |",
		"|---|---|",
		f"| A (thêm) | {by_status.get('A', 0)} |",
		f"| M (sửa) có trong diff | {by_status.get('M', 0)} |",
		f"| M chỉ khác dòng copyright/license/dòng trắng, **bỏ** | {noise_count} |",
		f"| M sửa thật (vào bảng) | {real_m}, trong đó {binary_m} file nhị phân (ảnh) |",
		f"| D (xoá) | {by_status.get('D', 0)} |",
		f"| R (đổi tên) | {by_status.get('R', 0)} |",
		f"| Dòng trong bảng mục 2 | {len(rows)} |",
		f"| Dòng còn `?` | {unassigned} |",
		"",
		"Số dòng theo task: "
		+ ", ".join(f"{task}: {n}" for task, n in sorted(per_task.items(), key=lambda x: task_sort_key(x[0])))
		+ ".",
		"",
		"**Cách đếm.**",
		"",
		"- `số dòng đổi thật` = số dòng `+`/`-` của `git diff -U0`, trừ dòng trắng và dòng comment (`#`, `//`,",
		"  `/*`, `*`, `<!--`) có chữ `copyright` hoặc `license`. File `.md` chỉ trừ dòng trắng. File nhị phân",
		f"  ghi `{BINARY}`. File A/D đếm dòng của cả file; R100 là `0`.",
		"- File M mà số dòng đổi thật bằng 0 là nhiễu copyright, không vào bảng.",
		"- `task`: theo tiền tố đường dẫn lấy từ danh sách **Nguồn** của Task 5-18 trong plan (`TASK_RULES`);",
		"  file không có trong danh sách nào được gán tay ở Step 4 (`GAN_TAY`, lý do ở comment). JSON của",
		"  DocType chuẩn bị sửa thuộc Task 5. Nhiều task cùng sửa một file thì ghi `6,7`. `hooks.py` ghi `5-17`:",
		"  mỗi task chuyển phần hook của mình.",
		"- `đích`, `cách`, `xong`: task sau điền. Task 21 kiểm `grep -c '| *|'` bằng 0.",
		"",
		"## 2. Bảng file",
		"",
		"<!-- bang:files -->",
		FILES_HEADER,
		"|---|---|---|---|---|---|---|",
	]
	kept_files = read_manual_cells(old_text, "files", key_cols=(1,), cell_cols=(4, 5, 6))
	for row in sorted(rows, key=lambda r: (r.path, r.status)):
		cells = kept_files.get((row.shown_path,), ("", "", ""))
		out.append(f"| {row.status} | {row.shown_path} | {row.lines} | {row.task} | {' | '.join(cells)} |")
	out += [
		"<!-- /bang:files -->",
		"",
		f"## 3. Upstream sửa trùng file fork sửa (`{args.base}` → `{args.up}`)",
		"",
		f"File M thật của mục 2 mà upstream cũng đổi từ `{args.base}` tới `{args.up}`. Phần sửa của fork trên",
		"các file này phải đọc lại trên code 15.64. `xoá ở 15.64` = upstream bỏ file (bản dịch `.csv` chuyển",
		"sang `hrms/locale/*.po`).",
		"",
		"| đường dẫn | dòng fork đổi thật | dòng upstream đổi | task |",
		"|---|---|---|---|",
	]
	overlap = []
	for row in rows:
		if row.status != "M":
			continue
		if row.path not in up_files:
			overlap.append((row, "xoá ở 15.64", 10**9))
		elif row.path in up_stat:
			n = up_stat[row.path]
			overlap.append((row, n, int(n) if n.isdigit() else 0))
	for row, n, _weight in sorted(overlap, key=lambda x: (-x[2], x[0].path)):
		out.append(f"| `{row.path}` | {row.lines} | {n} | {row.task} |")

	kept_hol = read_manual_cells(old_text, "holiday", key_cols=(0, 1), cell_cols=(5, 6, 7))
	counts: dict[str, int] = {}
	for row in holiday_rows:
		counts[row.status] = counts.get(row.status, 0) + 1
	out += [
		"",
		"## 4. Holiday List (spec mục 5.8)",
		"",
		f"Hàm trong `hrms` `{args.up}` đọc Holiday List: **{len(holiday_rows)}** = "
		f"{counts.get('fork đã vá', 0)} fork đã vá + {counts.get('chưa vá', 0)} chưa vá + "
		f"{counts.get('mới ở 15.64', 0)} mới ở 15.64.",
		"",
		"**Cách đếm** (`holiday_readers` trong script):",
		"",
		"- Quét mọi file `.py` trong `hrms/` của bản upstream, trừ test và `hrms/patches/`.",
		"- Một hàm được tính nếu nó (1) tự đọc bảng `Holiday`/`Holiday List` (`frappe.get_all`, `get_value`,",
		"  `qb.DocType`… với tên DocType đó, hoặc SQL có `tabHoliday`), (2) gọi `is_holiday` hoặc",
		"  `get_holiday_list_for_employee` của `erpnext`, hoặc (3) gọi một hàm đã được tính mà tên có chữ",
		"  `holiday` (`get_holidays_for_employee`, `get_holiday_dates_for_employee`, `add_holidays`…). Không",
		"  lan qua hàm không mang tên `holiday`.",
		f"- `fork đã vá`: thân hàm ở `{args.fork}` khác `{args.base}` (so `ast.dump`, bỏ qua comment), hoặc fork",
		"  bỏ hàm. Hàm fork có sửa nhưng không đụng phần ngày nghỉ được xếp lại `chưa vá` bằng tay",
		"  (`HOLIDAY_STATUS_OVERRIDES`, lý do ở cột `cách`).",
		f"- `mới ở 15.64`: `{args.base}` chưa có hàm, hoặc hàm chưa đọc Holiday List.",
		"- Task của hàm đã vá theo danh sách Nguồn của plan: lớp `ShiftType` ở Task 8, `SalarySlip` ở Task 13,",
		"  `EmployeeBoardingController` ở Task 15, không chỉ Task 6 và 11.",
		"- Hàm `chưa vá`: giữ hành vi production, không vá. Cột `cách` ghi khi dữ liệu ngày nghỉ của hàm đi qua",
		"  một hàm đã vá (task của hàm kia vá thì hàm này theo). Dòng `chưa vá` do script viết trọn; muốn đổi",
		"  thì sửa `HOLIDAY_STATUS_OVERRIDES`.",
		"",
		"<!-- bang:holiday -->",
		"| file | hàm | đọc qua | fork | task | đích | cách | xong |",
		"|---|---|---|---|---|---|---|---|",
	]
	for row in holiday_rows:
		file_cell, fn_cell = f"`{row.path}`", f"`{row.qual}`"
		if row.status == "chưa vá":
			# Dòng "chưa vá" do script viết trọn: đổi thì sửa HOLIDAY_STATUS_OVERRIDES.
			cells = ("giữ hành vi production, ngoài phạm vi", row.note or "không vá", "không cần")
		else:
			cells = kept_hol.get((file_cell, fn_cell), ("", row.note, ""))
		out.append(
			f"| {file_cell} | {fn_cell} | {row.via} | {row.status} | {row.task} | {' | '.join(cells)} |"
		)
	out += ["<!-- /bang:holiday -->", ""]

	tail = hand_written_tail(old_text)
	if not tail:
		tail = HAND_MARKER + "\n\n## 5. Cloud (viết tay)\n\nChưa viết.\n"
	return "\n".join(out) + "\n" + tail


def main(argv: list[str] | None = None) -> int:
	parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
	parser.add_argument("--ref", required=True, help="clone có cả tag upstream và commit fork")
	parser.add_argument("--base", required=True, help="bản gốc của fork, ví dụ v15.51.0")
	parser.add_argument("--fork", required=True, help="commit fork, ví dụ 0c2e5de")
	parser.add_argument("--up", default=DEFAULT_UP, help=f"bản upstream đích (mặc định {DEFAULT_UP})")
	parser.add_argument("--out", required=True)
	args = parser.parse_args(argv)

	all_changes = parse_name_status(git(args.ref, "diff", "--name-status", "-M", args.base, args.fork))
	diffs = split_diff(git(args.ref, "diff", "-U0", "-M", args.base, args.fork))
	rows = build_rows(all_changes, diffs)
	noise_count = sum(1 for c in all_changes if c.status == "M") - sum(1 for r in rows if r.status == "M")

	up_files = set(git(args.ref, "ls-tree", "-r", "--name-only", args.up).splitlines())
	up_stat = upstream_numstat(args.ref, args.base, args.up)
	holiday_rows = build_holiday_rows(
		python_sources(args.ref, args.base),
		python_sources(args.ref, args.up),
		python_sources(args.ref, args.fork),
	)

	out_path = Path(args.out)
	old_text = out_path.read_text(encoding="utf-8") if out_path.exists() else None
	text = render(args, all_changes, rows, noise_count, up_stat, up_files, holiday_rows, old_text)
	out_path.write_text(text, encoding="utf-8")

	unassigned = [r.path for r in rows if r.task == "?"]
	print(f"{len(rows)} dòng, {noise_count} file M chỉ khác copyright, {len(holiday_rows)} hàm Holiday List")
	for path in unassigned:
		print(f"chưa gán task: {path}")
	return 0


if __name__ == "__main__":
	sys.exit(main())

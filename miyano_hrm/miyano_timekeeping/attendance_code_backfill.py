# Copyright (c) 2026, Miyano Việt Nam.
"""Backfill the mã-công display fields on Attendance records that predate the VN
attendance-code feature (or were created by auto-attendance / leave applications).

Reverse-derives the code from (status, leave_type) exactly like Attendance.before_validate,
and writes ONLY the two display fields `custom_attendance_code` + `custom_work_credit` — never
status / leave_type / half_day_status — so payroll is provably untouched. Idempotent: only
fills rows whose code is still empty; manually-set codes are preserved. Supports a dry run.

Chuyển phần logic của patch `hrms/patches/v15_0/backfill_attendance_codes.py` (fork `0c2e5de`, Task 7).
KHÔNG đăng ký làm patch và không gắn vào `after_install`: patch đó đã chạy trên production (Patch Log),
còn site mới chưa có ngày công cũ nào (spec mục 5.3).
Không chạy trên site: patch tương ứng đã chạy ở production; giữ để đối chiếu logic với fork (có test
`test_backfill_attendance_codes`). Lưu ý giữ nguyên từ fork: số công ghi ở đây là `work_fraction` (nghĩa trước
2026-08-03); ở fork, patch `recompute_work_credit_as_paid_cong` chạy sau để đổi sang công doanh nghiệp trả
(`paid_credit`), và mã được chọn theo thứ tự `get_all` chứ không theo mã chuẩn của `_pick_reverse_code`.
"""

import frappe
from frappe.utils import flt


def backfill(dry_run: bool = False) -> dict:
	"""Fill custom_attendance_code / custom_work_credit on code-less Attendance. Returns {code: rows}.

	Không chạy trên site: patch tương ứng đã chạy ở production; giữ để đối chiếu logic với fork.
	"""
	if not frappe.db.has_column("Attendance", "custom_attendance_code"):
		return {}

	codes = frappe.get_all(
		"Attendance Code", fields=["name", "maps_to_status", "leave_type", "work_fraction"]
	)
	summary = {}
	for c in codes:
		conds = [
			"docstatus < 2",
			"status = %(status)s",
			"(custom_attendance_code is null or custom_attendance_code = '')",
			"(custom_morning_code is null or custom_morning_code = '')",
			"(custom_afternoon_code is null or custom_afternoon_code = '')",
		]
		params = {"status": c.maps_to_status, "code": c.name, "cong": flt(c.work_fraction)}
		if c.leave_type:
			conds.append("leave_type = %(lt)s")
			params["lt"] = c.leave_type
		else:
			conds.append("(leave_type is null or leave_type = '')")
		where = " and ".join(conds)

		# chuỗi nội vào chỉ gồm hằng số trong module; mọi giá trị đều bind qua %(...)s
		n = frappe.db.sql(f"select count(*) from `tabAttendance` where {where}", params)[0][0]  # nosemgrep
		if not n:
			continue
		summary[c.name] = n
		if not dry_run:
			# chuỗi nội vào chỉ gồm hằng số trong module; mọi giá trị đều bind qua %(...)s
			frappe.db.sql(  # nosemgrep
				f"update `tabAttendance` set custom_attendance_code = %(code)s, custom_work_credit = %(cong)s where {where}",
				params,
			)
	return summary

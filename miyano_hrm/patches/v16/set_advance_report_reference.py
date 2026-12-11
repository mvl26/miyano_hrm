# Copyright (c) 2026, Miyano Việt Nam.
"""HRM-08 (`docs/loi-v16-miyano-hrm.md`): report "khoản tạm ứng" báo "Report None not found".

Bản ghi gieo thiếu `reference_report` (site chính có "Employee Advance Summary"). File gieo đã thêm; bước gieo không
đụng report đã có, nên patch này điền giá trị đó cho bản ghi đang thiếu."""

from miyano_hrm.miyano_hrm.hr_reports import fill_reference_report


def execute():
	fill_reference_report()

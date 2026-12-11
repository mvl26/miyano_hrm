# Copyright (c) 2026, Miyano Việt Nam.
"""HRM-09, HRM-10 (`docs/loi-v16-miyano-hrm.md`): workspace HR còn link tới thứ v16 đã bỏ; hai khối HTML tìm Employee
theo trường `user` không có (v16 báo "Field not permitted in query: user"). Sửa bản ghi đang có trên site như đã sửa
file gieo (`hr_workspaces.clean_site`)."""

from miyano_hrm.miyano_hrm.hr_workspaces import clean_site


def execute():
	clean_site()

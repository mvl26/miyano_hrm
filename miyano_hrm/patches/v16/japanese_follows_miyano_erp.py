"""Tiếng Nhật của chuỗi chỉ HR dùng theo chữ của `miyano_erp` (người dùng chốt 22/12/2026).

File gieo `core_translations_ja.csv` đã đổi theo `ja` của `miyano_erp`, trừ chỗ trái bảng thuật ngữ
(`test_hr_glossary.JAPANESE_NOT_FROM_MIYANO_ERP`). Site đã chạy `own_hr_translations` chạy lại nó để thay bản ghi gieo
chưa ai sửa (spec `docs/superpowers/specs/2026-12-21-ba-ngon-ngu-miyano-hrm-design.md` mục D10).
"""

from miyano_hrm.miyano_hrm.hr_translations import own_hr_translations


def execute():
	own_hr_translations()

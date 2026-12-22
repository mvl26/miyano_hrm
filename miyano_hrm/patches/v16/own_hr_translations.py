"""Bản dịch của `miyano_hrm` thắng ở chuỗi chỉ HR dùng, kể cả chỗ `miyano_erp` (cài sau) dịch khác.

Spec `docs/superpowers/specs/2026-12-21-ba-ngon-ngu-miyano-hrm-design.md` mục D10. Site mới nhận từ `after_install`.
Chỉ thêm bản ghi `Translation` còn thiếu và thay bản ghi do gieo hàng loạt mà chưa ai sửa; bản ghi người thêm hay
sửa thì giữ.
"""

from miyano_hrm.miyano_hrm.hr_translations import own_hr_translations


def execute():
	own_hr_translations()

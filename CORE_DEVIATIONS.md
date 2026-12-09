# CORE_DEVIATIONS

Danh sách mọi chỗ `miyano_hrm` phải sửa thẳng mã nguồn trong `apps/hrms` (bậc 4 của thang thay sửa lõi
trong `CLAUDE.md`). Chỉ thêm khi người dùng duyệt: cấu hình, hook và `CorePatch` phải được thử trước.

`apps/hrms` phải giữ đúng tag `v15.64.12`, nên đích của danh sách này là **rỗng**.

Bản vá hàm bằng `CorePatch` (`miyano_hrm/core_patches.py`) không nằm ở đây: nó không sửa file trong
`apps/hrms`, và có mã băm cùng test riêng.

| File trong `apps/hrms` | Lý do | Người duyệt | Ngày |
|---|---|---|---|
| (không có) | | | |

# Chờ người dùng

Các chỗ cần người dùng quyết, gặp trong lúc chạy plan `docs/superpowers/plans/2026-12-09-tach-hrms-v15.md` lần
chạy liên tục ngày 09/12/2026. Mỗi mục ghi task, câu hỏi, đề xuất, và phần đó đang **tạm bỏ qua** hay **đang làm
theo đề xuất**.

## Cần quyết

### Q-T3-1. Task 3 → Task 16: chủ của 21 Property Setter trong `tuy_bien.json` của `miyano_erp`

- `miyano_erp/miyano_hr/du_lieu/tuy_bien.json` có 28 Property Setter trên DocType nhân sự. Theo kiểm kê cloud, 21 cái
  là loại "do hệ thống/code tạo", nên công cụ xuất 04/12 bỏ qua chúng. Khi Task 16 gỡ `tuy_bien.json` khỏi
  `miyano_erp`, site mới không còn ai tạo 21 Property Setter này. Production vẫn giữ chúng trong DB.
- **Câu hỏi:** ai là chủ của 21 Property Setter này trên site mới?
- **Đề xuất:** luồng 04/12 đưa chúng vào `custom/*.json` của `miyano_hrm`. Danh sách tên nằm ở mục "Từ
  `miyano_erp`" của `docs/inventory-tach-hrms.md`.
- **Trạng thái:** tạm bỏ qua. Việc gỡ cấu hình khỏi `miyano_erp` vốn đang chờ bản xuất 04/12. Task 16 chỉ làm phần
  code.

## Cần làm, ngoài repo này

### N1. Task 1: nâng `erpnext` bench2 lên 15.128.0 làm gãy một bản vá của `miyano_erp`

- `miyano_erp` có bản vá hàm `dia_chi_set_address_details`, đích là `erpnext.accounts.party.set_address_details`.
  Bản vá kiểm mã băm theo `erpnext` 15.127.0. Ở 15.128.0, mã nguồn hàm này đổi, nên bản vá không được áp.
- Năm bản vá khác đã lệch mã băm từ trước, khi còn 15.127.0:
  - `h2_kiem_gia_update_items`;
  - `je_he_thong_doi_tru_cong_no`;
  - `je_he_thong_chenh_lech_ty_gia`;
  - `tt99_get_chart`;
  - `vn_tax_templates`.
- **Đề xuất:** người phụ trách luồng `miyano_erp` đọc lại các hàm này trên 15.128.0, cập nhật mã băm và đoạn neo.
- **Trạng thái:** không sửa, theo chỉ dẫn. Test của `miyano_erp` đỏ vì các bản vá này là lỗi có sẵn.

### N2. Task 2: `run-tests --module` trên `miyano2` lỗi ở `before_tests` của `miyano_erp`

- `bench --site miyano2 run-tests --module <m>` không kèm `--app` chạy `before_tests` của mọi app.
- `before_tests` của `miyano_erp` báo "Abbreviation already used" trên `miyano2`. Nguyên nhân là dữ liệu có sẵn
  trên site, không phải code của `miyano_hrm`.
- **Cách đang dùng:** luôn chạy `bench --site miyano2 run-tests --app miyano_hrm --module <m>`. README đã ghi.
- **Trạng thái:** không sửa dữ liệu site.

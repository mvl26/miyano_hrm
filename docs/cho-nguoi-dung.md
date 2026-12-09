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

### Q-T5-1. Task 5: quyền trên Leave Allocation, fork khác ma trận RBAC

- Fork sửa quyền trong JSON của Leave Allocation: HR Manager và HR User **không** được huỷ (cancel) hay sửa đổi
  (amend) phân bổ phép; HR User được gửi (submit), xoá, in, email, xuất, chia sẻ.
- Trên cloud, Leave Allocation có 6 dòng Custom DocPerm do RBAC ghi ngày 26/10/2026, khớp đúng ma trận
  `doctypes_hrms.json`. Vì có Custom DocPerm nên quyền trong JSON của fork **không có hiệu lực**. Hiện tại:
  - HR Manager: tạo, đọc, sửa, gửi, **huỷ, sửa đổi**, báo cáo;
  - HR User: tạo, đọc, sửa, báo cáo (không gửi, không xoá).
- Bảng so sánh từng vai trò: `docs/inventory-tach-hrms.md` mục 7.4.
- **Câu hỏi:** có muốn đưa ý của fork (không ai huỷ được phân bổ phép; HR User gửi được) vào ma trận RBAC không?
- **Đề xuất:** giữ ma trận như hiện tại, vì đó là quyền đang chạy trên production. Người phụ trách RBAC xác nhận.
- **Trạng thái:** đang làm theo đề xuất. `miyano_hrm` không tạo Custom DocPerm (spec mục 5.3); quyền trên production
  không đổi khi tách.

### Q-T5-2. Task 5: quyền trên Payroll Settings, fork khác ma trận RBAC

- Fork thêm dòng quyền cho HR Manager trên Payroll Settings (tạo, đọc, sửa, in, email, chia sẻ), để HR sửa được tham số
  lương MVL. System Manager giữ quyền sửa như bản gốc.
- Cloud có 4 dòng Custom DocPerm do RBAC ghi, khớp ma trận: HR Manager đọc, sửa, báo cáo; System Manager, Accounts
  Manager chỉ đọc, báo cáo; MVL Viewer đọc, in, báo cáo.
- Ý chính của fork (HR Manager sửa được) đã khớp. Chỗ lệch: System Manager **không** sửa được Payroll Settings theo
  ma trận, trong khi fork và bản gốc cho sửa.
- **Câu hỏi:** System Manager có cần quyền sửa Payroll Settings không?
- **Đề xuất:** giữ ma trận như hiện tại (đang chạy trên production). Người phụ trách RBAC xác nhận.
- **Trạng thái:** đang làm theo đề xuất, không tạo Custom DocPerm.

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

### N3. Task 5: Property Setter `Employee Checkin-verification_image-in_list_view` chặn Customize Form

- Trên cloud có Property Setter `Employee Checkin-verification_image-in_list_view` = 1 (loại "code / hệ thống", do
  List View Settings tạo). `tuy_bien.json` của `miyano_erp` gieo lại đúng bản ghi này. `verification_image` là trường
  ảnh (Attach Image).
- Ngoài lúc `migrate`, Frappe kiểm luật "'In List View' not allowed for type Attach Image" mỗi khi lưu Customize Form hay
  một Custom Field của Employee Checkin, nên các thao tác đó báo lỗi. Đo trên `miyano2` ở Task 5. Lúc `migrate` luật này
  không chạy, nên việc tách và go-live không vướng.
- Production đang có cùng tình trạng với trường chuẩn của fork. Lỗi này có sẵn, không do việc tách.
- **Đề xuất:** người phụ trách `tuy_bien.json` / luồng 04/12 bỏ Property Setter này, hoặc đặt về 0, khi cần sửa
  Employee Checkin bằng Customize Form.
- **Trạng thái:** không sửa dữ liệu site.

# Thiết kế: tách fork `hrms` thành `hrms` v15 gốc + app `miyano_hrm`

> Ngày 09/12/2026. Trạng thái: **đã chốt hướng với người dùng**, chờ thực hiện. Sửa lại cùng ngày theo review
> và theo kiểm kê DB production (mục 3.3, lịch sử sửa ở mục 8). Người dùng chốt Q3, Q4, Q5 cùng ngày (mục 6).
> Còn mở: Q2 (mục 7). Q1 chốt (a) ngày 09/12/2026.
> Kế hoạch thực hiện: [`docs/superpowers/plans/2026-12-09-tach-hrms-v15.md`](../plans/2026-12-09-tach-hrms-v15.md).
> Nhánh làm việc: repo `miyano_hrm`, nhánh `feature/split-hrms-v15`.
> Số liệu code đo ngày 09/12/2026 bằng cách so `mvl26/hrms@0c2e5de` với tag upstream `frappe/hrms@v15.51.0`
> và `v15.64.12`.
> Số liệu production lấy từ kiểm kê cloud trong `/home/miyano/frappe-bench/apps/hrms/docs/kiem_ke_cloud/`:
> `kiem_ke_miyano_20261130_1509.json` (kiểm kê site ngày 30/11/2026) và `miyano_20261204_1708/` (cấu hình ngày
> 04/12/2026). Thư mục này có dữ liệu cá nhân nên nằm trong `.gitignore` của repo `hrms`, không chép vào repo
> này. Tài liệu này chỉ trích số đếm và tên cấu hình.

## 1. Vì sao

Miyano đang chạy fork `mvl26/hrms`: bản chụp `hrms` 15.51.0, sau đó sửa thẳng vào core suốt 438 commit
(xem `CLAUDE.md` của fork: "Miyano self-maintains, no upstream"). Kế hoạch nâng v16
(`/home/miyano/frappe-bench2/apps/miyano_erp/docs/ke-hoach-nang-cap-v16-tach-app-miyano.md`, **cách B**) cần
`erpnext` và `hrms` trở về đúng bản gốc, phần riêng của Miyano nằm trong app riêng, chạy ổn trên v15 rồi mới
nâng v16. Luồng `erpnext` → `miyano_erp` đã làm trên bench2. Tài liệu này là **luồng `hrms`**.

Khác kế hoạch v16 ở một điểm, do người dùng chốt: phần `hrms` đi vào **app riêng `miyano_hrm`**, không vào
module `miyano_erp/miyano_hr`.

## 2. Mục tiêu, không làm, thất bại

**Mục tiêu**

1. Bench2 chạy `hrms` upstream ở một tag cố định (`v15.64.12`), **không sửa dòng nào**.
2. Mọi hành vi Miyano có trong fork tại `mvl26/hrms` nhánh `develop` commit `0c2e5de` (08/12/2026) đều có
   trong `miyano_hrm`.
3. Phần phụ thuộc `hrms` đang nằm trong `miyano_erp` chuyển sang `miyano_hrm` (hướng A, mục 5.1).
4. Có quy trình chuyển (runbook) **đã tập dượt trên bản sao DB production**: số liệu công và lương trước
   bằng sau, chỗ nào lệch thì có giải thích.

**Không làm**

- Không thêm hay làm lại tính năng. Người dùng phải thấy hành vi như cũ, trừ phần do upstream 15.51 lên
  15.64 mang tới, và phần đó phải được liệt kê.
- Không đổi tên DocType, fieldname, Report, Print Format, Workflow. Không biến đổi dữ liệu nghiệp vụ.
- Không lên production trong kế hoạch này. Go-live đi cùng đợt với `miyano_erp` (Phase 4 kế hoạch v16).
- Không nâng v16.
- Không ghi gì lên site `miyano` (frappe-bench), lên production, hay vào repo fork `mvl26/hrms`. Không dựng
  site bản sao trên frappe-bench: các site trong một bench dùng chung `apps/`, đổi code ở đó là đổi code mà
  `miyano` chạy ở lần nạp lại kế tiếp (mục 5.6).
- Không chuyển cấu hình chỉ có trong DB cloud: Server Script, Client Script, mẫu in và report tạo trên giao
  diện, workspace, DocType tạo tay. Việc đó thuộc kế hoạch chuyển cấu hình 04/12 (mục 3.4). Kế hoạch này chỉ
  bảo đảm hai luồng không cùng sở hữu một thứ.

**Coi là thất bại nếu**

- Một tính năng Miyano lặng lẽ biến mất vì phần sửa core bị trả về bản gốc mà chưa có thay thế.
- Sau khi chuyển, `payment_days`, `absent_days`, LWP hay số tiền trên phiếu lương lệch mà không giải thích
  được.
- Bản ghi DocType của Miyano bị `migrate` coi là orphan và xoá, hoặc dữ liệu trong cột của một trường không
  đọc được nữa.
- Hai app, hoặc một app bằng hai cơ chế, cùng ghi một bản ghi cấu hình: Custom Field, Property Setter, Custom
  DocPerm, Workflow, Workspace, Server Script, role của Report.
- Còn sửa trong `apps/hrms` nằm ngoài `CORE_DEVIATIONS.md`. Đích của danh sách này là rỗng.

## 3. Hiện trạng

### 3.1 Fork so với bản gốc

| Hạng mục | Số lượng |
|---|---|
| Gốc của fork | bản chụp `hrms` 15.51.0, commit gốc `3078af3` (không có lịch sử upstream). Khác tag `v15.51.0` ở 24 file: JSON doctype, workspace, `vi.csv` xuất từ site |
| `develop@0c2e5de` so với `v15.51.0` | 274 file thêm, 541 file sửa, 31 file xoá, 2 file đổi tên. Bỏ `.github/`, `node_modules/`, `frappe-ui/` thì còn 274 A, 537 M, 16 D, 2 R: 15 file xoá và 4 file sửa nằm trong `.github/` |
| File sửa mà chỉ khác dòng copyright, license hoặc dòng trắng | 403 file, **bỏ qua**. Tính cả dòng `# See license.txt`, `# For license information…`, `MIT License…` |
| File sửa thật | 134 file. `.py` core: 24 file, 1.766 dòng. Test upstream: 20 file. JSON: 26 file (12 DocType, 10 workspace, mẫu in `Salary Slip Standard`, module onboarding Payroll, 2 `package.json`). JS và Vue: 15 file (5 JS desk của `hrms`, 9 của `frontend/` và `roster/`, `commitlint.config.js`). CSV bản dịch: 6 file. Ảnh PWA: 36 file. Khác: 7 file (`README.md`, `pyproject.toml`, `.pre-commit-config.yaml`, 2 `yarn.lock`, `frontend/index.html`, `patches.txt`) |
| Đo lại | Ngày 09/12/2026 ở Task 3, bằng `scripts/inventory_fork.py`. Bản đo trước ghi 317 file chỉ khác copyright và khoảng 200 file sửa thật (100 file test): bộ lọc cũ không coi `# See license.txt`, `MIT License…` là dòng copyright. Danh sách từng file ở `docs/inventory-tach-hrms.md` |
| Production (cloud) | `develop@2d5fbaa` (04/11/2026). `0c2e5de` đi trước 31 commit: không có patch mới, nhưng thêm Custom Field `Attendance Request-custom_had_lunch` và sửa JSON của Monthly Attendance Sheet và Print Format `Phiếu lương MVL`. Tách từ `0c2e5de` theo chốt của người dùng |

**File core sửa nặng nhất** (không tính dòng trắng, dòng copyright): `attendance.py` 456 dòng, `hooks.py` 303 dòng,
`salary_slip.py` 230 dòng, `employee_checkin.py` 115 dòng, report `monthly_attendance_sheet.py` 105 dòng,
`attendance_request.py` 90 dòng, `shift_type.py` 85 dòng, `leave_application.py` 72 dòng.

**Upstream sửa trùng file của Miyano.** Từ 15.51.0 lên 15.64.12, upstream sửa đúng các file Miyano đã sửa,
nên mọi chỗ sửa core phải đọc lại trên code 15.64:

| File | Số dòng upstream đổi |
|---|---|
| `attendance_request.py` | 201 |
| `monthly_attendance_sheet.py` | 199 |
| `salary_slip.py` | 98 |
| `leave_application.py` | 91 |
| `payroll_entry.py` | 84 |
| `shift_type.py` | 80 |
| `attendance.py` | 78 |
| `api/__init__.py` | 62 |
| `hr/utils.py` | 61 |

Đo lại ngày 09/12/2026 ở Task 3: khớp. Bảng đủ mọi file ở mục 3 của `docs/inventory-tach-hrms.md`; trong đó có
thêm `monthly_attendance_sheet.js` (85 dòng) và 6 file `hrms/translations/*.csv` mà 15.64 **đã bỏ**: bản dịch
chuyển sang `hrms/locale/*.po`, nên `vi.csv` của fork phải so với `hrms/locale/vi.po` (Task 17).

**Trường thêm thẳng vào JSON DocType chuẩn**, không phải Custom Field. Khi `hrms` về bản gốc, meta của các
trường này mất nhưng cột vẫn còn trong DB:

| DocType | Trường |
|---|---|
| Employee Advance | `designation`, `travel_request` |
| Employee Checkin | `device_ip`, `verification_image` |
| Expense Claim | `to_employee`, `recipients_name`, `travel_request` |
| Travel Request | `designation` |
| Salary Slip | `so_nguoi_phu_thuoc`, `ma_chinh_sach_bhxh` |
| Payroll Settings | 17 trường của tab MVL, từ `mvl_tab` tới `grossup_brackets` |

Ngoài ra fork còn đổi thuộc tính trường trên Attendance, Attendance Request, Employee Checkin, Expense Claim,
Leave Allocation, Shift Location, Shift Type và Salary Slip (`precision` của `payment_days`, `absent_days`,
`total_working_days`, `leave_without_pay`), và đổi quyền trên Leave Allocation, Payroll Settings. **Phần đổi
quyền không có hiệu lực trên production** (mục 3.3).

**Custom Field fork tạo bằng code**, không qua fixtures: `vn_payroll.setup_mvl.ensure_custom_fields` tạo 12
trường (5 trên Salary Slip, 7 trên Salary Structure Assignment) ở `after_migrate`.

**Hooks Miyano trong `hrms/hooks.py`:**

- `doc_events` trên Expense Claim, Attendance, Attendance Request, Salary Slip, Leave Type, Leave Application.
- `scheduler_events.hourly_long`: `hrms.hr.attendance_exempt.process_exempt_employees`.
- `after_install`, `after_migrate`: `setup_vn_defaults.ensure_defaults`, `vn_payroll.setup_mvl.ensure_mvl_defaults`.
  `ensure_defaults` tạo lại Workflow "Cong Tac Approval" và role `COO` nếu thiếu, và chỉ khi thiếu: bản ghi đã
  có thì giữ nguyên, kể cả cờ `is_active`.
- `jinja.methods`: màu ô của bảng chấm công.
- `fixtures`: 30 Custom Field và Property Setter `Attendance Request.reason`.
- Branding: `app_title` "Miyano HR" và logo.
- Đã bỏ `regional_overrides` India.

**Phần thêm mới, dễ chuyển:**

- 11 DocType: Attendance Code, Attendance Correction Log, Business Trip, Business Trip Traveler, Expense
  Invoice, Monthly Attendance Sheet, Monthly Attendance Sheet Detail, MVL Tax Bracket, MVL Grossup Bracket,
  Work Calendar Settings, Work Calendar Day, cùng các file `*_miyano.py` cạnh DocType chuẩn.
- 3 report: Monthly Attendance Report, Employee Working Hours, MVL Salary Register.
- 4 print format: `Giay Di Duong`, `QD Cu Di Cong Tac`, `Phiếu lương MVL`, `Monthly Attendance Sheet`.
- Page `attendance_review`, 2 dashboard chart, 3 number card, `hr_dashboard` Working Hours.
- Package `vn_payroll/`, `seed_data/`, `fixtures/`, khoảng 20 file `.py` lẻ trong `hrms/` và `hrms/hr/`.
- 14 patch v15_0. Các patch này **đã chạy** trên production (có trong Patch Log).

**Spec từng tính năng:** 26 file trong `docs/spec/` của fork (đo lại ở Task 3). Đây là nguồn chính để hiểu hành vi.

### 3.2 Phần `hrms` đang nằm trong `miyano_erp`

`miyano_erp` (bench2) có module `Miyano HR` và các mảnh gắn vào DocType của `hrms`. `miyano_erp` **chưa cài
trên production**.

- `miyano_hr/cham_cong.py`: người duyệt mặc định của Attendance Request, chép từ Server Script của production,
  cùng `doc_events` tương ứng. Logic này **khác** `attendance_request_miyano.set_default_approver` của fork
  (mục 5.1).
- `miyano_hr/lich_thang.py`: "Lịch tháng dạng lưới", đọc Leave Application, Employee Checkin, Shift
  Assignment. Kèm Custom HTML Block của nó. Trên cloud, phần này đang chạy bằng Server Script API `mg_lich_thang`.
- `miyano_hr/doctype/employment_contract/`: DocType Employment Contract dạng code, module `Miyano HR`.
- `miyano_hr/hop_dong_lao_dong.py`: 3 Server Script HĐLĐ của cloud đã viết thành `doc_events`, cùng cron
  `5 7 * * *`.
- `miyano_hr/setup.py`: tạo role "HĐLĐ - Xem lương", gieo `tuy_bien.json` theo luật "chỉ tạo cái còn thiếu".
- Patch:
  - `chuyen_doctype_tuy_bien`: đổi Employment Contract sang `custom = 0`, module `Miyano HR`;
  - `tat_script_cu`: **tắt, không xoá** 5 Server Script và 2 Client Script của cloud đã được viết lại thành
    code, để không chạy hai lần;
  - `gieo_lan_dau`: gọi `setup.dam_bao_cau_truc` và `setup.gieo_du_lieu` ở lần migrate đầu (thêm ngày 09/12/2026
    ở Task 3, bản trước bỏ sót).

  5 Server Script là 3 script HĐLĐ, script người duyệt mặc định và API lịch tháng. 2 Client Script là
  "Action travel request" và "Expense Claim List - Do rong cot". Kiểm kê 04/12 có đủ 7 script này, cùng tên,
  đang bật.
- `miyano_hr/du_lieu/tuy_bien.json`, phần trên DocType `hrms`:
  - Custom Field trên Attendance Request (`custom_approver`, **trùng** với fixtures của fork), Expense Claim
    (3 trường), Travel Request (5 trường).
  - 25 Property Setter, 7 List View Settings.
  - 7 Print Format DB trên Employee Advance, Expense Claim, Salary Slip, Travel Request, cùng mẫu in mặc định.
- `public/js/miyano_hr/travel_request.js` (`doctype_js`) và `expense_claim_list.js` (`doctype_list_js`).

Phần `miyano_erp` nhắc tới DocType `hrms` mà **không phụ thuộc cứng**, nhưng **ghi cấu hình** lên chúng:

- Module `access` (RBAC): `docperm_sync.py` ghi Custom DocPerm theo ma trận. `matrix/doctypes_hrms.json` có
  Leave Allocation và Payroll Settings. `matrix/workflows.json` có `WF-BT` cho Business Trip, dùng đúng tên
  trạng thái của fork (Nháp, Chờ COO duyệt, COO đã duyệt, Đã ra QĐ, Hoàn tất, Từ chối).
  `matrix/reports_ui.json` có role của MVL Salary Register, Monthly Attendance Report, Employee Working Hours.
- `miyano_workspace`: gieo 11 workspace HR/Payroll chép từ cloud ngày 04/12. Workspace thiếu thì tạo, còn là
  bản gốc thì thay, đã khác bản gốc thì để nguyên.
- Report `vietnam_accounting/report/quyet_toan_tncn`, chỉ đọc Salary Slip.

### 3.3 Production theo kiểm kê cloud

**Môi trường.**
- `frappe` 15.120.1, `erpnext` là fork `mvl26/erpnext@1d9160f`, `hrms` là fork `2d5fbaa`.
- Site cài 13 app: frappe, erpnext, hrms, education, chat, payments, miyano_portal, telephony, helpdesk,
  miyano_pda, raven, erp_ai, miyano_kho_tep.
- `server_script_enabled = 1`, `mvl_rbac_enabled = 0`. `site_config` có khoá `user_type_doctype_limit`.
- Scheduler đang chạy: các job của `hrms`, gồm `process_exempt_employees` và
  `process_auto_attendance_for_all_shifts`, chạy tới 30/11 15:00.
- Job upstream `process_auto_shift_creation` lỗi 184 lần trong 14 ngày. Lỗi này có sẵn, không do việc tách.

**Dữ liệu.**
- 23 Employee, 4.889 Employee Checkin, khoảng 3.000 Attendance (17/11/2025 → 10/12/2026).
- 61 Salary Slip: 46 đã submit (ngày 03/03 → 02/06/2026) và 15 nháp ngày 04/11/2026.

**Custom Field và Property Setter trên DocType `hrms`.**
- 77 Custom Field: 47 do code tạo, 30 tạo tay. Trong 30 trường tạo tay có:
  - 20 trên Clinical Procedure Template;
  - Expense Claim: `custom_nguoi_yeu_cau`, `custom_ten_nguoi_yeu_cau`, `custom_bank`;
  - 5 trường trên Travel Request;
  - Shift Type: `custom_half_day_min_fraction`, `custom_half_day_grace_minutes`. Fork đã bỏ hai trường này
    (commit `4bc2c60`), trên cloud chúng còn là trường mồ côi.
- 29 trong 30 Custom Field fixtures của fork có trên cloud. Thiếu `custom_had_lunch`, thuộc 31 commit chưa
  deploy.
- 106 Property Setter: 93 do code hoặc hệ thống tạo, 13 tạo tay. Kiểm kê ghi Property Setter
  `Attendance Request-reason-options` là "tạo tay", nhưng nó thuộc fixtures của fork.

**Quyền.**
- 2.578 dòng Custom DocPerm. 2.484 dòng được ghi ngày 26/10/2026 theo ma trận RBAC; kế hoạch 04/12 tính 2.530
  dòng do RBAC sinh và 48 dòng sửa tay.
- Leave Allocation có 6 dòng, Payroll Settings có 4 dòng.
- Khi một DocType có Custom DocPerm, Frappe bỏ toàn bộ DocPerm trong JSON (`Meta.set_custom_permissions`).
  Vì vậy **quyền fork sửa trong JSON không có hiệu lực trên production**. Ví dụ: fork bỏ quyền `cancel` của
  HR Manager trên Leave Allocation, nhưng cloud vẫn cho HR Manager `cancel` và `amend`.

**Workflow.**
- Có 12 workflow trên DocType nhân sự và **tất cả đang tắt** (`is_active = 0`):
  - "Cong Tac Approval" của fork, sửa lần cuối 27/10/2026;
  - 11 workflow `WF-*` của RBAC trên Attendance Request, Compensatory Leave Request, Employee Advance,
    Expense Claim, Employee Promotion, Employee Transfer, Job Offer, Salary Structure Assignment, Leave
    Application, Shift Request, Payroll Entry.
- Không có `WF-BT`.
- Mỗi DocType của 11 workflow `WF-*` có Custom Field `workflow_state` do workflow tạo.

**Server Script và Client Script trên nghiệp vụ nhân sự.**
- Script người duyệt mặc định của Attendance Request: Before Save, đang bật.
- 10 script bếp ăn: 8 đang bật, 2 đang tắt.
- 3 script Employment Contract: 2 theo sự kiện, 1 chạy lúc 7:05 hằng ngày.
- 1 Permission Query của Daily Uniform 5S Check.
- API `mg_lich_thang` của lịch tháng.
- 4 Client Script trên Travel Request, Expense Claim, Employee Checkin: 2 đang bật.

**Đường dẫn `hrms.` trong DB.** Không có trong Custom Field, Print Format, Report, Client Script, Server
Script, Notification, Workspace, Custom HTML Block hay Dashboard Chart. Có ở Scheduled Job Type, do `sync_jobs` tự
đồng bộ, và ở Patch Log. Ngoại lệ (sửa 10/12/2026, review cuối): **3 Number Card chuẩn** của báo cáo giờ làm ("Total
Working Hours (This Month)", "Employees Under Target", "Average Working Hours per Employee") có `method`
`hrms.hr.working_hours.get_*_card`, lấy từ JSON của fork; bản ghi trên cloud có `modified` đúng bằng JSON fork
(`standard_vs_file/Number Card` của kiểm kê). Chính `migrate` sửa ba bản ghi này (mục 5.5).

**DocType tạo trên giao diện, module `HR`.** Có 10 DocType, đều `custom = 1`:
- 6 DocType bếp ăn: Lunch Settings, Lunch Adjustment, Lunch Fund Entry, Lunch Fund Excluded Employee, Daily
  Lunch Count, Daily Lunch Count Item;
- Employment Contract (18 bản ghi), Daily Uniform 5S Check, Document Record;
- Clinical Procedure Template (0 bản ghi).

`remove_orphan_doctypes` bỏ qua DocType có `custom = 1`, nên các DocType này không bị xoá khi `hrms` về bản
gốc.

**Workspace.** 12 workspace mang module HR hoặc Payroll, gồm "Tổng quan" và "Bếp ăn". Kế hoạch 04/12 tính
thêm "Nhân sự Miyano" (không có module) thành 13. "Shift & Attendance"
có link tới Business Trip, Attendance Code, Monthly Attendance Sheet, Work Calendar Settings, Attendance
Correction Log, Monthly Attendance Report, Employee Working Hours.

**Patch upstream sẽ chạy.** `patches.txt` của `v15.64.12` có 36 patch, 33 patch đã có trong Patch Log. Ba
patch sẽ chạy khi chuyển:

- `add_leave_type_permission_for_ess`: thêm quyền đọc Leave Type vào User Type "Employee Self Service".
- `remove_ess_user_type_limit`: **sửa `site_config.json`**, bỏ `employee_self_service` khỏi
  `user_type_doctype_limit`.
- `update_approver_custom_fields`: cập nhật 3 Custom Field người duyệt trên Employee, đặt
  `ignore_user_permissions = 1`.

### 3.4 Kế hoạch chuyển cấu hình cloud ngày 04/12 (luồng song song)

Tài liệu: `/home/miyano/frappe-bench2/apps/miyano_erp/docs/upgrade_v16/ke-hoach-chuyen-cau-hinh-cloud-vao-miyano-erp.md`.

**Đã chốt ngày 04/12:**
- Phần nhân sự vào `miyano_hrm`.
- Phần cấu hình lên production **sớm**, bằng nhánh phát hành riêng.

**Phần liên quan tới tài liệu này:**

- **Cài `miyano_hrm` lên cloud sớm**, bằng nhánh chính, theo thứ tự `install-app miyano_hrm` rồi
  `install-app miyano_erp`.
- `miyano_hrm` nhận:
  - module `Miyano HRM` với Employment Contract, Daily Uniform 5S Check, Document Record;
  - module `Miyano Bep An` với 6 DocType bếp ăn.
  Các DocType này đổi sang `custom = 0`.
- `miyano_hrm` nhận fixtures: khoảng 17 Server Script, 4 Client Script, 8 mẫu in, 5 report, 13 workspace
  HR, role "Bếp ăn" và "HĐLĐ - Xem lương".
- Custom Field và Property Setter tạo tay trên DocType nhân sự vào `custom/*.json` của module `Miyano HRM`.
  Phần này gồm cả Employee, Department, Designation.
- Workflow `WF-*`, "Cong Tac Approval" và Custom DocPerm được để cho RBAC, không đưa vào đợt cấu hình (D4).
- Đã ghi rõ rằng nhánh phát hành không được chứa patch, vì `install-app` đánh dấu mọi patch là đã chạy.

**Chỗ phải khớp giữa hai tài liệu.** Cách xử lý ở mục 5. Câu nào chưa chốt nằm ở mục 7.

| Chỗ | Tài liệu này (trước khi sửa) | Kế hoạch 04/12 | Xử lý |
|---|---|---|---|
| Employment Contract, trường trên Employee/Department/Designation | Ở lại `miyano_erp` | Vào `miyano_hrm` | **Chốt Q3: `miyano_hrm`**. Gỡ cả module `Miyano HR` khỏi `miyano_erp` (mục 5.1) |
| Bếp ăn (6 DocType, script, report, number card) | Không nhắc | Module `Miyano Bep An` của `miyano_hrm` | Thuộc luồng 04/12; kế hoạch này không đụng (mục 5.2) |
| Workspace HR | `miyano_workspace` của `miyano_erp` | Fixtures của `miyano_hrm` | **Chốt Q5: fixtures `miyano_hrm`**. `miyano_workspace` bỏ workspace HR (mục 5.1) |
| Thứ tự cài | `miyano_erp` rồi `miyano_hrm` | `miyano_hrm` rồi `miyano_erp` | Theo 04/12 (mục 5.2) |
| 7 script đã viết lại thành code (mục 3.2) | Gộp vào `miyano_hrm` | Đưa nguyên vào fixtures | Hai bước (mục 5.1) |
| Workflow Công tác | `ensure_defaults` tạo "Cong Tac Approval" khi thiếu | Để cho RBAC | **Chốt Q4: RBAC (`WF-BT`)** (mục 5.3) |
| Property Setter `Attendance Request-reason-options` | Fixtures của `miyano_hrm` | Có thể rơi vào `custom/*.json` vì kiểm kê ghi "tạo tay" | Fixtures giữ; công cụ 04/12 phải loại (mục 5.3) |
| Hai trường mồ côi trên Shift Type | Không nhắc | Có thể rơi vào `custom/*.json` | Không đưa lại (mục 5.3) |

## 4. Các cách đã cân nhắc

| | Cách | Được | Mất |
|---|---|---|---|
| **1 (đã chọn)** | Dựng trên bench2 với `hrms` gốc và `miyano_hrm`. Chuyển cuốn chiếu theo nghiệp vụ, kiểm chứng trên `miyano2` và trên bản sao DB production. Lên production một lần, cùng đợt với `miyano_erp` | Fork giữ nguyên làm bản đối chiếu. Mỗi nghiệp vụ có test. Một đợt go-live, giống luồng `erpnext` | Đợt chuyển lớn, nên bắt buộc tập dượt trên bản sao và so số liệu trước/sau |
| 2 | Cài `miyano_hrm` lên production cạnh fork, chuyển dần từng phần cho tới khi fork bằng bản gốc | Mỗi bước nhỏ, kiểm chứng ngay trên dữ liệu thật | Deploy production nhiều lần, đổi module DocType trên DB thật nhiều lần. Không khớp bench2 đã dựng |

Cách 1 vẫn cài `miyano_hrm` lên production trước go-live, nhưng chỉ ở dạng luồng cấu hình 04/12, không có
code tách (mục 5.5). Như vậy không trở thành cách 2.

**Bản `hrms` gốc:**

| Bản | Được | Mất |
|---|---|---|
| **`v15.64.12`, bản v15 mới nhất (đã chọn)** | Khớp `frappe` 15.129 trên bench2. Cần `erpnext` ≥ 15.128.0 (xem dưới), nên bench2 nâng `erpnext` lên `v15.128.0`. `miyano2` đã cài 15.64.10 | Mọi chỗ sửa core phải viết lại theo code 15.64, và việc này dù sao cũng phải làm cho v16. Lệch số liệu có thể đến từ upstream, nên phải phân loại |
| `v15.51.0`, gốc của fork | Mỗi lần chỉ đổi một thứ | Chưa ai kiểm chứng chạy cùng `erpnext` 15.127. Phải nâng thêm một lần |

**Ràng buộc `erpnext` (đo ngày 09/12/2026, Task 1).** Từ `hrms` 15.64.11, `expense_claim.py` import
`get_mode_of_payment_account` từ `erpnext.accounts.doctype.sales_invoice.sales_invoice`. Hàm này chỉ có từ
`erpnext` `v15.128.0`; 15.127.0 chỉ có `get_bank_cash_account`. Với `erpnext` cũ hơn, controller Expense Claim
không nạp được và `remove_orphan_doctypes` xoá bản ghi DocType Expense Claim ở lần `migrate` (đã xảy ra trên
`miyano2`, đã phục hồi). Người dùng chốt giữ `hrms` `v15.64.12` và nâng `erpnext` bench2 lên `v15.128.0`.
`hrms` `v15.64.10` là bản cuối còn chạy với `erpnext` 15.127.

## 5. Thiết kế

### 5.1 Ranh giới hai app (hướng A)

> **Sửa 10/12/2026:** phần "chờ bản xuất 04/12" của mục này (cấu hình `tuy_bien.json`, workspace HR) đã làm từ
> file của `miyano_erp`, xem mục 5.9.

**Quy tắc:**

- Mọi thứ trong fork mà khác bản gốc thì chuyển sang `miyano_hrm`.
- Mọi thứ trong `miyano_erp` gắn vào DocType của `hrms`, hoặc gọi code hay DocType của `hrms`, cũng chuyển
  sang `miyano_hrm` và bị gỡ khỏi `miyano_erp`.
- **Nghiệp vụ nhân sự trên DocType của `erpnext` cũng vào `miyano_hrm`** (Q3, theo kế hoạch 04/12):
  - tuỳ biến trên Employee, Department, Designation;
  - Employment Contract và role "HĐLĐ - Xem lương".

  Cái gì khác chỉ gắn vào DocType của `erpnext` thì ở lại `miyano_erp`.
- Vì vậy **cả module `Miyano HR` bị gỡ khỏi `miyano_erp`** (mục 3.2).
  - Phần code chuyển sang `miyano_hrm`: `cham_cong.py`, `lich_thang.py`, `hop_dong_lao_dong.py`, DocType
    Employment Contract, JS, test.
  - Phần cấu hình trong `tuy_bien.json` và role đã có trong bản xuất 04/12 của `miyano_hrm`, nên chỉ cần kiểm
    đủ rồi bỏ khỏi `miyano_erp`. Gồm Custom Field, Property Setter, mẫu in, List View Settings, Custom HTML
    Block.
    - **Ngoại lệ, đo ở Task 3:** 21 trong 28 Property Setter của `tuy_bien.json` (16 `in_list_view`, 2 của HR
      Settings, 3 mẫu in mặc định) là loại "code / hệ thống" trên cloud. Kế hoạch 04/12 loại loại này khỏi
      `custom/*.json`, nên chúng **không** có trong bản xuất. Production vẫn giữ trong DB; site mới thì không ai
      tạo. Task 16 phải quyết chủ hoặc ghi là bỏ (inventory mục 5.9).
  - Patch `chuyen_doctype_tuy_bien`, `tat_script_cu` và `gieo_lan_dau` cũng bỏ khỏi `miyano_erp`. `miyano_erp`
    chưa cài trên production nên không có Patch Log nào bị ảnh hưởng.
- **Không để một DocType có file JSON ở hai app.** Bản Employment Contract trong `miyano_erp` phải gỡ **cùng
  lúc** luồng 04/12 đưa nó vào `miyano_hrm`, không chờ Task 16. Nếu không, mỗi lần migrate trên bench2 nó đổi
  module qua lại.
  - Bản xuất 04/12 là bản gốc của DocType, vì mới hơn.
  - Code `hop_dong_lao_dong.py` gắn vào bản đó.
- **Mỗi bản ghi cấu hình chỉ có một chủ**: một app, một cơ chế. Áp cho Custom Field, Property Setter, Custom
  DocPerm, Workflow, Workspace, Server Script và role của Report. Test ở Task 16 kiểm cả hai repo.

**Ngoại lệ, do Claude quyết định (người dùng có thể sửa):**

- **Phân quyền (`miyano_erp/access`) ở lại `miyano_erp`. RBAC là chủ duy nhất** của Custom DocPerm, Workflow
  và role của Report, Page, Workspace trên DocType nhân sự. `miyano_hrm` không tạo các bản ghi này.
  - Lý do 1: Custom DocPerm của production là dữ liệu do RBAC ghi, và nó đang quyết định quyền (mục 3.3).
  - Lý do 2: `docperm_sync` ghi theo ma trận. Thêm Custom DocPerm từ `miyano_hrm` thì hai bên ghi đè nhau.
  - Lý do 3: kế hoạch 04/12 cũng để Workflow và Custom DocPerm cho RBAC.
  - Hệ quả: chỗ fork đổi quyền trong JSON không chuyển. Ý định của fork được ghi vào inventory và báo người
    phụ trách ma trận RBAC.
- **Workspace HR thuộc `miyano_hrm`, qua fixtures của luồng 04/12** (Q5).
  - Gồm 13 workspace: 12 mang module HR/Payroll, cộng "Nhân sự Miyano".
  - Thẻ số, biểu đồ và khối HTML chỉ các workspace này dùng cũng đi theo chúng.
  - `miyano_workspace` của `miyano_erp` bỏ 11 workspace HR/Payroll cùng các mục đi kèm khỏi `du_lieu/`, để mỗi
    workspace chỉ có một chủ.
  - `sync_fixtures` chạy sau `sync_all`, nên bản trong fixtures thắng bản workspace gốc của `hrms` 15.64.12 ở
    mọi lần migrate.
  - Kế hoạch này không tạo workspace. Task 17 chỉ đối chiếu phần fork sửa trong các workspace đó với bản xuất
    04/12.
- **`vietnam_accounting/report/quyet_toan_tncn` ở lại.** Đây là báo cáo kế toán, chỉ đọc Salary Slip.
  `miyano_erp` không khai `hrms` trong `required_apps`.
- **Người duyệt mặc định của Attendance Request.** Trên production có hai logic cùng chạy:
  - fork: `set_default_approver` ở `before_insert` và `validate`, chỉ điền khi trống, lấy quản lý trực tiếp;
  - Server Script Before Save, đang bật: với yêu cầu mới hoặc tạo từ 25/10/2026 05:51:06, ghi đè bằng một
    người duyệt cố định ở mọi lần lưu, trừ yêu cầu của chính người đó.

  `Document.run_method` gọi `doc_events` trước rồi mới tới Server Script, nên Server Script quyết định kết quả.
  `miyano_erp/miyano_hr/cham_cong.py` là bản chép của script này. Gộp thành **một** hàm trong `miyano_hrm`, giữ
  đúng thứ tự: điền quản lý trực tiếp khi trống, rồi áp luật người duyệt cố định sau mốc. Bản sao DB chỉ dùng
  để kiểm lại. Không ra cùng kết quả thì dừng lại hỏi người dùng.
- **7 script đã được viết lại thành code** (mục 3.2) chuyển theo hai bước. Cả 7 thuộc `miyano_hrm` trong bản
  xuất 04/12.
  1. Luồng cấu hình 04/12 đưa script vào fixtures nguyên trạng, để hành vi trên cloud không đổi.
  2. Bản tách cùng lúc làm ba việc:
     - đưa code vào `miyano_hrm`;
     - gỡ 7 script khỏi fixtures, qua danh sách loại của công cụ 04/12;
     - **tắt** chúng bằng patch `post_model_sync`, như `tat_script_cu` của `miyano_erp`: Server Script đặt
       `disabled`, Scheduled Job Type của nó đặt `stopped`, Client Script đặt `enabled = 0`.

  Phải làm đủ ba việc trong cùng một bản phát hành:
  - Patch chạy trước `sync_fixtures`. Còn trong fixtures thì script được bật lại ngay trong lần migrate đó, và
    ví dụ email nhắc hết hạn HĐLĐ sẽ gửi hai lần.
  - Fixture không tự xoá hay tắt bản ghi trong DB.
  - Chọn tắt thay vì xoá để còn quay lại được.

### 5.2 Cấu trúc `miyano_hrm`

- `required_apps = ["hrms"]`.
- Thứ tự cài: `frappe → erpnext → hrms → miyano_hrm → miyano_erp`, giống thứ tự kế hoạch 04/12 cài lên cloud.
  - Thứ tự này quyết định thứ tự chạy `doc_events` của hai app.
  - Thứ tự này giúp DocType của `miyano_hrm` đã có khi RBAC và `miyano_workspace` của `miyano_erp` chạy.
  - CI, site test và Task 21 dùng cùng thứ tự.
- **Module, do Claude quyết định.** Tên không dấu, không trùng module đã có trên site. `Miyano HR` đã thuộc
  `miyano_erp`. Không trùng module do luồng 04/12 tạo.

| Module | Thư mục | Chứa |
|---|---|---|
| `Miyano HRM` (đã có) | `miyano_hrm/miyano_hrm/` | Phần chung: setup và seed, fixtures, bản dịch, override, bản vá. Luồng 04/12 thêm Employment Contract, Daily Uniform 5S Check, Document Record và `custom/*.json`. Task 16 thêm code HĐLĐ (`hop_dong_lao_dong.py`) |
| `Miyano Timekeeping` | `miyano_hrm/miyano_timekeeping/` | Lịch làm việc, ngày lễ, mã công, chấm công, Bảng Công Tháng, yêu cầu chấm công, nghỉ phép, giờ làm |
| `Miyano Business Trip` | `miyano_hrm/miyano_business_trip/` | Business Trip (+ Traveler), Expense Invoice, mẫu in công tác, tạm ứng, thanh toán |
| `Miyano Payroll` | `miyano_hrm/miyano_payroll/` | `vn_payroll`, MVL Tax/Grossup Bracket, MVL Salary Register, phiếu lương |
| `Miyano Bep An` (luồng 04/12) | `miyano_hrm/miyano_bep_an/` | 6 DocType bếp ăn. Kế hoạch này không sửa. Logic ăn trưa trong lương của fork (`custom_lunch`, quỹ canteen) không đọc DocType bếp ăn nào, nên hai phần độc lập |

- Phần dùng chung giữa các module:
  - `miyano_hrm/overrides/`: lớp con cho `override_doctype_class`.
  - `miyano_hrm/core_patches.py`: vá hàm (mục 5.4).
  - `miyano_hrm/fixtures/`.
  - `miyano_hrm/tests/`: test liên module và harness.
  - `miyano_hrm/tools/`: công cụ kiểm chứng.
- `CORE_DEVIATIONS.md` ở gốc repo, đích là rỗng.

### 5.3 Ánh xạ fork sang `miyano_hrm`

| Ở fork | Chuyển bằng |
|---|---|
| DocType, Report, Page, Print Format, Dashboard Chart (Source), Number Card mới (module `HR`/`Payroll`) | Chuyển thư mục sang module mới. Đổi `"module"` trong JSON. DB đổi bằng patch `pre_model_sync` (mục 5.5) |
| `.py` mới (`hrms/*.py`, `hrms/hr/*.py`, `vn_payroll/`, `*_miyano.py`) | Chuyển vào module theo nghiệp vụ. Đổi mọi đường dẫn `hrms.` thành `miyano_hrm.` trong code, JS và jinja. DB không có đường dẫn nào cần đổi (mục 3.3), chỉ kiểm lại (mục 5.5) |
| Hooks Miyano | Sang `miyano_hrm/hooks.py`. Frappe cộng dồn hook của các app |
| `fixtures` (30 Custom Field và 1 Property Setter) | Giữ cơ chế `fixtures` trong `miyano_hrm/fixtures/`: xoá rồi chèn lại mỗi lần migrate, như hiện tại, cùng danh sách lọc trong hooks. **Danh sách này là chủ của các bản ghi trong nó.** Công cụ của kế hoạch 04/12 phải loại chúng khỏi `custom/*.json`, kể cả `Attendance Request-reason-options` |
| Trường thêm thẳng vào JSON DocType chuẩn (mục 3.1) | Custom Field **cùng fieldname, cùng fieldtype và options** trong fixtures, để cột cũ và dữ liệu được dùng lại. Trường nào đã có trong JSON của 15.64 thì không tạo |
| 12 Custom Field tạo bằng code (`setup_mvl.ensure_custom_fields`) | Chuyển nguyên cùng `setup_mvl`, vẫn chạy ở `after_migrate` (Task 13) |
| Thuộc tính trường hoặc DocType bị đổi | Property Setter trong fixtures |
| Quyền bị đổi (Leave Allocation, Payroll Settings) | **Không chuyển.** Custom DocPerm trên site giữ nguyên, vì đó là dữ liệu và `migrate` không đụng tới. Site mới lấy quyền từ ma trận RBAC. Chỗ ma trận khác ý định của fork thì ghi vào inventory (mục 5.1) |
| Workflow "Cong Tac Approval" và role `COO` (`ensure_workflow` trong `ensure_defaults`) | **Q4 đã chốt.** `miyano_hrm` không tạo workflow; `WF-BT` của RBAC là chủ. Bản ghi "Cong Tac Approval" đang tắt trên production giữ nguyên. Role `COO`, Workflow State và Workflow Action Master mà `business_trip.py` cần thì giữ trong `ensure_defaults`, chỉ tạo khi thiếu |
| Sửa controller `.py`, sửa JS form | Theo thứ tự ưu tiên ở mục 5.4 |
| `seed_data/` và `setup_vn_*.py` | Chuyển nguyên. Giữ nguyên quy tắc "chỉ chèn khi thiếu" |
| 14 patch đã chạy | **Không chuyển**, vì đã có trong Patch Log. Logic khởi tạo cần cho site mới thì đưa vào `after_install` |
| Test viết mới của Miyano | Chuyển, đổi import |
| 100 test upstream bị sửa | Không chuyển nguyên file. Phần nào khẳng định hành vi Miyano thì viết lại thành test trong `miyano_hrm`. Phần chỉ chỉnh dữ liệu test theo lịch Miyano thì bỏ |
| Bản dịch `vi.csv` | `miyano_hrm/translations/vi.csv`, chỉ giữ dòng khác bản dịch của 15.64 |
| PWA `frontend/`, `roster/`, branding | **Q1 chốt (a):** dùng giao diện gốc của `hrms`, luật nghiệp vụ giữ ở server (mục 7, Task 18) |
| Cấu hình chỉ có trong DB cloud (mục 3.3) | Không thuộc kế hoạch này: luồng 04/12. Hai trường mồ côi trên Shift Type không được đưa lại vào app nào |

### 5.4 Thay sửa core bằng gì

Ưu tiên từ trên xuống, như mục 5.4 của kế hoạch v16. Chỉ xuống bậc dưới khi bậc trên không làm được.

1. **Cấu hình:** Custom Field, Property Setter, bản dịch, Settings.
2. **Hook:**
   - `doc_events`. Hook của `miyano_hrm` và `miyano_erp` chạy theo thứ tự cài app (mục 5.2). Server Script
     của cùng sự kiện chạy sau mọi hook.
   - `override_doctype_class`: lớp con kế thừa lớp gốc của `hrms`. Không DocType nào của `hrms` đang bị app
     khác override. `hrms` tự override Employee, nên nếu cần sửa Employee thì kế thừa `EmployeeMaster` của
     `hrms`.
   - `override_whitelisted_methods`.
   - `doctype_js`, `doctype_list_js`.
   - `jinja`, `scheduler_events`.
3. **Vá hàm** cho hàm cấp module và đoạn sửa giữa hàm, tập trung ở `miyano_hrm/core_patches.py`. **Chép
   nguyên cơ chế** của `miyano_erp/miyano_erp/access/core_patches.py`:
   - mỗi bản vá là một `CorePatch` gồm sha256 của mã nguồn hàm gốc trên `v15.64.12` và các đoạn neo;
   - khác mã băm thì không vá và báo lỗi;
   - áp ở `before_request`, `before_job`, `before_tests`;
   - lệnh chạy tay gọi `apply()` trước.
   Mỗi bản vá có test.
4. **Ngoại lệ cuối:** sửa trong `apps/hrms`, ghi vào `CORE_DEVIATIONS.md` kèm lý do. Đích là rỗng. Ngoại lệ
   nào muốn giữ cũng phải hỏi người dùng.

### 5.5 Chuyển module mà giữ dữ liệu

Bảng dữ liệu đặt theo tên DocType, nên dữ liệu không di chuyển. Rủi ro nằm ở thứ tự các bước của
`bench migrate`:

`before_migrate` → patch `pre_model_sync` → `sync_all` → patch `post_model_sync` → `sync_jobs` →
`sync_fixtures` → `sync_dashboards` → `sync_customizations` → `sync_languages` →
**`remove_orphan_doctypes`** → `after_migrate`.

- `remove_orphan_doctypes` xoá bản ghi DocType nào có `custom = 0` mà không nạp được controller. Bảng dữ liệu
  vẫn còn, nhưng site hỏng. Nếu một DocType Miyano vẫn mang module `HR` khi `apps/hrms` đã là bản gốc, Frappe
  sẽ tìm controller trong `hrms`, không thấy, và xoá DocType đó.
- Bước này cũng xoá DocType của **mọi app có trong Installed Applications mà không có trên bench**. Vì vậy
  bench tập dượt phải có đủ app của production (mục 5.6).
- `sync_all` nạp lại JSON khi mã băm file khác `migration_hash` trong DB. JSON đã đổi `module` sẽ khác mã băm
  nên được nạp. Test ở Task 19 vẫn kiểm điều này.

**Patch `pre_model_sync` của `miyano_hrm`**, chạy trong cùng lần migrate với lần đổi `hrms`:

1. Bảo đảm có Module Def cho 3 module mới, với `app_name = "miyano_hrm"`. Module `Miyano HRM` đã có từ giai
   đoạn 1.
2. Đổi `module` của từng DocType, Report, Page, Print Format, Dashboard Chart Source, Dashboard Chart,
   Number Card thuộc Miyano. Bảng ánh xạ lấy từ chính JSON trong `miyano_hrm`, nên không có danh sách viết
   tay để quên.

**Không viết patch đổi chuỗi `hrms.` trong DB.** Kiểm kê 04/12 chỉ thấy 3 Number Card chuẩn có chuỗi cần đổi (mục
3.3), và `migrate` tự sửa chúng: patch ở trên đổi module, rồi `sync_all` nạp lại JSON của `miyano_hrm`, vì JSON có
`modified` mới hơn DB (`import_file_by_path` bỏ qua bản ghi không phải DocType khi `modified` trong DB không cũ hơn
JSON). Test `TestMovedRecordsReimport` giữ điều kiện này cho mọi bản ghi chuyển từ fork: JSON đổi nội dung so với
fork thì phải có `modified` mới hơn.
- Scheduled Job Type cũ do `sync_jobs` tự xoá, vì job không còn trong hooks thì bị xoá.
- Cloud vẫn đang bị sửa, nên runbook chạy hàm kiểm `find_hrms_paths()` trước migrate. Hàm này quét các bảng
  kể ở mục 3.3 tìm đường dẫn tới phần đã chuyển. Kỳ vọng ra đúng 3 Number Card kể trên. Thấy chỗ nào khác thì dừng,
  viết patch cho đúng chỗ đó. Sau migrate hàm phải ra rỗng.

**Thứ tự cài: hai giai đoạn.** Có hai sự thật của Frappe:

- `install-app` đánh dấu **mọi patch đang có trong `patches.txt`** của app là đã chạy
  (`installer.install_app`, `set_as_patched` mặc định `True`, lệnh CLI không có tuỳ chọn tắt). Cài một bản
  `miyano_hrm` đã chứa patch ở trên thì patch đó **không bao giờ chạy**.
- Cài bản tách trong lúc `hrms` còn là fork thì fixtures tạo Custom Field trùng fieldname với trường chuẩn của
  fork, như `so_nguoi_phu_thuoc` hay `travel_request`. Khi đó `CustomField.validate` báo
  "A field with the name … already exists".

Vì vậy:

- **Giai đoạn 1, ngoài kế hoạch này.** `miyano_hrm` được cài lên production sớm, qua luồng cấu hình 04/12.
  Bản này không có code tách, không có patch tách, không có fixtures hay DocType trùng với fork.
  - Nếu luồng 04/12 chậm thì cài một bản khung: chỉ Module Def, `patches.txt` rỗng.
  - Việc cài phải được người dùng cho phép như mọi lần deploy.
- **Giai đoạn 2, go-live.** Đổi code `hrms` sang `v15.64.12` và `miyano_hrm` sang bản tách, rồi chạy **một
  lần `migrate`**. Patch tách được thêm vào `patches.txt` sau lần cài, nên lần này nó chạy.
- **Ràng buộc nhánh.** `feature/split-hrms-v15` không được vào nhánh mà luồng 04/12 cài lên cloud (nhánh chính
  của `miyano_hrm`) cho tới khi giai đoạn 1 đã chạy trên production.
- **Ràng buộc nhánh của `miyano_erp`** (sửa 10/12/2026, review cuối). Nhánh `feature/split-hrms-v15` của `miyano_erp`
  (phần Task 16: gỡ code HR đã chuyển sang `miyano_hrm`) **không được merge vào `develop` của `miyano_erp`**, nhánh mà
  luồng 04/12 phát hành lên cloud, trước giai đoạn 2. Nó chỉ lên production trong cùng lần `migrate` với nhánh tách
  của `miyano_hrm` (mục 5.7 bước 4): lên trước thì mất luật (Server Script đã tắt mà code chưa có), lên sau thì code
  chạy ở cả hai app.
- Bản sao DB dùng tập dượt phải đi đúng hai giai đoạn. Nếu bản sao lưu được lấy trước giai đoạn 1 thì tập dượt
  làm giai đoạn 1 trước.

Trước khi chuyển phải **xả hết hàng đợi RQ**, vì job cũ mang đường dẫn cũ.

### 5.6 Kiểm chứng

**Bench và site:**

| Site | Bench | Dùng để |
|---|---|---|
| `miyano2` | bench2 | Site dev duy nhất: `migrate` không lỗi, `install-app`, `console`, `run-tests` cho `miyano_hrm` |
| `test_site` của CI | bench CI | Cài sạch trên site trắng: `erpnext`, `hrms`, `miyano_hrm` đúng thứ tự mục 5.2, chạy `before_tests` của `hrms` (dữ liệu nền mà test chuyển từ fork cần), rồi `run-tests`. Chạy khi push lên `develop` hoặc `feature/split-hrms-v15`, và khi mở PR |
| `miyano-before` (tạo mới) | **bench "trước", dựng riêng** | Bản sao DB production. Chụp số liệu "production" ở code `2d5fbaa`, rồi migrate lên fork `0c2e5de` và chụp số liệu "trước" |
| `miyano-after` (tạo mới) | **bench tập dượt, dựng riêng** | Cùng bản sao. Chạy giai đoạn 1 nếu cần, rồi quy trình chuyển (mục 5.7), chụp số liệu "sau" |

**Hai giới hạn của `miyano2`** (site dev duy nhất, dùng cho mọi việc từ 09/12/2026):
- Thứ tự cài là `frappe, erpnext, miyano_erp, miyano_hrm, hrms`, khác spec mục 5.2: `miyano_erp` và `miyano_hrm`
  cài trước `hrms`. Frappe nạp hook theo thứ tự này, nên trên `miyano2` `doc_events` của `hrms` chạy sau
  `miyano_hrm`, và nếu hai app cùng `override_doctype_class` một DocType thì `hrms` thắng. Thứ tự đúng chỉ được
  kiểm ở CI.
- `run-tests` để lại dữ liệu test (`_Test Company`…) trên site.

**Yêu cầu với hai bench bản sao:**

- Có **đủ 13 app** đang cài trên production, đúng bản trên cloud (mục 3.3). Nếu thiếu app,
  `remove_orphan_doctypes` xoá DocType của app đó ở lần migrate. Khi đó không còn kiểm được "không có Orphaned
  DocType" và số bản ghi.
- **Bench "trước"** dùng `frappe` 15.120.1, fork `mvl26/erpnext@1d9160f`, và fork `hrms` ở `2d5fbaa` rồi
  `0c2e5de`. Không dùng frappe-bench, vì các site trong frappe-bench dùng chung `apps/` với `miyano`.
- **Bench tập dượt** là một bench riêng, có thể dùng chung bench staging ở mục 6 của kế hoạch 04/12.
  - Không dùng bench2: tập dượt bắt đầu với `hrms` là fork để chạy giai đoạn 1 (mục 5.5), còn bench2 phải
    giữ `v15.64.12` cho `miyano2`.
  - Ghi rõ `erpnext` dùng bản nào.
  - Nếu `hrms` 15.64.12 chạy được với `erpnext` của production, tập dượt thêm một lượt chỉ đổi `hrms`, để tách
    lệch do `hrms` khỏi lệch do `erpnext`. Điều kiện cần: `erpnext` đó có `get_mode_of_payment_account` (mục 4).
    Thiếu thì Expense Claim bị xoá như một DocType mồ côi, nên không tập dượt lượt này.
- Trên mọi site bản sao phải tắt scheduler và tắt gửi email.

**Công cụ chụp số liệu** `miyano_hrm/tools/hr_snapshot.py` chỉ dùng API của `frappe`, nên chạy được trên mọi
bench. Công cụ chụp **mọi tháng có Attendance**, từ 11/2025 tới tháng gần nhất đã đóng, và ghi ra JSON:

- số bản ghi theo DocType;
- từng Attendance: `status`, `leave_type`, `half_day_status`, các mã công, `custom_work_credit`;
- tổng của Bảng Công Tháng;
- `salary_stored`: giá trị đang lưu của mọi Salary Slip có sẵn. Migrate không được làm đổi các giá trị này.
- `salary`: phiếu lương **tính lại trong savepoint**, cho mọi nhân viên có Salary Structure Assignment còn
  hiệu lực trong tháng và đang làm trong tháng, theo bộ lọc nhân viên của Payroll Entry (trạng thái khác Inactive,
  vào làm không sau cuối tháng, nghỉ việc không trước đầu tháng).
  - Trên bench có `miyano_hrm`, công cụ gọi `miyano_hrm.core_patches.apply()` trước khi tính; bản vá nào không áp
    được thì dừng.
  - Gồm `payment_days`, `absent_days`, `leave_without_pay`, `total_working_days`, `gross_pay`, `net_pay`,
    từng thành phần lương.
  - Đọc xong thì rollback về savepoint. **Không huỷ, không xoá phiếu đã có.**
  - Hook chặn, ví dụ `sheet_gate`, mà báo lỗi thì ghi tên lỗi làm giá trị.
- `perms`: các dòng Custom DocPerm của DocType nhân sự.
- `workflows`: tên, DocType và `is_active` của các workflow.
- `server_scripts`, `client_scripts`: tên và cờ bật/tắt của script nhân sự.
- meta của các DocType liên quan.

**So sánh.** So "production" với "trước", rồi "trước" với "sau". Mọi chỗ lệch phải được xếp vào một trong
các loại:

- do 31 commit giữa `2d5fbaa` và `0c2e5de`: chỉ xuất hiện khi so "production" với "trước";
- do upstream `hrms` 15.51 lên 15.64.12 (ghi lại);
- do `frappe` hoặc `erpnext` đổi bản cùng đợt (ghi lại);
- lỗi, phải sửa.

`perms`, `workflows`, `server_scripts`, `client_scripts` và `salary_stored` phải giống hệt nhau giữa "trước"
và "sau". Ngoại lệ duy nhất là 7 script mà mục 5.1 cho tắt: chúng phải chuyển sang tắt.

**Kiểm thử E2E** trên `miyano-after`: danh sách ở Task 20 của kế hoạch.

### 5.7 Quy trình chuyển

Runbook `docs/runbook-chuyen-hrms.md` được viết trong lúc tập dượt, và tập dượt cho tới khi chạy một lượt
không phải sửa gì. Runbook chỉ gồm giai đoạn 2. Giai đoạn 1 là việc của luồng 04/12, runbook chỉ kiểm nó đã
xong.

1. Sao lưu DB, `site_config.json`, file.
2. Kiểm tiền điều kiện:
   - `miyano_hrm` có trong Installed Applications;
   - bản đang cài không chứa patch tách;
   - `find_hrms_paths()` ra đúng 3 Number Card chuẩn của báo cáo giờ làm (mục 3.3, 5.5), không gì khác.
3. Bật maintenance mode và `bench --site <site> scheduler disable`. Chờ job đang chạy xong. Chạy
   `bench purge-jobs --site <site>`.
4. Đổi code:
   - `apps/hrms` sang tag `v15.64.12`;
   - `apps/miyano_hrm` sang bản tách;
   - phần `erpnext` theo runbook của luồng kia;
   - `miyano_erp` sang `develop` tại commit chứa thay đổi 10/12 (mục 5.9) trong cùng lần migrate với `miyano_hrm`.
     Lên lệch thì code chạy ở cả hai app hoặc mất luật. Nhánh `feature/split-hrms-v15` của `miyano_erp` đã cũ (còn
     module `miyano_hr`), không dùng.
5. `bench --site <site> migrate`. Lần này chạy:
   - patch `pre_model_sync` của `miyano_hrm`;
   - 3 patch upstream (mục 3.3), trong đó `remove_ess_user_type_limit` sửa `site_config.json`;
   - patch của `frappe` và `erpnext`.
6. `bench build`.
7. Kiểm tra:
   - log migrate không có dòng "Orphaned DocType(s) found";
   - log migrate không có cảnh báo bản vá lõi không áp được (`core_patches.check_after_migrate`, có Error Log đi kèm);
   - Scheduled Job Type `shift_assignment.mark_expired_shift_assignments_as_inactive` có `stopped = 1` (mục 7, Q-FINAL-1);
   - `find_hrms_paths()` ra rỗng;
   - không còn hook nào trỏ `miyano_erp.miyano_hr.` (`frappe.get_hooks` của `doc_events`, `scheduler_events`,
     `override_whitelisted_methods`, `doctype_js`, `doctype_list_js`); còn thì `miyano_erp` chưa sang nhánh tách, các
     hook nhân sự chạy ở cả hai app (N15);
   - số bản ghi khớp;
   - chụp số liệu và so như mục 5.6;
   - `site_config.json` chỉ khác ở khoá mà patch upstream đổi.
8. Tắt maintenance mode, bật lại scheduler. Theo dõi một vòng `hourly_long`. Job
   `process_auto_shift_creation` đã lỗi từ trước nên không tính là lỗi mới.

Đợt chạy trên production đi cùng `miyano_erp` và nằm ngoài kế hoạch này.

### 5.8 Lịch làm việc tách khỏi Holiday List

Fork tách lịch tuần khỏi Holiday List. Patch `remove_weekly_off_from_holiday_list` (nhãn `#2026-09-14`) có
trong Patch Log của production, nên Holiday List trên cloud không còn thứ Bảy, Chủ nhật. Lịch tuần nằm ở Shift Type
(`custom_working_days`) và Work Calendar Settings.

**Giữ nguyên thiết kế này.** Đây là hành vi production hiện tại. Hệ quả: mọi chỗ code `hrms` 15.64.12 đọc
Holiday List phải được xét. Đo lại ngày 09/12/2026 ở Task 3 có **48** hàm đọc Holiday List. Danh sách và cách
đếm ở mục 4 của `docs/inventory-tach-hrms.md`: hàm tự đọc bảng `Holiday`/`Holiday List`, gọi `is_holiday` hoặc
`get_holiday_list_for_employee` của `erpnext`, hoặc gọi một hàm đã tính mà tên có chữ `holiday`. Bản đo trước
ghi 52 = 19 + 32 + 1 nhưng không ghi cách đếm; phần khác nhau nằm ở nhóm "chưa vá".

- **19 hàm fork đã vá:** phải vá lại trong `miyano_hrm`, theo task của file trong danh sách Nguồn của plan: Task 6
  (hàm cấp module của lịch, đơn nghỉ, `upload_attendance`, báo cáo `employees_working_on_a_holiday`), Task 8
  (`ShiftType`), Task 11 (`AttendanceRequest`, `LeaveApplication`), Task 13 (`SalarySlip`), Task 15
  (`EmployeeBoardingController.update_if_holiday`).
- **28 hàm fork chưa từng vá**, ví dụ:
  - `get_holidays` của roster;
  - `PayrollEntry.get_employees_with_unmarked_attendance`;
  - `validate_holidays` của Compensatory Leave Request;
  - `get_holidays_for_employee` trong `hr/utils`.

  Production đang chạy như vậy, nên **giữ nguyên hành vi**: không vá, liệt kê trong inventory là "ngoài phạm
  vi". 7 hàm trong số này lấy dữ liệu ngày nghỉ qua một hàm đã vá (ví dụ `get_number_of_leave_days` qua
  `get_holidays`), nên đi theo bản vá của hàm kia mà không cần vá riêng.
- **1 hàm mới của 15.64:** `AttendanceRequest.get_shifts_by_date` gọi `is_holiday` của `erpnext`. Fork chưa
  từng thấy hàm này. Không xử lý thì Yêu cầu chấm công bắc qua cuối tuần sẽ tạo công cho thứ Bảy, Chủ nhật.
  Phải xử lý ở Task 11.

### 5.9 Chuyển nốt phần `hrms` còn lại của `miyano_erp` (10/12/2026)

Ngày 10/12/2026 người dùng yêu cầu: phần nào của `miyano_erp` phụ thuộc `hrms` thì chuyển hết sang `miyano_hrm`,
gỡ khỏi `miyano_erp`, làm ngay. Nguồn là file đang có trong `miyano_erp`, không chờ bản xuất 04/12. Mục này thay
các chỗ "chờ bản xuất 04/12" ở mục 5.1, Task 16 và Task 17. Plan:
`docs/superpowers/plans/2026-12-10-chuyen-phan-hrms-con-lai.md`.

**Chuyển sang `miyano_hrm`:**

| Phần | Nguồn trong `miyano_erp` | Số bản ghi |
|---|---|---|
| DocType Employment Contract (JSON, controller) | `miyano_hr/doctype/employment_contract/` | 1, kèm 13 dòng dữ liệu trên `miyano2` |
| Role "HĐLĐ - Xem lương" | `miyano_hr/setup.py` | 1 |
| Cấu hình nhân sự | `miyano_hr/du_lieu/tuy_bien.json` | 11 Custom Field (bỏ `Attendance Request-custom_approver`: fixtures của `miyano_hrm` đã là chủ), 25 Property Setter, 7 List View Settings, 8 mẫu in và 3 mẫu in mặc định, khối HTML "Lịch tháng dạng lưới" |
| Tuỳ biến Employee (Q3; giải Q-T13-2 theo (a)) | `miyano_core/du_lieu/tuy_bien.json` | 4 Custom Field `so_nguoi_phu_thuoc`, `luong_dong_bhxh`, `ma_chinh_sach_bhxh`, `tax_id`; 2 Property Setter `autoname`, `marital_status.options` |
| Workspace HR/Payroll (Q5) | `miyano_workspace/du_lieu/workspaces.json` | 11 workspace: HR, Employee Lifecycle, Expense Claims, Leaves, Performance, Recruitment, Shift & Attendance, Payroll, Salary Payout, Tax & Benefits, Tổng quan |
| Khối HTML đọc DocType `hrms` hoặc chỉ workspace HR dùng | `miyano_workspace/du_lieu/custom_html_blocks.json` | 6: Attendance, Biểu đồ chấm công của tôi, Chi phí (Tạm ứng + hoàn ứng), Chưa chấm công hôm nay + nghỉ hôm nay + công tác tuần + sinh nhật tháng, Phần dưới module nhân sự, Phần dưới module chi phí |
| Report "khoản tạm ứng" (Custom Report trên Employee Advance) | `miyano_reports/du_lieu/reports.json` | 1 |

Các patch `chuyen_doctype_tuy_bien`, `tat_script_cu`, `gieo_lan_dau`, cả thư mục `miyano_hr/` và dòng `Miyano HR`
của `modules.txt` bị gỡ khỏi `miyano_erp`.

**Ở lại `miyano_erp`, do Claude quyết định:**

- RBAC `access/`, như mục 5.1.
- `vietnam_accounting/report/quyet_toan_tncn`: báo cáo kế toán trên GL Entry. Nó chỉ đọc Salary Slip khi có
  `hrms`, có kiểm trước khi đọc.
- Report "Lịch hết hạn và thanh toán hợp đồng" của `contract_management`: đọc Employment Contract khi DocType có.
- `vietnam_accounting` ghi 3 tài khoản HR/lương trên Company khi có `hrms`.
- Workspace "Home" (module Setup) và "Calendar" (không module, link nhiều phân hệ). Chúng dùng 5 khối HTML mà
  `miyano_hrm` làm chủ: Home dùng 4 khối chấm công, Calendar dùng "Lịch tháng dạng lưới".
  - Thiếu `miyano_hrm` thì `Workspace.get_custom_blocks` (có `@handle_not_exist`) trả `[]` khi một khối không tồn tại.
    Trang vẫn mở, biểu đồ, lối tắt, thẻ vẫn hiện, nhưng người không phải Administrator mất **mọi** khối HTML trên
    workspace đó, không chỉ 5 khối thiếu. Administrator bỏ qua kiểm quyền.
  - Không sửa code `miyano_erp` để lọc khối thiếu: production luôn có `miyano_hrm`, còn lọc trong `_ghi` làm Home mất
    khối vĩnh viễn khi cài theo thứ tự của `miyano2`.
- Chỉ link tới Employee hoặc Department của `erpnext`, không phụ thuộc `hrms`: Daily Uniform 5S Check (Miyano
  Office), hai trường của Contract, Supply Notification Department, Phan He ERP, precision `Employee.ctc` trong
  `lam_tron.json`.

**Cách:**

- **Gieo như `miyano_erp` đang gieo:** chỉ tạo cái còn thiếu, giữ chỉnh sửa của người dùng. Workspace còn đúng
  bản gốc của app thì thay bằng bản site chính.
  - Workspace không đi qua `fixtures`. Đây là đổi cơ chế so với Q5: Q5 chỉ định chủ là `miyano_hrm`, còn "qua
    fixtures" là vì lúc đó giả định có bản xuất 04/12.
  - Lý do: giữ đúng hành vi đang có. Fixtures nhập lại theo `modified` của file, nên bản `hrms` mới hơn sẽ thắng.
- **Module.** Employment Contract và mọi bản ghi đang mang module `Miyano HR` đổi sang `Miyano HRM`; Module Def
  `Miyano HR` bị xoá. Trên `miyano2` có 1 DocType, 11 Custom Field, 21 Property Setter và 1 mẫu in như vậy.
  - 6 bản ghi Employee chuyển từ `Miyano Core` cũng đổi sang `Miyano HRM`, nếu đang mang `Miyano Core`.
  - Lý do: `uninstall-app` xoá Custom Field theo module, nên bản ghi phải mang module của app chủ.
- **Không dùng patch.** `before_install` và `before_migrate` của `miyano_hrm` làm các việc dưới, chạy lại an toàn.
  Lý do: `install-app` đánh dấu mọi patch là đã chạy (N15).
  - Đảm bảo role.
  - Employment Contract còn là DocType tạo tay (production: `custom = 1`, module `HR`) thì bỏ `custom`.
  - Đặt module `Miyano HRM`.
  - Đổi module như trên, trước khi `migrate` đồng bộ JSON. Như vậy `remove_orphan_doctypes` tìm được controller ở
    `miyano_hrm`.
- **Script cũ.** `after_install` của `miyano_hrm` gọi thêm `disable_converted_scripts`. Nó thay `tat_script_cu`
  mà `after_install` của `miyano_erp` từng gọi.
- **CI.** Bước CI tạo hai trường Employee (Q-T13-2 (b)) bị gỡ, vì `miyano_hrm` tự tạo.
- **Phát hành.** Hai repo vẫn lên production cùng một lần (N15). Nếu luồng 04/12 còn xuất cấu hình, bản xuất
  phải loại mọi bản ghi ở bảng trên.

## 6. Quyết định

**Người dùng đã chốt (09/12/2026):**

- Tách từ `mvl26/hrms` `develop@0c2e5de`.
- Phần `hrms` đi vào app riêng `miyano_hrm`.
- Hướng A cho ranh giới với `miyano_erp`.
- Cách 1.
- `hrms` 15.64.x. Người dùng nhận đề xuất bằng yêu cầu "viết kế hoạch".

**Từ kế hoạch 04/12 (người dùng đã chốt ngày 04/12/2026):** phần nhân sự vào `miyano_hrm`; cấu hình lên
production sớm bằng nhánh phát hành riêng.

**Người dùng chốt thêm (09/12/2026), sau review:**

- **Q3: theo kế hoạch 04/12.** Employment Contract, role "HĐLĐ - Xem lương" và tuỳ biến trên Employee,
  Department, Designation vào `miyano_hrm`. Cả module `Miyano HR` bị gỡ khỏi `miyano_erp` (mục 5.1).
- **Q4: theo đề xuất.**
  - `miyano_hrm` không tạo workflow; `WF-BT` của RBAC là chủ.
  - Bản ghi "Cong Tac Approval" đang tắt trên production giữ nguyên.
  - E2E kiểm cả hai ca: không workflow nào bật, như production, và bật `WF-BT`.
- **Q5: workspace HR vào `miyano_hrm`**, qua fixtures của luồng 04/12. `miyano_workspace` bỏ workspace HR
  (mục 5.1).

**Người dùng chốt thêm (10/12/2026):** phần nào của `miyano_erp` phụ thuộc `hrms` thì chuyển hết sang `miyano_hrm`
ngay, lấy từ file đang có, theo đề xuất của Claude (mục 5.9).

**Claude quyết định (người dùng có thể sửa):**

- Phần ở lại `miyano_erp`, module `Miyano HRM` cho Employment Contract, workspace gieo bằng code thay vì fixtures
  (mục 5.9).
- Ngoại lệ ranh giới ở mục 5.1, gồm cả việc RBAC là chủ duy nhất của Custom DocPerm, Workflow và role.
- Module ở mục 5.2. Thứ tự cài `miyano_hrm` trước `miyano_erp`, theo kế hoạch 04/12.
- Giữ cơ chế `fixtures`, không dùng `custom/*.json`, cho các bản ghi của fork, để giữ đúng hành vi "đồng bộ
  lại mỗi lần migrate".
- Không chuyển quyền fork sửa trong JSON (mục 5.3).
- Chép cơ chế `core_patches` của `miyano_erp`, không phụ thuộc `miyano_erp`.
- Ghim tag `v15.64.12`.
- Chép code sang mà không mang lịch sử git. Commit đầu tiên ghi nguồn `mvl26/hrms@0c2e5de`, fork để lại làm
  kho tra cứu.
- Hai giai đoạn cài (mục 5.5). Không viết patch đổi chuỗi `hrms.`, thay bằng hàm kiểm.
- Hai bench bản sao có đủ app của production (mục 5.6). Mốc "trước" là `0c2e5de`, cộng một lần chụp ở
  `2d5fbaa` để tách lệch do 31 commit.
- Chụp số liệu mọi tháng, tính lại phiếu lương trong savepoint.
- Giữ lịch tuần tách khỏi Holiday List (mục 5.8).

## 7. Còn mở, cần người dùng trả lời trước task tương ứng

- **Q1. PWA nhân viên (`/hrms`) và branding.** **Đã chốt (a) ngày 09/12/2026.** Fork sửa giao diện: form Yêu cầu chấm công tự ẩn/hiện buổi
  nửa ngày và câu hỏi ăn trưa, form nghỉ phép, router, logo, tên "Miyano HR". Một app khác không ghi đè được
  SPA Vue của `hrms`. Ba hướng:
  - **(a) Dùng giao diện gốc.** Quy tắc nghiệp vụ đã được kiểm ở server (`require_lunch_answer`…). Người
    dùng thấy thay đổi: tự chọn buổi, logo Frappe HR.
  - **(b) Chép PWA sang `miyano_hrm`** ở route riêng và chuyển hướng `/hrms` sang đó. Giữ nguyên giao diện,
    nhưng lại thành một bản fork của frontend.
  - **(c) Giữ sửa frontend** như một ngoại lệ trong `CORE_DEVIATIONS.md`.

  Claude đề xuất (a) cho đợt v15, vì phần sửa nhỏ và luật đã có ở server. Áp dụng cho Task 18.
- **Q2. Bản sao lưu DB production và hai bench bản sao.** Cần người dùng:
  - đưa bản sao lưu: DB, file và `site_config.json` không có bí mật;
  - cho phép dựng hai bench riêng: bench "trước" và bench tập dượt (mục 5.6). Cần mã nguồn đúng bản của 13
    app, gồm repo riêng `miyano_portal`, `miyano_pda`, `erp_ai`, `miyano_kho_tep` và fork `mvl26/erpnext`.

  Không dựng gì trên frappe-bench. Áp dụng cho Task 4 và Task 20.
- **Q-FINAL-1, Q-FINAL-2 (review cuối, 10/12/2026).** Hai job lịch của `hrms` 15.64 làm đổi số liệu Miyano mà
  production chưa từng chạy: job mới đặt Inactive cho phân ca hết hạn (lịch tuần Miyano chỉ đọc phân ca Active), và
  cộng dồn phép năm hằng tháng nay chạy thật. Câu hỏi, phương án, trạng thái ở `docs/cho-nguoi-dung.md`; danh sách đủ
  các job và hook ghi dữ liệu mà 15.64 đổi ở mục N14 của file đó. Đang làm: dừng job phân ca (Q-FINAL-1 a), chấp nhận
  cộng dồn phép (Q-FINAL-2).

**Đã chốt ngày 09/12/2026 (mục 6):** Q3 theo kế hoạch 04/12, Q4 theo đề xuất, Q5 workspace HR vào
`miyano_hrm`.

**Việc phải báo luồng cấu hình 04/12**, vì do các quyết định trên mà ra:

- Gỡ Employment Contract khỏi `miyano_erp` cùng lúc đưa nó vào `miyano_hrm` (mục 5.1).
- Bỏ 11 workspace HR/Payroll khỏi `miyano_workspace`.
- Danh sách loại của công cụ xuất phải có:
  - các bản ghi trong fixtures của fork, ví dụ `Attendance Request-reason-options`;
  - hai trường mồ côi trên Shift Type.

  Ở bản tách, danh sách này thêm 7 script đã viết thành code.
- Workflow `WF-*` và "Cong Tac Approval" không đưa vào fixtures, như kế hoạch 04/12 đã ghi.
- **Hai luồng cùng ghi vào thư mục `miyano_hrm/fixtures/`.**
  - Kế hoạch 04/12 coi thư mục này là "do công cụ sinh". Bản tách đặt ở đó `custom_field.json` và
    `property_setter.json` của fork.
  - Công cụ không được xoá hay ghi đè file mà nó không sinh.
  - Danh sách `fixtures` trong `hooks.py` ghép danh sách sinh ra (`fixtures_khai_bao.py`) với danh sách của
    fork.

Kiểm trên bản sao, ở Task 4: có bao nhiêu Business Trip, và chúng có đi qua "Đã ra QĐ" / "Hoàn tất" không.
Kết quả dùng làm đối chiếu cho ca "như production" của E2E, không còn là điều kiện để chốt Q4.

## 8. Lịch sử sửa

**10/12/2026, chuyển nốt phần `hrms` của `miyano_erp`:** thêm mục 5.9, ghi chú ở mục 5.1, quyết định ở mục 6.

**09/12/2026, Task 3 (kiểm kê fork, `docs/inventory-tach-hrms.md`):**

- Mục 3.1: đo lại số file. Chỉ khác copyright là 403 file chứ không phải khoảng 317; sửa thật là 134 file (20
  file test upstream chứ không phải 100; 10 workspace chứ không phải 13; 12 JSON DocType). Bỏ `.github/` thì còn
  16 file xoá. Bảng "upstream sửa trùng" khớp; ghi thêm việc 15.64 bỏ `translations/*.csv`. `docs/spec/` có 26
  file chứ không phải 23.
- Mục 3.2, 5.1: thêm patch `gieo_lan_dau` của `miyano_erp`; ghi 21 Property Setter của `tuy_bien.json` không có
  trong bản xuất 04/12.
- Mục 5.8: 48 = 19 + 28 + 1 hàm đọc Holiday List thay cho 52 = 19 + 32 + 1, ghi cách đếm; hàm đã vá thuộc Task 6,
  8, 11, 13, 15 chứ không chỉ Task 6, 11.

**09/12/2026, người dùng đổi cách kiểm:** không tạo `hrm-test.localhost`, `hrm-clean.localhost`. `miyano2` dùng
cho mọi việc, kể cả `run-tests`. Cài sạch trên site trắng chuyển cho CI. Sửa mục 5.6, ghi hai giới hạn của `miyano2`.

**09/12/2026, Task 1:** `hrms` từ 15.64.11 cần `erpnext` ≥ 15.128.0 (mục 4). Người dùng chốt nâng `erpnext` bench2
lên `v15.128.0`, giữ `hrms` `v15.64.12`. Sửa mục 4 và 5.6.

**09/12/2026, sau review và đối chiếu kiểm kê cloud:**

- Thêm mục 3.3 (production theo kiểm kê) và mục 3.4 (khớp với kế hoạch cấu hình 04/12). Đo lại bảng upstream
  tới `v15.64.12`.
- Mục 5.5: sửa thứ tự chuyển. Bản cũ cài `miyano_hrm` bản cuối khi `hrms` còn là fork, nên patch tách bị
  đánh dấu đã chạy và fixtures báo "already exists". Thay bằng hai giai đoạn. Bỏ patch đổi chuỗi `hrms.`,
  vì DB không có chuỗi nào cần đổi.
- Mục 5.1 và 5.3:
  - RBAC là chủ của quyền và workflow; bỏ việc tạo Custom DocPerm trong `miyano_hrm`;
  - xác định logic người duyệt mặc định đang quyết định kết quả;
  - Server Script đã viết lại thành code thì chuyển theo hai bước.
- Mục 5.2: thứ tự cài theo kế hoạch 04/12, thêm module `Miyano Bep An` của luồng kia.
- Mục 5.6:
  - không dựng site bản sao trên frappe-bench;
  - hai bench bản sao có đủ 13 app;
  - thêm lần chụp ở `2d5fbaa`;
  - chụp mọi tháng; tính phiếu lương trong savepoint thay vì huỷ/xoá phiếu thật;
  - thêm quyền, workflow, script vào số liệu so sánh.
- Mục 5.7: runbook chỉ cho giai đoạn 2, thêm kiểm tiền điều kiện, ghi 3 patch upstream và thay đổi
  `site_config.json`.
- Thêm mục 5.8 (Holiday List) và câu hỏi Q3–Q5.

**09/12/2026, người dùng chốt Q3, Q4, Q5:**

- Mục 5.1:
  - nghiệp vụ nhân sự trên DocType `erpnext` vào `miyano_hrm`;
  - gỡ cả module `Miyano HR` khỏi `miyano_erp`;
  - workspace HR thuộc fixtures `miyano_hrm`;
  - 7 script đã viết thành code thì **tắt** (không xoá), cùng bản phát hành với việc gỡ khỏi fixtures. Bản
    trước ghi 2 Server Script và xoá.
- Mục 3.2, 3.3: bổ sung `hop_dong_lao_dong.py`, `setup.py` và hai patch của `miyano_hr`; có 3 script HĐLĐ chứ
  không phải 2.
- Mục 5.3, 5.6, 6, 7 theo các quyết định trên.

**10/12/2026, review Task 16:** mục 5.7 bước 4 ghi `miyano_erp` `feature/split-hrms-v15` phải lên cùng lần migrate với `miyano_hrm`; N11 sửa việc đổi tên Scheduled Job Type cũng xảy ra trên production; thêm Q-T16-2 (controller Employment Contract).

**10/12/2026, review cuối cả nhánh:**

- Mục 3.3, 5.5, 5.7: DB production có chuỗi `hrms.` ở 3 Number Card chuẩn của báo cáo giờ làm; `migrate` tự sửa (JSON
  có `modified` mới hơn). `find_hrms_paths()` trước migrate ra đúng 3 bản ghi đó, sau migrate ra rỗng.
- Mục 5.5: thêm ràng buộc nhánh của `miyano_erp`.
- Mục 5.6: CI chạy khi push `feature/split-hrms-v15` và chạy `before_tests` của `hrms`; công cụ chụp chỉ tính lại lương
  cho nhân viên đang làm trong tháng và áp bản vá lõi trước khi tính.
- Mục 5.7: thêm kiểm sau migrate (bản vá lõi, job phân ca hết hạn đã dừng).
- Mục 7: Q-FINAL-1, Q-FINAL-2; liệt kê thay đổi job lịch và hook của 15.64 (N14 của `docs/cho-nguoi-dung.md`).

**10/12/2026, sửa theo review cuối chuyển phần `hrms` còn lại (mục 5.9):** sửa mục 5.7 bước 4 (bản `miyano_erp` để
phát hành là `develop`, không phải nhánh tách đã cũ); sửa câu Home/Calendar khi thiếu `miyano_hrm`; thêm bước kiểm sau
migrate vào runbook Task 20 (plan 09/12); N15, N17 bổ sung rủi ro và quyết định (bản dịch, gieo một lần, không gỡ app,
hai repo lên cùng nhau).

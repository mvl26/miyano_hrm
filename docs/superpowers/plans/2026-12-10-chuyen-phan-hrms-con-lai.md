# Chuyển nốt phần `hrms` còn lại của `miyano_erp` sang `miyano_hrm`: kế hoạch thực hiện

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `miyano_erp` không còn module `Miyano HR`, workspace HR, report HR hay tuỳ biến Employee của nhân sự.
Tất cả chuyển sang `miyano_hrm`, và người dùng thấy như cũ.

**Architecture:** Chép nguyên dữ liệu và luật gieo của `miyano_erp` sang ba module code mới trong
`miyano_hrm/miyano_hrm/`, rồi gỡ bản ở `miyano_erp`. Đổi module của bản ghi bằng hook `before_install` và
`before_migrate`, chạy lại an toàn, không dùng patch.

**Tech Stack:** Frappe v15.129, ERPNext v15.128.0, HRMS v15.64.12, Python 3.12, MariaDB.

**Spec:** [`docs/superpowers/specs/2026-12-09-tach-hrms-v15-design.md`](../specs/2026-12-09-tach-hrms-v15-design.md),
**mục 5.9** (nguồn, đích, phần ở lại, cách gieo, đổi module). Đọc mục 5.9 và mục 5.1 trước.

## Global Constraints

- Luật của `CLAUDE.md` giữ nguyên. Riêng lần này:
  - **không commit**, không tạo hay đổi nhánh ở cả hai repo; người dùng chưa cho phép;
  - mỗi task để thay đổi trong working tree và ghi danh sách file đã đổi vào report.
- Trong `miyano_erp` chỉ sửa working tree của nhánh đang checkout (`develop`, HEAD `75259ce`). Không đụng tới
  `CLAUDE.md` và `docs/chuan-bi-nang-cap-v16.md` của repo đó.
- `apps/hrms` phải đúng tag `v15.64.12` và sạch: `git -C /home/miyano/frappe-bench2/apps/hrms status --porcelain`
  ra rỗng.
- `bench` chỉ chạy ở `/home/miyano/frappe-bench2`, chỉ trên site `miyano2`. Không đụng `/home/miyano/frappe-bench`,
  site `miyano` hay production.
- Không sửa dữ liệu nghiệp vụ trên `miyano2` để test qua (N16).
- Lệnh chạy tay (`bench execute`, `console`) gọi `miyano_hrm.core_patches.apply()` trước.
- Code: ruff, tab, nháy kép, dòng 110 ký tự. Comment và docstring tiếng Việt. Tên hàm tiếng Anh, không bắt đầu bằng
  `_` nếu là method của Document.
- Dữ liệu gieo chép **nguyên văn** từ file của `miyano_erp`. Chỉ được sửa các chỗ plan ghi rõ: bỏ `custom_approver`,
  đổi `"Miyano HR"` thành `"Miyano HRM"`.
- Không chép `miyano_erp/miyano_hr/tests/goc/server_scripts.json` sang `miyano_hrm`. Nó chứa nội dung script của
  cloud (luật `CLAUDE.md`).
- **N16:** trên `miyano2`, bộ test đầy đủ của `miyano_hrm` đang có khoảng 140 lỗi do dữ liệu nhập tay. Vì vậy:
  - mỗi task: test của task xanh, test các module `miyano_erp` bị đụng xanh hoặc không có lỗi mới so với bản nền;
  - Task 4: bộ test đầy đủ không có lỗi mới so với bản nền.

  Bản nền nằm ở `/tmp/claude-1000/s/364332829855/scratchpad/hrsplit/base_*.log`.

## Review Focus

1. **Site đã có module `Miyano HR` của `miyano_erp`** (`miyano2`; production nếu giai đoạn 1 đã cài `miyano_erp`
   `develop`). `migrate` phải giữ DocType Employment Contract, không in dòng `Orphaned`, và 13 dòng dữ liệu còn
   nguyên. Kiểm ở Task 1 Step 6.
2. **Production chưa có `miyano_erp`:** Employment Contract là DocType tạo tay, `custom = 1`, module `HR`. Sau bước
   `before_migrate` nó phải là DocType chuẩn của `miyano_hrm`. Test ở Task 1.
3. **Bản ghi người dùng đã chỉnh không bị ghi đè:**
   - Property Setter khác giá trị;
   - List View Settings đã có;
   - workspace đã sửa khác bản gốc.

   Test ở Task 2 và Task 3.
4. **Site chỉ có `miyano_hrm` (CI):** sau `install-app`, Employee có `so_nguoi_phu_thuoc` và `ma_chinh_sach_bhxh`, và
   lưu Salary Slip không lỗi cột, khi không còn bước CI tạo hai trường. Test ở Task 2.
5. **Workspace "Home" và "Calendar" của `miyano_erp`** vẫn hiện khối HTML. Năm khối chúng dùng phải có trong dữ liệu
   gieo của `miyano_hrm`. Test ở Task 3.

---

## Chuẩn bị (controller làm trước Task 1)

- Bản nền test đã chạy ngày 10/12/2026: `miyano_hrm` đầy đủ, và 7 module test của `miyano_erp`. File `base_rc.txt`
  ghi mã thoát.
- `bench --site miyano2 backup`. Ghi đường dẫn file backup vào ledger trước lần `migrate` đầu tiên của Task 1.

### Task 1: Employment Contract và module `Miyano HR` sang `miyano_hrm`

**Files:**
- Create: `miyano_hrm/miyano_hrm/doctype/__init__.py`, `miyano_hrm/miyano_hrm/doctype/employment_contract/__init__.py`
- Create: `miyano_hrm/miyano_hrm/doctype/employment_contract/employment_contract.json`. Chép từ
  `$B2/apps/miyano_erp/miyano_erp/miyano_hr/doctype/employment_contract/employment_contract.json`, chỉ đổi
  `"module": "Miyano HRM"` và `"modified": "2026-12-10 10:00:00.000000"`.
- Create: `miyano_hrm/miyano_hrm/doctype/employment_contract/employment_contract.py`. Chép nguyên controller (lớp
  `EmploymentContract(Document)`).
- Create: `miyano_hrm/miyano_hrm/hr_module_move.py`
- Modify: `miyano_hrm/hooks.py`, thêm `before_install` và `before_migrate`.
- Test: `miyano_hrm/miyano_hrm/tests/test_hr_module_move.py`
- `miyano_erp`, xoá:
  - `miyano_erp/miyano_hr/doctype/` (cả thư mục);
  - `miyano_erp/miyano_hr/patches/v1_0/chuyen_doctype_tuy_bien.py` và dòng của nó trong `patches.txt`;
  - dòng `Miyano HR` trong `modules.txt`;
  - hàm `before_install` trong `miyano_hr/setup.py`;
  - trong `hooks.py`, mục `miyano_erp.miyano_hr.setup.before_install` (`before_install`) và
    `miyano_erp.miyano_hr.setup.dam_bao_vai_tro` (`before_migrate`), cùng comment của hai mục;
  - test `test_hop_dong_lao_dong_la_doctype_cua_module` và import `chuyen_doctype_tuy_bien` trong
    `miyano_hr/tests/test_cham_cong_va_noi_day.py`.

**Interfaces:**
- Produces, ở `miyano_hrm.miyano_hrm.hr_module_move`:
  - hằng số `ROLE = "HĐLĐ - Xem lương"`, `OLD_MODULE = "Miyano HR"`, `NEW_MODULE = "Miyano HRM"`,
    `DOCTYPE = "Employment Contract"`;
  - `ensure_role() -> None`: tạo Role khi thiếu, `desk_access = 1`;
  - `convert_employment_contract() -> bool`: DocType có trên site mà `custom = 1` hoặc module khác `NEW_MODULE`
    thì đặt `custom = 0`, `module = NEW_MODULE` bằng `frappe.db.set_value(..., update_modified=False)`. Trả `True`
    khi có đổi;
  - `rehome_module_records() -> dict[str, int]`: mọi trường Link tới `Module Def`, gồm cả DocField và Custom
    Field, trên DocType có bảng và không phải Single. Đổi giá trị `OLD_MODULE` thành `NEW_MODULE`. Trả về
    `{doctype: số bản ghi đã đổi}`;
  - `drop_old_module_def() -> bool`: xoá Module Def `OLD_MODULE` bằng `frappe.db.delete`, chỉ khi đủ ba điều kiện:
    - `app_name` là `miyano_erp` hoặc `miyano_hrm`;
    - `frappe.local.module_app` không có `miyano_hr`;
    - không còn bản ghi nào trỏ tới nó.
  - `before_install()`, `before_migrate()`: gọi `ensure_role`, `convert_employment_contract`,
    `rehome_module_records`, `drop_old_module_def`, theo thứ tự đó.
- Task 2 dùng `ensure_role`, `NEW_MODULE`.

- [ ] **Step 1: Viết test đỏ** `test_hr_module_move.py`, lớp `TestHrModuleMove(FrappeTestCase)`:
  - `test_employment_contract_is_standard_doctype_of_app`:
    - `frappe.db.get_value("DocType", "Employment Contract", ["custom", "module"]) == (0, "Miyano HRM")`;
    - `get_controller("Employment Contract").__module__ ==
      "miyano_hrm.miyano_hrm.doctype.employment_contract.employment_contract"`;
    - `meta.autoname == "HDLD-.YYYY.-.###"`;
    - các trường `basic_salary`, `insurance_salary`, `allowance_total`, `salary_note` có `permlevel == 1`;
    - dòng quyền mức 1 chỉ có role `ROLE`.
  - `test_convert_custom_doctype_like_production`:
    - đặt `custom = 1`, `module = "HR"` bằng `frappe.db.set_value(update_modified=False)`;
    - `convert_employment_contract()` trả `True`, `(custom, module) == (0, "Miyano HRM")`;
    - gọi lần hai trả `False`.
  - `test_rehome_and_drop_old_module_def`. Không DDL, để rollback được:
    - Module Def `Miyano HR` thiếu thì chèn bằng `frappe.get_doc({...,"custom": 1}).db_insert()`;
    - tạo Property Setter mức DocType trên Employment Contract, `property = "sort_order"`, `value = "ASC"`,
      `module = "Miyano HR"`;
    - sau `rehome_module_records()`, Property Setter mang `"Miyano HRM"`;
    - `drop_old_module_def()` trả `True` và Module Def không còn.
  - `test_drop_keeps_module_def_still_referenced`: còn bản ghi trỏ `Miyano HR`, nghĩa là gọi `drop_old_module_def()`
    mà chưa gọi `rehome_module_records()`. Kỳ vọng trả `False`.
  - `test_role_and_idempotent_before_migrate`: gọi `before_migrate()` hai lần không lỗi; Role `ROLE` có.
- [ ] **Step 2: Chạy, kỳ vọng FAIL** (thiếu module `hr_module_move`).
  Lệnh: `bench --site miyano2 run-tests --app miyano_hrm --module miyano_hrm.miyano_hrm.tests.test_hr_module_move`.
- [ ] **Step 3: Tạo DocType trong `miyano_hrm` và `hr_module_move.py`.** Khai trong `miyano_hrm/hooks.py`:
  - `before_install = ["miyano_hrm.miyano_hrm.hr_module_move.before_install"]`;
  - `before_migrate = ["miyano_hrm.miyano_hrm.hr_module_move.before_migrate"]`;
  - comment tiếng Việt nói vì sao không dùng patch (spec mục 5.9).
- [ ] **Step 4: Gỡ ở `miyano_erp`** đúng danh sách "xoá" ở trên. `grep -rn "Miyano HR\b\|chuyen_doctype_tuy_bien"`
  trong `miyano_erp/miyano_erp` (bỏ `docs/`) không còn chỗ gọi. Test của `miyano_erp` nào đếm `modules.txt` thì
  sửa số.
- [ ] **Step 5: Chạy test của task, kỳ vọng PASS.** Lệnh như Step 2.
- [ ] **Step 6: Migrate thật trên `miyano2`** (đã backup ở phần Chuẩn bị).
  - `bench --site miyano2 migrate`: rc 0, không có `Orphaned`, không traceback.
  - Sau đó kiểm:
    - `frappe.db.count("Employment Contract") == 13`;
    - DocType mang `(0, "Miyano HRM")`;
    - không còn Module Def `Miyano HR`;
    - mọi DocType có trường Link tới Module Def đều có 0 bản ghi mang `Miyano HR`.
  - Chạy lại test của task và `miyano_erp.miyano_hr.tests.test_cham_cong_va_noi_day`.
  - `apps/hrms` sạch.
- [ ] **Step 7: Điểm commit.** Không commit. Ghi danh sách file đổi của cả hai repo vào report.

### Task 2: Cấu hình nhân sự và tuỳ biến Employee sang `miyano_hrm`; gỡ hết `miyano_hr` khỏi `miyano_erp`

**Files:**
- Create: `miyano_hrm/miyano_hrm/seed_data/hr_customizations.json`. Nội dung là
  `miyano_erp/miyano_hr/du_lieu/tuy_bien.json`, với ba chỗ sửa:
  - bỏ `Attendance Request`, `custom_approver` khỏi `custom_fields`, vì fixtures của `miyano_hrm` là chủ. Khoá
    rỗng thì bỏ khoá;
  - thêm vào `custom_fields["Employee"]` 4 trường của `miyano_erp/miyano_core/du_lieu/tuy_bien.json`
    (`so_nguoi_phu_thuoc`, `luong_dong_bhxh`, `ma_chinh_sach_bhxh`, `tax_id`), giữ đúng thứ tự `insert_after`;
    thêm vào `property_setters` 2 Property Setter Employee của file đó (`autoname`, `marital_status.options`);
  - mọi giá trị `"Miyano HR"` đổi thành `"Miyano HRM"`.
- Create: `miyano_hrm/miyano_hrm/hr_customizations.py`, bản chép `miyano_erp/miyano_hr/setup.py` (bỏ
  `before_install`), đổi tên hàm.
- Modify: `miyano_hrm/hooks.py`: `after_install`, `after_migrate`.
- Modify: `.github/workflows/ci.yml`: bỏ bước Q-T13-2 (b), gồm comment và lệnh `create_custom_fields` ngay sau
  `install-app miyano_hrm`.
- Test:
  - `miyano_hrm/miyano_hrm/tests/test_hr_customizations.py`, chuyển từ `test_tuy_bien_con_lai.py` và
    `test_cham_cong_va_noi_day.test_cau_truc_nhu_site_chinh`;
  - `miyano_hrm/miyano_hrm/tests/test_hr_print_formats.py`, chuyển từ `test_mau_in.py`;
  - sửa `miyano_hrm/miyano_hrm/tests/test_single_owner.py`.
- `miyano_erp`:
  - xoá cả `miyano_erp/miyano_hr/`;
  - xoá hai dòng `tat_script_cu`, `gieo_lan_dau` trong `patches.txt`;
  - xoá hai mục `miyano_erp.miyano_hr.setup.after_install` và `.after_migrate` trong `hooks.py`, sửa comment khối
    nhân sự ở `doc_events` (khoảng dòng 599);
  - xoá 4 Custom Field và 2 Property Setter Employee khỏi `miyano_core/du_lieu/tuy_bien.json`;
  - sửa docstring `miyano_core/setup.py` ("8 trường" thành 4 trường, bỏ phần Employee) và hai comment "Đứng trước
    Nhân sự" trong `hooks.py`;
  - sửa `docs/miyano_hr/` của repo đó (tìm bằng `grep -rln "miyano_hr" docs`) cho đúng: đã chuyển sang `miyano_hrm`.

**Interfaces:**
- Consumes: `hr_module_move.ensure_role`, `hr_module_move.NEW_MODULE` (Task 1).
- Produces, ở `miyano_hrm.miyano_hrm.hr_customizations`. Mỗi hàm giữ đúng luật của hàm gốc trong `setup.py`:
  - `load_data() -> dict`;
  - `ensure_structure() -> None` ← `dam_bao_cau_truc`;
  - `ensure_property_setters() -> list[str]` ← `dam_bao_property_setter`;
  - `seed_list_view_settings() -> list[str]` ← `gieo_list_view_settings`;
  - `seed_print_formats() -> list[str]` ← `gieo_mau_in`;
  - `seed_initial_data() -> None` ← `gieo_du_lieu`;
  - `rehome_core_records() -> int`, mới: 6 bản ghi Employee lấy từ `miyano_core`. Bản nào đang mang module
    `"Miyano Core"` thì đổi sang `NEW_MODULE`, `update_modified=False`. Trả số bản ghi đã đổi.
    - Custom Field tìm theo tên `Employee-<fieldname>`.
    - Property Setter tìm theo `(doc_type, field_name, property)`.
  - `after_install()`: `ensure_structure()`, `seed_initial_data()`, rồi
    `miyano_hrm.patches.v1_0.disable_converted_scripts.execute()`;
  - `after_migrate()`: `ensure_structure()`, `seed_print_formats()`, `seed_list_view_settings()`,
    `rehome_core_records()`.
- Hooks: thêm `"miyano_hrm.miyano_hrm.hr_customizations.after_install"` vào cuối `after_install`. Thêm
  `"miyano_hrm.miyano_hrm.hr_customizations.after_migrate"` vào `after_migrate`, trước
  `core_patches.check_after_migrate`.

- [ ] **Step 1: Viết test đỏ.**
  - Chuyển test của `test_tuy_bien_con_lai.py`, `test_mau_in.py` và `test_cau_truc_nhu_site_chinh`, đổi import
    sang `hr_customizations`. Giữ nguyên mọi assert về giá trị.
  - Helper `nhan_vien` và `nguoi_duyet_bat_buoc` viết lại trong file test hoặc helper test sẵn có của
    `miyano_hrm`, không import `miyano_erp`.
  - Bỏ `test_patch_tat_script_cu`: `test_disable_converted_scripts` của `miyano_hrm` đã phủ.
  - Thêm:
    - `test_employee_fields_for_payroll`: sau `ensure_structure()`, meta Employee có `so_nguoi_phu_thuoc` kiểu
      `Int` và `ma_chinh_sach_bhxh` kiểu `Select`, options `"vn-standard-gross\nvn-net-to-gross"`. Hai trường
      Custom Field `Salary Slip-so_nguoi_phu_thuoc` và `Salary Slip-ma_chinh_sach_bhxh` của fixtures có
      `fetch_from` trỏ đúng hai trường này.
    - `test_rehome_core_records`: đặt module của `Employee-tax_id` thành `"Miyano Core"` (`db.set_value`), gọi
      `rehome_core_records()`. Kỳ vọng ≥ 1 và module là `"Miyano HRM"`. Một Property Setter Employee đang mang
      module khác `Miyano Core`, ví dụ `None`, thì giữ nguyên.
    - `test_approver_field_owned_by_fixtures_only`: `custom_approver` không có trong `load_data()`.
  - Trong `test_single_owner.py`:
    - `test_no_field_or_setter_has_two_owners` đọc thêm `seed_data/hr_customizations.json` làm nguồn của
      `miyano_hrm`, và kiểm không khoá nào nằm ở cả fixtures lẫn file đó;
    - thêm `test_erp_has_no_hr_module`: chỉ chạy khi có `miyano_erp`. Kiểm `modules.txt` của `miyano_erp` không có
      `Miyano HR`, không có thư mục `miyano_erp/miyano_hr`, `hooks.py` của `miyano_erp` không chứa
      `miyano_erp.miyano_hr.`, và `miyano_core/du_lieu/tuy_bien.json` không có `custom_fields["Employee"]`;
    - sửa docstring và các chỗ "chờ bản xuất 04/12" cho đúng hiện trạng;
    - `test_doc_events_not_duplicated` bỏ ngoại lệ `miyano_erp.miyano_hr.setup.`.
- [ ] **Step 2: Chạy, kỳ vọng FAIL** (thiếu `hr_customizations`).
  - `--module miyano_hrm.miyano_hrm.tests.test_hr_customizations`;
  - `--module miyano_hrm.miyano_hrm.tests.test_hr_print_formats`;
  - `--module miyano_hrm.miyano_hrm.tests.test_single_owner`.
- [ ] **Step 3: Tạo `hr_customizations.json` và `hr_customizations.py`, sửa hooks.** Docstring module nói nguồn là
  `miyano_erp/miyano_hr/setup.py` và `miyano_core` (spec mục 5.9).
- [ ] **Step 4: Gỡ ở `miyano_erp`** theo danh sách, rồi sửa `ci.yml`.
  - `grep -rn "miyano_hr\b\|miyano_hr\." $B2/apps/miyano_erp/miyano_erp` (bỏ `docs/`) chỉ còn comment lịch sử,
    nếu có.
  - Test `miyano_core/tests/test_cau_truc.py` vẫn lặp trên dữ liệu của chính nó, không phải sửa trừ khi đỏ.
- [ ] **Step 5: Chạy test, kỳ vọng PASS:**
  - ba module ở Step 2, cộng `test_disable_converted_scripts`;
  - `--app miyano_erp --module miyano_erp.miyano_core.tests.test_cau_truc`.
- [ ] **Step 6: `bench --site miyano2 migrate`:**
  - rc 0, không có `Orphaned`;
  - sau migrate 11 Custom Field cũ của `Miyano HR` và 4 Custom Field Employee mang module `Miyano HRM`;
  - không bản ghi nào bị tạo trùng: số Custom Field, Property Setter, List View Settings, Print Format không đổi
    so với trước migrate, ghi hai số.
- [ ] **Step 7: Điểm commit.** Không commit. Ghi danh sách file.

### Task 3: Workspace HR, khối HTML và report "khoản tạm ứng" sang `miyano_hrm`

**Files:**
- Create: `miyano_hrm/miyano_hrm/seed_data/hr_workspaces.json`: `{"workspaces": [...], "custom_html_blocks": [...]}`.
  Chép nguyên văn từ `miyano_erp/miyano_workspace/du_lieu/`:
  - 11 workspace: HR, Employee Lifecycle, Expense Claims, Leaves, Performance, Recruitment, Shift & Attendance,
    Payroll, Salary Payout, Tax & Benefits, Tổng quan;
  - 6 khối: Attendance, Biểu đồ chấm công của tôi, Chi phí (Tạm ứng + hoàn ứng), Chưa chấm công hôm nay + nghỉ
    hôm nay + công tác tuần + sinh nhật tháng, Phần dưới module nhân sự, Phần dưới module chi phí.
- Create: `miyano_hrm/miyano_hrm/seed_data/hr_reports.json`: danh sách một dòng "khoản tạm ứng", chép nguyên từ
  `miyano_erp/miyano_reports/du_lieu/reports.json`.
- Create: `miyano_hrm/miyano_hrm/hr_workspaces.py`, bản chép phần workspace và khối HTML của
  `miyano_erp/miyano_workspace/setup.py`.
  - Gồm: `COT_SO_SANH`, `TRUONG_CO_THE_TRONG`, dấu vân tay, bản gốc của app, ghi.
  - Bỏ thẻ số, biểu đồ, dashboard và `bo_workspace_thua`.
- Create: `miyano_hrm/miyano_hrm/hr_reports.py`, bản chép `gieo_bao_cao` của `miyano_erp/miyano_reports/setup.py`.
  Module dự phòng là `"Miyano HRM"`.
- Modify: `miyano_hrm/hooks.py`.
- Test: `miyano_hrm/miyano_hrm/tests/test_hr_workspaces.py`; sửa `test_single_owner.py`.
- `miyano_erp`:
  - bỏ 11 workspace khỏi `miyano_workspace/du_lieu/workspaces.json`;
  - bỏ 6 khối khỏi `custom_html_blocks.json`;
  - bỏ "khoản tạm ứng" khỏi `miyano_reports/du_lieu/reports.json`;
  - sửa số trong `miyano_workspace/tests/test_workspace.py` (36 thành 25 workspace, cùng số khối nếu có assert) và
    `miyano_reports/tests/test_bao_cao.py` (43 thành 42);
  - sửa docstring `miyano_workspace/setup.py`: workspace HR do `miyano_hrm` gieo.

**Interfaces:**
- Produces, ở `miyano_hrm.miyano_hrm.hr_workspaces`:
  - `load_data() -> dict`;
  - `is_pristine(name: str) -> bool`;
  - `app_original(name: str, module: str) -> dict | None`;
  - `seed() -> dict`, trả về các khoá `custom_html_blocks`, `workspaces_created`, `workspaces_replaced`. Bật
    `frappe.flags.in_migrate` trong lúc gieo, như bản gốc;
  - `after_install()`, `after_migrate()` gọi `seed()`.
- Produces, ở `miyano_hrm.miyano_hrm.hr_reports`: `seed_reports() -> list[str]`, `after_install()`,
  `after_migrate()`.
- Hooks: thêm `hr_reports` rồi `hr_workspaces` vào `after_install` và `after_migrate`, sau `hr_customizations`.
  Thứ tự này giống `miyano_erp`: báo cáo trước workspace.

- [ ] **Step 1: Viết test đỏ** `test_hr_workspaces.py`:
  - `test_data_is_the_hr_set`: tên 11 workspace, 6 khối và 1 report đúng như danh sách ở trên; module của 11
    workspace thuộc `{"HR", "Payroll"}`.
  - Chuyển các test gieo và giữ chỉnh sửa người dùng của `miyano_erp/miyano_workspace/tests/test_workspace.py`
    cho phần workspace và khối: tạo cái thiếu, thay bản còn nguyên gốc, không đụng bản đã sửa.
  - `test_workspace_links`, nối Task 17 của plan 09/12. Với 11 workspace đã gieo trên site:
    - mọi `links`, `shortcuts` loại DocType, Report, Page trỏ tới bản ghi có thật;
    - mọi `custom_block_name` có trong Custom HTML Block;
    - mọi `chart_name` có trong Dashboard Chart.

    Gom thiếu vào list rồi `assertEqual([], missing)`. Link thiếu là lỗi thật, ghi lại, không sửa dữ liệu gieo.
  - `test_blocks_used_by_erp_workspaces_are_seeded`. Năm khối mà "Home" và "Calendar" của `miyano_erp` dùng phải
    có trong dữ liệu của `miyano_hrm`:
    - Attendance;
    - Biểu đồ chấm công của tôi;
    - Chưa chấm công hôm nay + nghỉ hôm nay + công tác tuần + sinh nhật tháng;
    - Phần dưới module nhân sự;
    - Lịch tháng dạng lưới (ở `hr_customizations.json`).
  - `test_report_seeded_when_missing`: xoá report "khoản tạm ứng" bằng `frappe.db.delete` (rollback được), gọi
    `seed_reports()`. Kỳ vọng tên report có trong kết quả, `ref_doctype` là `"Employee Advance"`, và role chỉ gồm
    role có trên site.
  - Trong `test_single_owner.py`, `test_app_defines_workspaces_only_in_fixtures` đổi thành
    `test_workspaces_blocks_reports_have_one_owner`:
    - không có JSON workspace trong module của `miyano_hrm`;
    - `fixtures` không có Workspace;
    - khi có `miyano_erp`: tên workspace, khối, report của `miyano_hrm` không trùng với dữ liệu `miyano_workspace`
      và `miyano_reports`.
- [ ] **Step 2: Chạy, kỳ vọng FAIL.**
- [ ] **Step 3: Tạo data, `hr_workspaces.py`, `hr_reports.py`, sửa hooks.**
- [ ] **Step 4: Gỡ ở `miyano_erp`** theo danh sách, sửa số trong test của repo đó.
- [ ] **Step 5: Đối chiếu phần fork sửa** trong 10 workspace (inventory `docs/inventory-tach-hrms.md`, mục 5.8.1)
  với dữ liệu vừa chuyển. Ghi kết quả vào inventory. Phần fork có mà bản cloud không có thì ghi để báo người dùng;
  không sửa dữ liệu gieo.
- [ ] **Step 6: Chạy test, kỳ vọng PASS:**
  - `test_hr_workspaces`, `test_single_owner`;
  - `miyano_erp.miyano_workspace.tests.test_workspace`, `miyano_erp.miyano_reports.tests.test_bao_cao`,
    `miyano_erp.access.tests.test_ui_roles`. Không có lỗi mới so với bản nền.
- [ ] **Step 7: `bench --site miyano2 migrate`:**
  - rc 0, không có `Orphaned`;
  - `seed()` gọi ngay sau đó trả mọi danh sách rỗng, tức không tạo hay thay gì thêm;
  - "Home" và "Calendar" vẫn có đủ khối.
- [ ] **Step 8: Điểm commit.** Không commit. Ghi danh sách file.

### Task 4: Tài liệu, kiểm chứng toàn bộ, review

**Files:**
- Modify (`miyano_hrm`):
  - `CLAUDE.md`:
    - dòng "Workspace HR thuộc fixtures của luồng 04/12" đổi thành gieo bằng `hr_workspaces`;
    - dòng `$B2/apps/miyano_erp` ghi thêm lần sửa 10/12;
    - ghi `miyano_erp` không còn `Miyano HR`.
  - `docs/cho-nguoi-dung.md`:
    - thêm mục N17: đã chuyển gì, phần ở lại và lý do, đổi cơ chế workspace so với Q5, đổi module trên
      production, việc báo luồng 04/12;
    - Q-T13-2 đổi trạng thái thành giải theo (a), bước CI đã gỡ;
    - cập nhật bảng hook đôi của N15.
  - `docs/superpowers/plans/2026-12-09-tach-hrms-v15.md`: Task 16, 17, các mục "Chờ bản xuất 04/12" trỏ sang plan
    này.
  - `docs/inventory-tach-hrms.md`: điền cột đích, cách, xong của các dòng liên quan.
- `miyano_erp`: tài liệu nào còn nói module `Miyano HR`, workspace HR hay report "khoản tạm ứng" ở `miyano_erp`.
  Tìm bằng `grep -rln "Miyano HR\|miyano_hr\b\|khoản tạm ứng" docs README*`; không sửa `CLAUDE.md` của repo đó.

- [ ] **Step 1: Kiểm phần còn trỏ tới `hrms`** trong `miyano_erp`. Chạy lại quét của brainstorming: mọi tên
  DocType và Report của `hrms`/`miyano_hrm`, cùng chuỗi `hrms`. Ngoài `access/` và khối RBAC của `hooks.py`, chỉ
  được còn các chỗ "ở lại" của spec mục 5.9. Chỗ nào khác thì dừng lại báo.
- [ ] **Step 2: Sửa tài liệu** theo danh sách Files.
- [ ] **Step 3: Kiểm chứng:**
  - `bench --site miyano2 migrate`: rc 0, không có `Orphaned`, không có cảnh báo bản vá lõi;
  - `bench build --app miyano_hrm` và `bench build --app miyano_erp`: rc 0;
  - `bench --site miyano2 run-tests --app miyano_hrm`: so tập test lỗi với `base_hrm.log`, không có tên mới;
  - 7 module `miyano_erp` của bản nền, trừ ba module `miyano_hr` đã xoá: không có lỗi mới;
  - `pre-commit run --all-files` trong `apps/miyano_hrm`; `ruff` trên các file `.py` đã sửa của `miyano_erp`;
  - `apps/hrms` sạch, đúng `v15.64.12`;
  - `git status` của cả hai repo khớp danh sách file trong các report.
- [ ] **Step 4: Review toàn bộ thay đổi** của cả hai repo bằng superpowers:requesting-code-review. Sửa phát hiện
  quan trọng, chạy lại Step 3.
- [ ] **Step 5: Điểm commit.** Không commit. Báo người dùng danh sách file của từng repo và đề xuất message commit
  theo luật `CLAUDE.md`, mỗi repo một commit.

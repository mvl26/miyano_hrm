# Kiểm kê fork `hrms` `0c2e5de` so với bản gốc (Task 3)

> **Phần sinh tự động** (mục 1 tới 4): chạy lại bằng
> `python3 scripts/inventory_fork.py --ref $REF --base v15.51.0 --fork 0c2e5de --out docs/inventory-tach-hrms.md`
> (`$REF` = `/home/miyano/frappe-ref/hrms`, bản upstream so trùng: `v15.64.12`). Không sửa tay mục
> 1-4 ngoài ba cột `đích`, `cách`, `xong`: script giữ ba cột này khi chạy lại (khoá theo đường dẫn,
> hoặc theo hàm ở mục 4). Muốn đổi task của một file thì sửa `TASK_RULES` / `GAN_TAY` trong script.
> **Phần viết tay** (mục 5 trở đi, sau dấu `viet-tay`): script chép nguyên khi chạy lại.

## 1. Tổng số

So `0c2e5de` với `v15.51.0`, bỏ `node_modules/`, `frappe-ui/`, `.github/`.

| hạng mục | số file |
|---|---|
| A (thêm) | 274 |
| M (sửa) có trong diff | 537 |
| M chỉ khác dòng copyright/license/dòng trắng, **bỏ** | 403 |
| M sửa thật (vào bảng) | 134, trong đó 36 file nhị phân (ảnh) |
| D (xoá) | 16 |
| R (đổi tên) | 2 |
| Dòng trong bảng mục 2 | 426 |
| Dòng còn `?` | 0 |

Số dòng theo task: 2: 3, 5: 20, 5-17: 1, 6: 28, 6,11: 1, 6,7: 1, 7: 29, 7,11: 1, 8: 19, 8,13: 1, 9: 20, 10: 13, 11: 16, 12: 19, 13: 49, 14: 21, 15: 29, 17: 23, 18: 56, 19: 1, 21: 75.

**Cách đếm.**

- `số dòng đổi thật` = số dòng `+`/`-` của `git diff -U0`, trừ dòng trắng và dòng comment (`#`, `//`,
  `/*`, `*`, `<!--`) có chữ `copyright` hoặc `license`. File `.md` chỉ trừ dòng trắng. File nhị phân
  ghi `nhị phân`. File A/D đếm dòng của cả file; R100 là `0`.
- File M mà số dòng đổi thật bằng 0 là nhiễu copyright, không vào bảng.
- `task`: theo tiền tố đường dẫn lấy từ danh sách **Nguồn** của Task 5-18 trong plan (`TASK_RULES`);
  file không có trong danh sách nào được gán tay ở Step 4 (`GAN_TAY`, lý do ở comment). JSON của
  DocType chuẩn bị sửa thuộc Task 5. Nhiều task cùng sửa một file thì ghi `6,7`. `hooks.py` ghi `5-17`:
  mỗi task chuyển phần hook của mình.
- `đích`, `cách`, `xong`: task sau điền. Task 21 kiểm `grep -c '| *|'` bằng 0.

## 2. Bảng file

<!-- bang:files -->
| trạng thái (A/M/D/R) | đường dẫn | số dòng đổi thật | task | đích | cách | xong |
|---|---|---|---|---|---|---|
| A | `.claude/settings.json` | 20 | 21 | — | bỏ: cấu hình công cụ Claude Code của fork; repo này có `CLAUDE.md` và cấu hình riêng; fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `.claude/skills/code_structure/SKILL.md` | 75 | 21 | — | bỏ: skill hướng dẫn chỗ đặt file của fork; luật chỗ đặt file của repo này ở `CLAUDE.md`; fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| M | `.pre-commit-config.yaml` | 11 | 15 | — | bỏ, theo upstream: hook `file-placement` là công cụ dev của fork (`scripts/check_file_placement.py`, Task 21); `miyano_hrm` có cấu hình pre-commit riêng, không phải hành vi người dùng | 10/12/2026 |
| A | `CLAUDE.md` | 94 | 21 | — | bỏ: `CLAUDE.md` của fork; repo này có `CLAUDE.md` riêng; fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| D | `CODE_OF_CONDUCT.md` | 28 | 15 | — | bỏ, theo upstream: fork xoá file cộng đồng của Frappe; `miyano_hrm` không mang theo | 10/12/2026 |
| M | `README.md` | 56 | 15 | — | bỏ, theo upstream: README của fork thay README Frappe HR (nhãn hiệu); README của `miyano_hrm` đã có riêng | 10/12/2026 |
| M | `commitlint.config.js` | 2 | 15 | — | bỏ, theo upstream: fork thêm kiểu commit `i18n`; luật commit của repo này là `CLAUDE.md` (Conventional Commits, scope `(hr)`) | 10/12/2026 |
| A | `docs/Bang_Cham_Cong_06-2026_final.xlsx` | nhị phân | 21 | — | bỏ: file mẫu/dữ liệu tính công-lương của fork, không chép dữ liệu nghiệp vụ vào repo này; quy tắc tính ở miyano_payroll (Task 13) | 10/12/2026 |
| A | `docs/Cong_thuc_tinh_luong_MVL.md` | 283 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_payroll (Task 13) | 10/12/2026 |
| A | `docs/MVL_05.25_bang_luong.xlsx` | nhị phân | 21 | — | bỏ: file mẫu/dữ liệu tính công-lương của fork, không chép dữ liệu nghiệp vụ vào repo này; quy tắc tính ở miyano_payroll (Task 13) | 10/12/2026 |
| A | `docs/SPEC.md` | 98 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang `miyano_timekeeping/skip_attendance_diag.py` (chẩn đoán `skip_auto_attendance`, Task 8) | 10/12/2026 |
| A | `docs/Salary_template_clean.xlsx` | nhị phân | 21 | — | bỏ: file mẫu/dữ liệu tính công-lương của fork, không chép dữ liệu nghiệp vụ vào repo này; quy tắc tính ở miyano_payroll (Task 13) | 10/12/2026 |
| A | `docs/audit-roadmap-2026-07-16.md` | 126 | 21 | — | bỏ: báo cáo rà soát của fork; fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/audit-timekeeping-leave-2026-09-23.md` | 523 | 21 | — | bỏ: báo cáo rà soát của fork; fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/audit-work-schedule-integration-2026-08-30.md` | 137 | 21 | — | bỏ: báo cáo rà soát của fork; fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/bao-cao-data-test-an-trua.md` | 154 | 21 | — | bỏ: báo cáo dữ liệu test của fork; fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| R | `hrms.png` → `docs/hrms.png` | 0 | 17 | không chuyển | bỏ: ảnh README/logo của fork; bỏ, theo Q1(a): dùng giao diện PWA và branding upstream (Task 18 gom danh sách thay đổi người dùng thấy) | 10/12/2026 |
| A | `docs/huong-dan-test-demo-bang-luong.md` | 85 | 21 | — | bỏ: hướng dẫn test demo của fork; fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/nghiem-thu-bang-luong-xlsx.md` | 183 | 21 | — | bỏ: biên bản nghiệm thu của fork; fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/spec/attendance-code-as-anchor.md` | 223 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping (Task 6-11): mã công, cầu nối Attendance | 10/12/2026 |
| A | `docs/spec/attendance-code-timekeeping.md` | 176 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping (Task 6-11): Attendance Code, `attendance_code_sync` | 10/12/2026 |
| A | `docs/spec/attendance-exempt-employees.md` | 268 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping (Task 6-11): `attendance_exempt.py` | 10/12/2026 |
| A | `docs/spec/attendance-report-employee-selection.md` | 99 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping (Task 6-11): báo cáo Monthly Attendance Report, `employee_picker.js` | 10/12/2026 |
| A | `docs/spec/attendance-request-vs-leave.md` | 137 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping (Task 6-11): `attendance_request_miyano.py`, `leave_attendance_code.py` | 10/12/2026 |
| A | `docs/spec/attendance-sheet-color-coding.md` | 80 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping (Task 6-11): `attendance_legend.py`, báo cáo chấm công tháng | 10/12/2026 |
| A | `docs/spec/attendance-xlsx-export.md` | 191 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping (Task 6-11): `attendance_xlsx.py` | 10/12/2026 |
| A | `docs/spec/auto-morning-afternoon-attendance.md` | 168 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping (Task 6-11): chấm công tự động theo buổi | 10/12/2026 |
| A | `docs/spec/bang-cong-thang-doctype.md` | 147 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping (Task 6-11): DocType Monthly Attendance Sheet | 10/12/2026 |
| A | `docs/spec/business-trip-workflow.md` | 143 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_business_trip (Task 12): DocType Business Trip | 10/12/2026 |
| A | `docs/spec/employee-vn-identity-fields.md` | 41 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_hrm (Task 5-6): Custom Field Employee ở fixtures fork | 10/12/2026 |
| A | `docs/spec/employee-working-hours-report.md` | 99 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping: báo cáo `employee_working_hours` (Task 14) | 10/12/2026 |
| A | `docs/spec/flex-shift-and-timekeeping-pipeline.md` | 308 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping (Task 6-11): ca linh hoạt, `work_credit.py`, Shift Type | 10/12/2026 |
| A | `docs/spec/geofence-map-and-default-setup.md` | 122 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping (Task 6-11): `geofence.py`, Shift Location; mặc định ở miyano_hrm (Task 5-6) | 10/12/2026 |
| A | `docs/spec/leave-entitlement-vn.md` | 120 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping (Task 6-11): `setup_vn_leave.py` | 10/12/2026 |
| A | `docs/spec/leave-single-pool-vn.md` | 104 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping (Task 6-11): `setup_vn_leave.py`, `leave_attendance_code.py` | 10/12/2026 |
| A | `docs/spec/leave-type-attendance-code-sync.md` | 53 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping (Task 6-11): `leave_type_code.py`, `leave_attendance_code.py` | 10/12/2026 |
| A | `docs/spec/lunch-days-attendance.md` | 138 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_payroll (Task 13): `lunch.py`; và miyano_timekeeping (Task 6-11) | 10/12/2026 |
| A | `docs/spec/overtime-registration.md` | 87 | 21 | — | bỏ: spec giờ làm thêm (OT) chưa có code nào trong fork `0c2e5de` (phạm vi mỏng, còn điểm treo chờ HR), nên không có gì để chuyển; fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/spec/probation-split-payslips.md` | 153 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_payroll (Task 13): `probation_split.py` | 10/12/2026 |
| A | `docs/spec/salary-register-xlsx-export.md` | 142 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_payroll (Task 13): báo cáo `mvl_salary_register`, `salary_xlsx.py` | 10/12/2026 |
| A | `docs/spec/vn-holiday-and-symbol-standardization.md` | 198 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping (Task 6-11): `setup_vn_holiday.py`, `vn_day_classifier.py` | 10/12/2026 |
| A | `docs/spec/vn-payroll-mvl.md` | 147 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_payroll (Task 13) | 10/12/2026 |
| A | `docs/spec/work-calendar-single-source.md` | 224 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping (Task 6-11): Work Calendar Settings, Work Calendar Day, `work_calendar_api.py` | 10/12/2026 |
| A | `docs/spec/work-schedule-and-holiday-separation.md` | 402 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping (Task 6-11): `work_schedule.py`, lịch tuần tách khỏi Holiday List | 10/12/2026 |
| A | `docs/spec/work-schedule-integration-hardening.md` | 179 | 21 | — | tham chiếu: tài liệu thiết kế của fork, fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này; hành vi đã chuyển sang miyano_timekeeping (Task 6-11): `work_schedule.py`, `work_calendar_api.py` | 10/12/2026 |
| A | `docs/superpowers/plans/2026-06-30-attendance-working-hours-dashboard.md` | 819 | 21 | — | bỏ: spec/plan của fork cho việc đã xong ở fork (rebrand, dashboard giờ làm); việc chuyển sang đây theo spec/plan của repo này; fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/superpowers/plans/2026-07-31-miyano-rebrand-delicense.md` | 662 | 21 | — | bỏ: spec/plan của fork cho việc đã xong ở fork (rebrand, dashboard giờ làm); việc chuyển sang đây theo spec/plan của repo này; fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/superpowers/specs/2026-06-30-attendance-working-hours-dashboard-design.md` | 99 | 21 | — | bỏ: spec/plan của fork cho việc đã xong ở fork (rebrand, dashboard giờ làm); việc chuyển sang đây theo spec/plan của repo này; fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/superpowers/specs/2026-07-31-miyano-rebrand-delicense-design.md` | 93 | 21 | — | bỏ: spec/plan của fork cho việc đã xong ở fork (rebrand, dashboard giờ làm); việc chuyển sang đây theo spec/plan của repo này; fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-attendance-code-as-anchor.md` | 1051 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-attendance-code-timekeeping.md` | 93 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-attendance-exempt-preview.md` | 434 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-attendance-exempt.md` | 1207 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-attendance-report-employee-selection.md` | 37 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-attendance-request.md` | 57 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-attendance-sheet-color-coding.md` | 87 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-auto-morning-afternoon.md` | 488 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-bang-cong-thang.md` | 20 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-cong-tac.md` | 20 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-employee-working-hours-report.md` | 79 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-english-naming-standardization.md` | 199 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-flex-shift-and-timekeeping-pipeline.md` | 229 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-geofence-and-defaults.md` | 73 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-leave-entitlement-and-identity.md` | 69 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-leave-single-pool.md` | 216 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-lunch-auto-and-override.md` | 84 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-lunch-days-attendance.md` | 33 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-miyano-payslip-types-todo.md` | 28 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-miyano-payslip-types.md` | 243 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-probation-split-payslips.md` | 140 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-prod-deploy.md` | 102 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-vn-holiday-and-symbol.md` | 508 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-vn-payroll-mvl.md` | 437 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-work-calendar-single-source.md` | 284 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-work-schedule-and-holiday-separation.md` | 899 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan-work-schedule-integration-hardening.md` | 318 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/tasks/plan.md` | 29 | 21 | — | bỏ: kế hoạch triển khai của fork (đã làm xong ở fork); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `docs/vi_backup.csv` | 846 | 21 | không chuyển | bỏ (Task 17): bản sao lưu của `vi.csv` cũ, không có ai đọc | 10/12/2026 |
| R | `frontend/.eslintrc.js` → `frontend/.eslintrc.cjs` | 0 | 18 | không chuyển | bỏ, theo Q1(a): cấu hình build của frontend fork (tên PWA, host dev, phụ thuộc); dùng bản gốc | 10/12/2026 |
| M | `frontend/index.html` | 4 | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `frontend/package.json` | 2 | 18 | không chuyển | bỏ, theo Q1(a): cấu hình build của frontend fork (tên PWA, host dev, phụ thuộc); dùng bản gốc | 10/12/2026 |
| M | `frontend/public/favicon.png` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| A | `frontend/public/logo-miyano.png` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `frontend/src/components/AttendanceRequestItem.vue` | 2 | 18 | không chuyển | bỏ, theo Q1(a): danh sách hiện lý do tiếng Anh, không dịch (N13) | 10/12/2026 |
| M | `frontend/src/components/BaseLayout.vue` | 2 | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `frontend/src/components/InstallPrompt.vue` | 4 | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| D | `frontend/src/components/icons/FrappeHRLogo.vue` | 29 | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| D | `frontend/src/components/icons/FrappeHRLogoType.vue` | 49 | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| A | `frontend/src/components/icons/MiyanoLogo.vue` | 8 | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `frontend/src/router/attendance.js` | 3 | 18 | không chuyển | bỏ, theo Q1(a): fork chỉ thêm comment, route đã có trong PWA gốc 15.64 (N13) | 10/12/2026 |
| M | `frontend/src/views/Login.vue` | 10 | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `frontend/src/views/attendance/AttendanceRequestForm.vue` | 62 | 18 | không chuyển | bỏ, theo Q1(a): PWA gốc không tự ẩn/hiện ô nửa ngày, buổi, ăn trưa; luật nằm ở server: nửa ngày một ngày (`MiyanoAttendanceRequest.validate_half_day`), buổi Sáng/Chiều (mặc định Sáng, Q-T18-1), trả lời ăn trưa (`require_lunch_answer`); test `tests/test_pwa_server_rules.py`, `miyano_timekeeping/tests/test_attendance_request_miyano.py::TestHalfDayIsOneDayOnly`, `::TestLunchAnswerOnRequest`, `test_leave_attendance_code.py::test_half_day_requires_period`; mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `frontend/src/views/leave/Form.vue` | 38 | 18 | không chuyển | bỏ, theo Q1(a): ẩn mã công/lý do nghỉ do Custom Field `hidden=1`; buổi nghỉ nửa ngày bắt buộc ở server (`validate_half_day_period`); test `tests/test_pwa_server_rules.py`, `miyano_timekeeping/tests/test_attendance_request_miyano.py::TestHalfDayIsOneDayOnly`, `::TestLunchAnswerOnRequest`, `test_leave_attendance_code.py::test_half_day_requires_period`; mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `frontend/vite.config.js` | 7 | 18 | không chuyển | bỏ, theo Q1(a): cấu hình build của frontend fork (tên PWA, host dev, phụ thuộc); dùng bản gốc | 10/12/2026 |
| M | `frontend/yarn.lock` | 20 | 18 | không chuyển | bỏ, theo Q1(a): cấu hình build của frontend fork (tên PWA, host dev, phụ thuộc); dùng bản gốc | 10/12/2026 |
| M | `hrms/api/__init__.py` | 24 | 6 | `miyano_hrm/core_patches.py`, `miyano_hrm/miyano_timekeeping/work_calendar_api.py` | `get_holidays_for_calendar`: CorePatch `api_get_holidays_for_calendar` (gọi trong Python từ `get_attendance_calendar_events`); `get_holidays_for_employee`: `override_whitelisted_methods` (chỉ PWA gọi qua HTTP), chép thân 15.64 kể cả kiểm quyền. `get_attendance_for_calendar`: fork không sửa. Bỏ import `get_holiday_list_for_employee` của fork: không chuyển (chỉ dọn code chết) | 09/12/2026 |
| A | `hrms/attendance_payroll_consistency.py` | 68 | 13 | `miyano_hrm/miyano_payroll/attendance_payroll_consistency.py` | chép, chỉ đổi đường dẫn import (AST trùng fork sau khi đổi); lệnh `bench execute ...attendance_payroll_consistency.scan` ghi ở README; test `tests/test_half_day_leave_other_half.test_consistency_scan_flags_the_broken_day_and_clears_after_the_fix` | 09/12/2026 |
| M | `hrms/controllers/employee_boarding_controller.py` | 24 | 15 | `miyano_hrm/overrides/employee_boarding.py` (`MiyanoEmployeeOnboarding`, `MiyanoEmployeeSeparation`) | chuyển. Mixin chung hai lớp con, gắn `override_doctype_class`: `update_if_holiday` hỏi lịch tuần (`work_schedule.is_working_day`) thay vì Holiday List; `create_task_and_notify_user` lấy tên hoạt động làm mô tả khi bỏ trống (`Task.description` bắt buộc). Bỏ dòng copyright. Mã băm hàm gốc ghim; test `tests/test_employee_boarding_override.py` | 10/12/2026 |
| A | `hrms/db_utils.py` | 15 | 5 | `miyano_hrm/miyano_hrm/db_utils.py` | chép nguyên; import mới `miyano_hrm.miyano_hrm.db_utils`; test `miyano_hrm/miyano_hrm/tests/test_db_utils.py` | 09/12/2026 |
| A | `hrms/fixtures/custom_field.json` | 1712 | 5 | `miyano_hrm/fixtures/custom_field.json` | fixtures, cùng tên bản ghi; 30/30 trường chuyển nguyên văn (Task 5: 19; Task 7: 8 trường Attendance, `Leave Type-custom_attendance_code`, `Leave Application-custom_attendance_code`, chỉ bỏ phần micro giây `.000000` của `modified` như Task 5); Task 12: `Expense Claim-custom_business_trip` (giữ cả phần micro giây của `modified`, `.794902`) | 09/12/2026 |
| A | `hrms/fixtures/property_setter.json` | 17 | 5 | `miyano_hrm/fixtures/property_setter.json` | fixtures, chép nguyên văn; bộ lọc hooks đổi từ `doc_type`+`field_name` sang `name in` (mục 7.1) | 09/12/2026 |
| M | `hrms/hooks.py` | 303 | 5-17 | `miyano_hrm/hooks.py` | mỗi task chuyển phần hook của mình. Task 5: `fixtures` (`_FORK_FIXTURES`), `after_install` + `after_migrate` → `ensure_defaults`, `override_doctype_dashboards` Travel Request. Task 6: `override_whitelisted_methods` (`hrms.api.get_holidays_for_employee`, `attendance.get_unmarked_days`). Task 7: `override_doctype_class` Attendance → `MiyanoAttendance`, `doc_events` Leave Type `on_update` (`leave_type_code`), `doctype_js` Leave Type. Task 8: `override_doctype_class` Shift Type, Employee Checkin, Shift Location; `doctype_js` Employee Checkin, Shift Location; `scheduler_events` `hourly_long` `process_exempt_employees`. Task 9: `jinja.methods` (`attendance_cell_style`, `attendance_state_styles` của báo cáo chấm công tháng), `app_include_js` (`/assets/miyano_hrm/js/monthly_attendance_sheet.js`, bộ lọc giờ làm của report chuẩn). Task 10: `doc_events` khoá kỳ của fork (Attendance `before_insert`/`on_update_after_submit`/`before_cancel`, Attendance Request `before_submit`, Leave Application `before_submit`/`before_cancel`) → `miyano_timekeeping.period_lock`. Task 11: `override_doctype_class` Attendance Request → `MiyanoAttendanceRequest`, Leave Application → `MiyanoLeaveApplication`; `doc_events` Attendance Request (`before_insert`, `validate` ×2, `after_insert`, `before_submit` [`guard_submit`, `guard_attendance_request`], `on_submit`, `before_cancel` → `attendance_request_miyano`) và Leave Application (`before_validate` ×2, `on_submit` → `leave_attendance_code`), gộp vào khoá có sẵn; `doctype_js` Attendance Request. Task 12: `doc_events` Expense Claim `after_insert` → `link_claim_to_trip` (khoá mới, DocType chưa có khoá). Task 13: `override_doctype_class` Salary Slip → `MiyanoSalarySlip`, Payroll Entry → `MiyanoPayrollEntry`, Payroll Settings → `MiyanoPayrollSettings`; `doc_events` Salary Slip (khoá mới: `before_validate` `probation_split.before_validate`; `validate` theo đúng thứ tự fork `check_official_before_confirmation`, `set_working_days`, `sheet_gate.gate`, `apply_mvl`); `after_install` + `after_migrate` thêm `setup_mvl.ensure_mvl_defaults` (`after_install` đồng bộ fixtures của app trước, `sync_own_fixtures`); `override_whitelisted_methods` `salary_slip.enqueue_email_salary_slips`; `fixtures` thêm 3 Custom Field Payroll Settings | Task 5-13: 09/12/2026; Task 15: `override_doctype_class` Employee Onboarding → `MiyanoEmployeeOnboarding`, Employee Separation → `MiyanoEmployeeSeparation`; Task 14: 10/12/2026; Task 16 phần code: 10/12/2026 (`doc_events` Employment Contract, `scheduler_events` HĐLĐ, `override_whitelisted_methods` `mg_lich_thang`, `doctype_js`/`doctype_list_js`); còn Task 16 phần cấu hình và Task 17 workspace: chờ bản xuất 04/12 |
| A | `hrms/hr/attendance_category.py` | 30 | 7 | `miyano_hrm/miyano_timekeeping/attendance_category.py` | chép nguyên (docstring đổi đường dẫn test) | 09/12/2026 |
| A | `hrms/hr/attendance_code_sync.py` | 174 | 7 | `miyano_hrm/miyano_timekeeping/attendance_code_sync.py` | chép, đổi import; `_pick_reverse_code` từ `miyano_hrm/overrides/attendance.py`, `paid_credit` từ `work_credit.py`. Import tại chỗ tới module của task sau, đúng đường dẫn đích: `attendance_review` (T9, đã có), `period_lock` (T10), `attendance_request_miyano` (T11), `miyano_payroll/lunch.py` (chuyển sớm ở T9); `preview_sync` chạy được từ T9, `apply_sync` từ T10, ngày có Yêu cầu chấm công (`request_code`) từ T11. Đường dẫn whitelisted đổi: JS báo cáo (T9) gọi `miyano_hrm.miyano_timekeeping.attendance_code_sync.*` | 09/12/2026 |
| A | `hrms/hr/attendance_exempt.py` | 329 | 8 | `miyano_hrm/miyano_timekeeping/attendance_exempt.py` | chép, đổi import; job `hourly_long` `process_exempt_employees` khai trong `miyano_hrm/hooks.py` (thứ tự với job chấm công của hrms không được Frappe bảo đảm, kể cả ở fork: kết quả không phụ thuộc thứ tự, test `TestJobOrder`). Khoá kỳ trong `plan_day` (lý do `locked`) điền ở Task 10 như fork. Task 11: `plan_day` hỏi `approved_request_for` (lý do `request`), `ensure_full_day` gọi `reapply_attendance_request` trước `create_full_day`, import tại chỗ như fork | 09/12/2026 |
| A | `hrms/hr/attendance_legend.py` | 91 | 7 | `miyano_hrm/miyano_timekeeping/attendance_legend.py` | chép, đổi import; `legend_styles`/`legend_html` import báo cáo `monthly_attendance_report` ở đích Task 9 (`miyano_timekeeping/report/...`), nơi gọi cũng ở Task 9 | 09/12/2026 |
| A | `hrms/hr/attendance_review.py` | 297 | 9 | `miyano_hrm/miyano_timekeeping/attendance_review.py` | chép, đổi import; AST trùng fork (lời gọi khoá kỳ `period_lock.guard_period_not_locked` trong `apply_correction` điền ở Task 10); cờ ăn trưa gọi `miyano_payroll/lunch.py` (chuyển sớm). Tên `require_timekeeping_role`, `payroll_snapshot`, `apply_attendance_code_bridge` giữ nguyên (bộ đồng bộ mã công Task 7 dùng) | 09/12/2026 |
| A | `hrms/hr/attendance_xlsx.py` | 273 | 9 | `miyano_hrm/miyano_timekeeping/attendance_xlsx.py` | chép, đổi import (AST trùng fork); JS báo cáo gọi `miyano_hrm.miyano_timekeeping.attendance_xlsx.download` | 09/12/2026 |
| A | `hrms/hr/dashboard_chart/working_hours_by_department/working_hours_by_department.json` | 21 | 14 | `miyano_hrm/miyano_timekeeping/dashboard_chart/working_hours_by_department/working_hours_by_department.json` | chép, `module` HR → `Miyano Timekeeping`; Frappe đồng bộ bằng `sync_dashboards` (thư mục `dashboard_chart` của module) | 09/12/2026 |
| A | `hrms/hr/dashboard_chart/working_hours_by_week/working_hours_by_week.json` | 21 | 14 | `miyano_hrm/miyano_timekeeping/dashboard_chart/working_hours_by_week/working_hours_by_week.json` | chép, `module` HR → `Miyano Timekeeping`; Frappe đồng bộ bằng `sync_dashboards` (thư mục `dashboard_chart` của module) | 09/12/2026 |
| A | `hrms/hr/dashboard_chart_source/working_hours_by_department/__init__.py` | 0 | 14 | `miyano_hrm/miyano_timekeeping/dashboard_chart_source/working_hours_by_department/__init__.py` | chép | 09/12/2026 |
| A | `hrms/hr/dashboard_chart_source/working_hours_by_department/working_hours_by_department.js` | 39 | 14 | `miyano_hrm/miyano_timekeeping/dashboard_chart_source/working_hours_by_department/working_hours_by_department.js` | chép; `method` trỏ `miyano_hrm.miyano_timekeeping.dashboard_chart_source...` | 09/12/2026 |
| A | `hrms/hr/dashboard_chart_source/working_hours_by_department/working_hours_by_department.json` | 13 | 14 | `miyano_hrm/miyano_timekeeping/dashboard_chart_source/working_hours_by_department/working_hours_by_department.json` | chép, `module` → `Miyano Timekeeping`; đồng bộ bởi `sync_all` (thư mục `dashboard_chart_source`) | 09/12/2026 |
| A | `hrms/hr/dashboard_chart_source/working_hours_by_department/working_hours_by_department.py` | 24 | 14 | `miyano_hrm/miyano_timekeeping/dashboard_chart_source/working_hours_by_department/working_hours_by_department.py` | chép, import `working_hours` từ `miyano_hrm` | 09/12/2026 |
| A | `hrms/hr/dashboard_chart_source/working_hours_by_week/__init__.py` | 0 | 14 | `miyano_hrm/miyano_timekeeping/dashboard_chart_source/working_hours_by_week/__init__.py` | chép | 09/12/2026 |
| A | `hrms/hr/dashboard_chart_source/working_hours_by_week/working_hours_by_week.js` | 39 | 14 | `miyano_hrm/miyano_timekeeping/dashboard_chart_source/working_hours_by_week/working_hours_by_week.js` | chép; `method` trỏ `miyano_hrm.miyano_timekeeping.dashboard_chart_source...` | 09/12/2026 |
| A | `hrms/hr/dashboard_chart_source/working_hours_by_week/working_hours_by_week.json` | 13 | 14 | `miyano_hrm/miyano_timekeeping/dashboard_chart_source/working_hours_by_week/working_hours_by_week.json` | chép, `module` → `Miyano Timekeeping`; đồng bộ bởi `sync_all` (thư mục `dashboard_chart_source`) | 09/12/2026 |
| A | `hrms/hr/dashboard_chart_source/working_hours_by_week/working_hours_by_week.py` | 24 | 14 | `miyano_hrm/miyano_timekeeping/dashboard_chart_source/working_hours_by_week/working_hours_by_week.py` | chép, import `working_hours` từ `miyano_hrm` | 09/12/2026 |
| M | `hrms/hr/doctype/attendance/attendance.json` | 11 | 5 | không chuyển | `status.search_index` bỏ: chỉ là chỉ mục DB, không đổi hành vi người dùng thấy; `half_day_status.depends_on` tương đương bản gốc (mục 7.3) | 09/12/2026 |
| M | `hrms/hr/doctype/attendance/attendance.py` | 456 | 6,7 | Task 6: `miyano_hrm/core_patches.py`, `miyano_hrm/miyano_timekeeping/work_calendar_api.py`; Task 7: `miyano_hrm/overrides/attendance.py` | Task 6: `add_holidays` CorePatch `attendance_add_holidays`; `get_unmarked_days` `override_whitelisted_methods` (chỉ `attendance_list.js` gọi qua HTTP), chép thân 15.64 kể cả kiểm quyền. Task 7: lớp con `MiyanoAttendance(Attendance)` qua `override_doctype_class` (15.64 không đổi phương thức nào của lớp): `before_validate` mới; `validate`, `on_cancel`, `after_delete` gọi `super()` rồi nối các bước fork chèn ở cuối; helper chép nguyên, ba helper `_…` đổi tên (CLAUDE.md); `CANONICAL_REVERSE_CODE`, `_pick_reverse_code` cùng file; mã băm phương thức gốc ghim ở `test_attendance_override`. Task 8: nhánh miễn chấm công trong `apply_vn_half_day_classifier` (sau `working_hours`, `is_exempt_working_day` → `EXEMPT_CODE`, như fork). Task 13: `set_lunch_flag` (gọi trong `before_validate` ngay sau cầu nối, trước khi chụp `flags`, như fork) và `before_update_after_submit` (mới, gốc không có: ghim ở `UPSTREAM_ABSENT`); đọc `miyano_payroll/lunch.py`; test `test_lunch_flag` (`TestLunchFlagOnSave`, `TestLunchOverrideAfterSubmit`, `TestSheetLunch`…) | Task 6, 7, 8, 13: 09/12/2026 |
| A | `hrms/hr/doctype/attendance/test_attendance_code_bridge.py` | 312 | 7 | `miyano_hrm/miyano_timekeeping/tests/test_attendance_code_bridge.py` | chép; nhân viên test tự dựng thay cho nhân viên có sẵn của site; `test_it_matches_the_sheet_total_for_the_same_day` (cần `get_sheet_rows`) chuyển ở Task 9, dựng lịch tuần mặc định trong savepoint | 09/12/2026 |
| A | `hrms/hr/doctype/attendance/test_code_resync_on_leave_record.py` | 320 | 7 | `miyano_hrm/miyano_timekeeping/tests/test_code_resync_on_leave_record.py` | chép; `setUp` khai lịch tuần T2-T6 (`set_company_weekdays`); `TestPayrollUnmovedByCodeResync` (phiếu lương MVL) thêm ở Task 13 | 09/12/2026 |
| A | `hrms/hr/doctype/attendance/test_lunch_flag.py` | 570 | 7 | `miyano_hrm/miyano_timekeeping/tests/test_lunch_flag.py` | Task 7: `TestLunchFlagFixture` (fixtures). Task 9, cùng `lunch.py` chuyển sớm: `TestLunchRule`, `TestLunchFlagForAttendance`, `TestShiftLunchWindow`, `TestWFHCodeOnSheet`, `TestRecomputeRespectsOverride`, `TestLunchPayrollInvariance` (2/3), `TestLunchRecompute` (2/4). Còn: cờ đặt khi lưu (`set_lunch_flag`: `TestLunchReport`, `TestLunchFlagOnSave`, `TestLunchDoesNotMovePayrollDays`, `test_period_source_matches_old_before_migrate`, `test_lunch_days_map_matches_per_employee`) Task 13; Task 10: `test_recompute_noop_before_migrate`. `TestSheetLunch` → Task 13 (Bảng Công Tháng đếm `custom_lunch`; chưa có `set_lunch_flag` thì `0 != 2`, đo ở Task 10). Task 13: phần còn lại, cộng `TestLunchOverrideAfterSubmit` (inventory chưa giao task nào; cần `before_update_after_submit`); đủ 43/43 test của fork | 09/12/2026 |
| A | `hrms/hr/doctype/attendance/test_vn_day_classifier.py` | 104 | 7 | `miyano_hrm/miyano_timekeeping/tests/test_vn_day_classifier.py` | chép, đổi import | 09/12/2026 |
| A | `hrms/hr/doctype/attendance/test_vn_half_day_classifier.py` | 253 | 7 | `miyano_hrm/miyano_timekeeping/tests/test_vn_half_day_classifier.py` | chép; `setUp` khai lịch tuần T2-T6 (chốt chặn ngày nghỉ hỏi `work_schedule`) | 09/12/2026 |
| A | `hrms/hr/doctype/attendance/vn_day_classifier.py` | 131 | 7 | `miyano_hrm/miyano_timekeeping/vn_day_classifier.py` | chép nguyên, đúng đường dẫn `work_schedule` đã import (Task 6) | 09/12/2026 |
| A | `hrms/hr/doctype/attendance_code/__init__.py` | 0 | 7 | `miyano_hrm/miyano_timekeeping/doctype/attendance_code/` | DocType mới, module `Miyano Timekeeping` | 09/12/2026 |
| A | `hrms/hr/doctype/attendance_code/attendance_code.js` | 4 | 7 | `miyano_hrm/miyano_timekeeping/doctype/attendance_code/` | chép nguyên | 09/12/2026 |
| A | `hrms/hr/doctype/attendance_code/attendance_code.json` | 135 | 7 | `miyano_hrm/miyano_timekeeping/doctype/attendance_code/` | `module` HR → Miyano Timekeeping, còn lại nguyên văn | 09/12/2026 |
| A | `hrms/hr/doctype/attendance_code/attendance_code.py` | 40 | 7 | `miyano_hrm/miyano_timekeeping/doctype/attendance_code/` | chép nguyên (docstring) | 09/12/2026 |
| A | `hrms/hr/doctype/attendance_code/test_attendance_code.py` | 91 | 7 | `miyano_hrm/miyano_timekeeping/doctype/attendance_code/` | chép; thêm `test_ignore = ["Leave Type"]` (test tự dựng dữ liệu, không để runner dựng và commit chuỗi bản ghi `_Test` của Leave Type) | 09/12/2026 |
| A | `hrms/hr/doctype/attendance_code/test_attendance_code_fixtures.py` | 112 | 7 | `miyano_hrm/miyano_timekeeping/doctype/attendance_code/` | chép; `seed_records` từ `miyano_hrm.miyano_hrm.setup_vn_defaults` | 09/12/2026 |
| A | `hrms/hr/doctype/attendance_correction_log/__init__.py` | 0 | 7 | `miyano_hrm/miyano_timekeeping/doctype/attendance_correction_log/` | DocType mới, module `Miyano Timekeeping` | 09/12/2026 |
| A | `hrms/hr/doctype/attendance_correction_log/attendance_correction_log.json` | 196 | 7 | `miyano_hrm/miyano_timekeeping/doctype/attendance_correction_log/` | `module` HR → Miyano Timekeeping, còn lại nguyên văn | 09/12/2026 |
| A | `hrms/hr/doctype/attendance_correction_log/attendance_correction_log.py` | 41 | 7 | `miyano_hrm/miyano_timekeeping/doctype/attendance_correction_log/` | chép nguyên (docstring) | 09/12/2026 |
| A | `hrms/hr/doctype/attendance_correction_log/test_attendance_correction_log.py` | 65 | 7 | `miyano_hrm/miyano_timekeeping/doctype/attendance_correction_log/` | chép; thêm `test_ignore = ["Attendance", "Employee", "User"]` (chuỗi bản ghi `_Test` của Employee vỡ trên `miyano2`) | 09/12/2026 |
| M | `hrms/hr/doctype/attendance_request/attendance_request.js` | 20 | 11 | `miyano_hrm/public/js/attendance_request.js` | `doctype_js` Attendance Request: chỉ phần fork thêm (`from_date`/`to_date`/`half_day` → `sync_half_day`: nửa ngày chỉ cho đơn một ngày, `half_day_date` = Từ ngày); script gốc 15.64 (cảnh báo ca, cảnh báo ngày công) giữ nguyên; test node `TestAttendanceRequestFormScript` | 09/12/2026 |
| M | `hrms/hr/doctype/attendance_request/attendance_request.json` | 13 | 5 | `miyano_hrm/fixtures/property_setter.json` | 8 Property Setter trên `half_day`, `half_day_date`, `include_holidays` (mục 7.3) | 09/12/2026 |
| M | `hrms/hr/doctype/attendance_request/attendance_request.py` | 90 | 11 | `miyano_hrm/overrides/attendance_request.py` | lớp con `MiyanoAttendanceRequest` (15.64 đổi 201 dòng, ghép từng phương thức, mã băm 15 phương thức gốc ghim): `validate` (thứ tự 15.64, `validate_half_day` đưa lên trước `validate_shifts` mới); bản fork của `validate_half_day`, `on_cancel`, `should_mark_attendance`, `status_unchanged`, `get_attendance_warnings` (giữ `@frappe.whitelist`); `has_leave_record` bản 15.51 (15.64 tự bỏ qua một đơn nghỉ nửa ngày không xét buổi; fork xét buổi qua `works_other_half_of_leave` → `blocked_by_leave`); `create_or_update_attendance` bản fork + ca của đơn ghi lên ngày công chưa có ca (15.64); `get_shifts_by_date` (mới ở 15.64) chép, `is_holiday` → `is_working_day`, ngày có đơn nghỉ theo `blocked_by_leave`; `get_attendance_doc` khớp của 15.64 (`super()`, cùng ca hoặc không ca) rồi rơi về ngày công bất kỳ của ngày đó như fork, `validate_request_overlap` bản 15.51 không xét ca (C-T11-1, Q-T11-1). Giữ nguyên của 15.64: `validate_shifts`, `onload`, thông báo bảng của `validate_no_attendance_to_create` | 09/12/2026 |
| A | `hrms/hr/doctype/attendance_request/attendance_request_miyano.py` | 314 | 11 | `miyano_hrm/miyano_timekeeping/attendance_request_miyano.py` | chép, đổi import (`lunch` ở `miyano_payroll`, `working_hours`, `leave_attendance_code` ở `miyano_timekeeping`); `doc_events` khoá `Attendance Request` theo thứ tự fork (`before_insert`, `validate` ×2, `after_insert`, `before_submit` [`guard_submit`, khoá kỳ], `on_submit`, `before_cancel`). Gọi từ `MiyanoShiftType`, `attendance_exempt`, `attendance_code_sync`, CorePatch checkin. Người duyệt mặc định: chỉ luật fork (Task 16 gộp luật Server Script cloud) | 09/12/2026 |
| M | `hrms/hr/doctype/attendance_request/test_attendance_request.py` | 59 | 11 | `miyano_hrm/miyano_timekeeping/tests/test_attendance_request_override.py` | hành vi Miyano viết lại: dải chỉ gồm T7-CN bị từ chối vì không có ngày công, không phải trùng đơn (`test_rest_days_only_request_is_rejected_not_an_overlap`); phần còn lại (`anchor_day`) chỉ đổi dữ liệu test theo lịch tuần, không chuyển | 09/12/2026 |
| A | `hrms/hr/doctype/attendance_request/test_attendance_request_miyano.py` | 850 | 11 | `miyano_hrm/miyano_timekeeping/tests/test_attendance_request_miyano.py` | chép, đổi import; nhân viên/quản lý tự dựng; fixtures và bộ lọc fixtures của `miyano_hrm`; thuộc tính nửa ngày đọc meta; lý do trên form đọc fixture (bỏ `skipTest`); lịch tuần mặc định + `only_own_doc_events` (Task 16 thay bằng `use_fixed_approver(self, None)`); thêm `test_no_manager_leaves_the_approver_empty` và thứ tự `before_submit`; Task 16: `TestDefaultApproverProductionRule` (luật người duyệt gộp, spec mục 5.1) | 09/12/2026 |
| A | `hrms/hr/doctype/business_trip/__init__.py` | 0 | 12 | `miyano_hrm/miyano_business_trip/doctype/business_trip/__init__.py` | chép (rỗng) | 09/12/2026 |
| A | `hrms/hr/doctype/business_trip/business_trip.js` | 16 | 12 | `miyano_hrm/miyano_business_trip/doctype/business_trip/business_trip.js` | chép nguyên; nút "Tạo đề nghị thanh toán" (Đã ra QĐ, Hoàn tất) | 09/12/2026 |
| A | `hrms/hr/doctype/business_trip/business_trip.json` | 235 | 12 | `miyano_hrm/miyano_business_trip/doctype/business_trip/business_trip.json` | chép, `module` → `Miyano Business Trip`. Không có Workflow đi kèm (Q4); `workflow_state` do workflow RBAC `WF-BT` điều khiển | 09/12/2026 |
| A | `hrms/hr/doctype/business_trip/business_trip.py` | 211 | 12 | `miyano_hrm/miyano_business_trip/doctype/business_trip/business_trip.py` | chép, đổi import tại chỗ: `period_lock` (`guard_range_not_locked`, `is_period_locked`), `work_schedule.is_working_day`, `leave_attendance_code.work_credit`, `miyano_payroll.lunch.refresh_lunch_flag`; `link_claim_to_trip` nằm cùng file, gắn vào `doc_events` Expense Claim `after_insert` (hooks.py). Tên trạng thái khớp `WF-BT` | 09/12/2026 |
| A | `hrms/hr/doctype/business_trip/test_business_trip.py` | 236 | 12 | `miyano_hrm/miyano_business_trip/doctype/business_trip/test_business_trip.py` | chép, đổi import; fork gọi `ensure_workflow()`, ở đây lớp test tự dựng workflow tạm `Test Cong Tac Approval` cùng tên trạng thái với `WF-BT` (`build_test_workflow`), rollback ở `tearDownClass`. Thêm 4 test: `test_trip_generates_ct_and_claims_on_state_change`, `test_expense_claim_hook_is_registered`, `test_expense_claim_custom_field_links_to_business_trip`, `test_workflow_states_match_the_rbac_workflow` | 09/12/2026 |
| A | `hrms/hr/doctype/business_trip_traveler/__init__.py` | 0 | 12 | `miyano_hrm/miyano_business_trip/doctype/business_trip_traveler/__init__.py` | chép (rỗng) | 09/12/2026 |
| A | `hrms/hr/doctype/business_trip_traveler/business_trip_traveler.json` | 75 | 12 | `miyano_hrm/miyano_business_trip/doctype/business_trip_traveler/business_trip_traveler.json` | chép, `module` → `Miyano Business Trip` | 09/12/2026 |
| A | `hrms/hr/doctype/business_trip_traveler/business_trip_traveler.py` | 3 | 12 | `miyano_hrm/miyano_business_trip/doctype/business_trip_traveler/business_trip_traveler.py` | chép nguyên | 09/12/2026 |
| M | `hrms/hr/doctype/compensatory_leave_request/compensatory_leave_request.py` | 13 | 11 | không chuyển | fork chỉ thêm docstring (DocType không lập được phiếu: `validate_holidays` đòi dòng `Holiday`, T7/CN không còn là dòng `Holiday`; nghỉ bù hoãn 2026-08-30), không đổi hành vi → không cần lớp con. Hành vi chốt bằng `test_leave_application_override.TestCompensatoryLeaveRequestStaysUnusable` (mã băm `validate`, `validate_holidays` ghim) | 09/12/2026 |
| M | `hrms/hr/doctype/employee_advance/employee_advance.json` | 19 | 5 | `miyano_hrm/fixtures/custom_field.json` | Custom Field `designation`, `travel_request` (mục 7.2) | 09/12/2026 |
| M | `hrms/hr/doctype/employee_advance/test_employee_advance.py` | 12 | 12 | — | bỏ, chỉ chỉnh dữ liệu test (spec 5.3): số tiền nguyên đơn vị vì ERPNext của Miyano đặt precision 0 cho sổ cái; không assert hành vi Miyano. Test upstream chạy trên bản gốc, không sửa | 10/12/2026 |
| M | `hrms/hr/doctype/employee_checkin/employee_checkin.js` | 39 | 8 | `miyano_hrm/public/js/employee_checkin.js` | `doctype_js` Employee Checkin: chỉ phần fork thêm (vẽ vòng geofence khi bật theo dõi vị trí); endpoint đổi thành `miyano_hrm.miyano_timekeeping.geofence.get_checkin_geofence`. Sửa `attendace` → `attendance` của fork upstream 15.64 đã có | 09/12/2026 |
| M | `hrms/hr/doctype/employee_checkin/employee_checkin.json` | 21 | 5 | `miyano_hrm/fixtures/custom_field.json`, `property_setter.json` | Custom Field `device_ip`, `verification_image`; Property Setter `time-read_only_depends_on`; không chuyển `time-in_list_view` (chủ khác trên cloud), `naming_rule` (mục 7.2, 7.3) | 09/12/2026 |
| M | `hrms/hr/doctype/employee_checkin/employee_checkin.py` | 115 | 8 | `miyano_hrm/overrides/employee_checkin.py`, `miyano_hrm/core_patches.py`, `miyano_hrm/miyano_timekeeping/geofence.py` | lớp con `MiyanoEmployeeCheckin` (`validate` = `super()` + `set_outside_schedule_flag`, 15.64 không đổi `validate`; mã băm ghim); `CorePatch` `employee_checkin_mark_attendance_and_link_log` (nửa đi làm của ngày nghỉ nửa buổi không lật Absent; `also_bound_in` `shift_type`) và `employee_checkin_get_existing_half_day_attendance` (gộp lượt chấm vào ngày nửa buổi của Yêu cầu chấm công); `get_checkin_geofence` sang `geofence.py`. Giữ `methods=["POST"]` 15.64 thêm cho `add_log_based_on_employee_field`, `bulk_fetch_shift`. Task 11: đoạn thứ hai của fork trong `employee_checkin_mark_attendance_and_link_log` (sau `frappe.db.set_value` của nhánh gộp nửa ngày, ngày có `attendance_request` → `set_attendance_request_code`; cùng mã băm) | 09/12/2026 |
| M | `hrms/hr/doctype/employee_checkin/test_employee_checkin.py` | 160 | 8 | `miyano_hrm/miyano_timekeeping/tests/test_employee_checkin_override.py`, `test_shift_type_override.py` | hành vi Miyano viết lại: 6 test geofence (`TestShiftLocationGeofence`, `TestCheckinGeofence`), nửa đi làm thiếu giờ vẫn Present (`TestHalfDayLeaveWithShortCheckins`), nửa kia không lượt chấm giữ Present và cờ (`TestHalfDayLeaveOtherHalf`). Phần chỉ đổi ngày test (`last_working_day`) bỏ | 09/12/2026 |
| A | `hrms/hr/doctype/employee_checkin/test_outside_schedule.py` | 211 | 8 | `miyano_hrm/miyano_timekeeping/tests/test_outside_schedule.py` | chép, đổi import | 09/12/2026 |
| M | `hrms/hr/doctype/employee_transfer/test_employee_transfer.py` | 16 | 15 | — | bỏ, theo upstream: chỉ chỉnh dữ liệu test upstream cho bộ phòng ban tiếng Việt của erpnext; test upstream không chạy trong `miyano_hrm`, không phải hành vi | 10/12/2026 |
| M | `hrms/hr/doctype/expense_claim/expense_claim.json` | 42 | 5 | `miyano_hrm/fixtures/custom_field.json`, `property_setter.json` | Custom Field `to_employee`, `recipients_name`, `travel_request`; Property Setter `main-track_changes`, `expense_details-label`; không chuyển `main-field_order` (chủ khác trên cloud), `name_case` (mục 7.2, 7.3) | 09/12/2026 |
| M | `hrms/hr/doctype/expense_claim/test_expense_claim.py` | 23 | 12 | — | bỏ, chỉ chỉnh dữ liệu test (spec 5.3): điền `description` bắt buộc của Task và tự tạo phòng ban `Accounts` vì ERPNext của Miyano gieo danh mục phòng ban tiếng Việt; không assert hành vi Miyano | 10/12/2026 |
| A | `hrms/hr/doctype/expense_invoice/__init__.py` | 0 | 12 | `miyano_hrm/miyano_business_trip/doctype/expense_invoice/__init__.py` | chép (rỗng) | 09/12/2026 |
| A | `hrms/hr/doctype/expense_invoice/expense_invoice.json` | 162 | 12 | `miyano_hrm/miyano_business_trip/doctype/expense_invoice/expense_invoice.json` | chép, `module` → `Miyano Business Trip` | 09/12/2026 |
| A | `hrms/hr/doctype/expense_invoice/expense_invoice.py` | 3 | 12 | `miyano_hrm/miyano_business_trip/doctype/expense_invoice/expense_invoice.py` | chép nguyên | 09/12/2026 |
| M | `hrms/hr/doctype/full_and_final_statement/test_full_and_final_statement.py` | 8 | 15 | — | bỏ, theo upstream: chỉ chỉnh dữ liệu test upstream (`transaction_date` có giờ); không phải hành vi | 10/12/2026 |
| M | `hrms/hr/doctype/leave_allocation/leave_allocation.json` | 18 | 5 | `miyano_hrm/fixtures/property_setter.json` | Property Setter `expired-hidden`, `expired-read_only`; không chuyển `total_leaves_allocated-read_only` (chủ khác trên cloud); quyền không chuyển, so sánh ở mục 7.4 | 09/12/2026 |
| M | `hrms/hr/doctype/leave_application/leave_application.py` | 72 | 6,11 | Task 6: `miyano_hrm/core_patches.py`; Task 11: `miyano_hrm/overrides/leave_application.py` | Task 6: `get_holidays` CorePatch `leave_application_get_holidays` (còn được `get_number_of_leave_days`, `validate_applicable_after` gọi trong Python); `add_holidays` CorePatch `leave_application_add_holidays`. Task 11: lớp con `MiyanoLeaveApplication` (15.64 không đổi hai phương thức, mã băm ghim): `update_attendance` (ngày không phải đi làm = `non_working_days_between`), `validate_attendance` (bỏ ngày tự sinh `custom_auto_filled`) | Task 6, 11: 09/12/2026 |
| A | `hrms/hr/doctype/leave_application/leave_attendance_code.py` | 132 | 11 | `miyano_hrm/miyano_timekeeping/leave_attendance_code.py` | chép, đổi import (`_pick_reverse_code` từ `overrides/attendance.py`, `paid_credit` từ `work_credit.py`, `lunch`); `doc_events` khoá `Leave Application`: `before_validate` [`validate_leave_type_has_code`, `validate_half_day_period`], `on_submit` `set_leave_attendance_code`. `work_credit` còn được `business_trip` (Task 12) gọi | 09/12/2026 |
| A | `hrms/hr/doctype/leave_application/test_half_day_leave_payroll.py` | 78 | 11 | `miyano_hrm/tests/test_half_day_leave_payroll.py` | chép, đổi import; lịch tuần mặc định trong savepoint. Xanh cả trước Task 11 (cầu nối mã công Task 7 + upstream đã cho `1/2P`, nửa kia Present) | 09/12/2026 |
| M | `hrms/hr/doctype/leave_application/test_leave_application.py` | 137 | 11 | `miyano_hrm/miyano_timekeeping/tests/test_leave_application_override.py`, `test_leave_attendance_code.py` | hành vi Miyano viết lại: giới hạn ngày nghỉ liên tục đếm ngày làm việc (`TestMaxConsecutiveLeaves`); nghỉ nửa ngày bắt chọn buổi (`test_half_day_requires_period`); `TestLeaveDaysAgainstWorkSchedule` của fork đã có ở Task 6 (`test_holiday_list_readers.TestLeaveDays`). Phần còn lại chỉ đổi dữ liệu test (neo thứ, thêm `custom_half_day_period`), không chuyển | 09/12/2026 |
| A | `hrms/hr/doctype/leave_application/test_leave_attendance_code.py` | 193 | 11 | `miyano_hrm/miyano_timekeeping/tests/test_leave_attendance_code.py` | chép, đổi import; lịch tuần mặc định trong savepoint | 09/12/2026 |
| A | `hrms/hr/doctype/leave_application/test_leave_code_on_existing_attendance.py` | 164 | 11 | `miyano_hrm/miyano_timekeeping/tests/test_leave_code_on_existing_attendance.py` | chép, đổi import; lịch tuần mặc định trong savepoint | 09/12/2026 |
| A | `hrms/hr/doctype/leave_application/test_leave_type_code_gate.py` | 111 | 11 | `miyano_hrm/miyano_timekeeping/tests/test_leave_type_code_gate.py` | chép, đổi import; lịch tuần mặc định trong savepoint; fixture `custom_leave_reason` đọc của `miyano_hrm` | 09/12/2026 |
| M | `hrms/hr/doctype/leave_type/leave_type.js` | 7 | 7 | `miyano_hrm/public/js/leave_type.js` | `doctype_js` Leave Type: sửa mô tả bước tour `is_compensatory` (bỏ "Click {0} to know more" và đường dẫn docs.frappe.io) như fork; test `TestLeaveTypeHooks` | 09/12/2026 |
| A | `hrms/hr/doctype/monthly_attendance_sheet/__init__.py` | 0 | 10 | `miyano_hrm/miyano_timekeeping/doctype/monthly_attendance_sheet/__init__.py` | chép (rỗng) | 09/12/2026 |
| A | `hrms/hr/doctype/monthly_attendance_sheet/monthly_attendance_sheet.js` | 181 | 10 | `miyano_hrm/miyano_timekeeping/doctype/monthly_attendance_sheet/monthly_attendance_sheet.js` | chép; directive include dòng 2 → `miyano_hrm/miyano_timekeeping/employee_picker.js` (như report Task 9), `hrms.employee_picker` → `miyano_hrm.employee_picker`; 4 lời gọi `frm.call` là method của bảng (whitelisted), không đổi. Test `TestSheetWiring` (script Desk chứa picker, mọi lời gọi server là method whitelisted). Nút "Tính lương" gọi `create_salary_slips`: chạy từ Task 13 (test `TestFlowFromReportToPayroll`) | 09/12/2026 |
| A | `hrms/hr/doctype/monthly_attendance_sheet/monthly_attendance_sheet.json` | 218 | 10 | `miyano_hrm/miyano_timekeeping/doctype/monthly_attendance_sheet/monthly_attendance_sheet.json` | chép, `module` → `Miyano Timekeeping` (dòng duy nhất khác fork). Tên DocType, fieldname, quyền trong JSON (DocType mới, không phải Custom DocPerm) giữ như fork. Production: patch `pre_model_sync` Task 19 đổi module trong DB | 09/12/2026 |
| A | `hrms/hr/doctype/monthly_attendance_sheet/monthly_attendance_sheet.py` | 462 | 10 | `miyano_hrm/miyano_timekeeping/doctype/monthly_attendance_sheet/monthly_attendance_sheet.py` | chép, đổi đường dẫn import (AST trùng fork sau khi đổi). Bản chụp chỉ đọc của Attendance, không ghi ngược (test `test_sheet_is_payroll_neutral_never_writes_attendance`). `create_salary_slips` import tại chỗ `miyano_payroll/probation_split.py` (Task 13, đúng đường dẫn đích): nút "Tính lương" chạy từ Task 13 | 09/12/2026 |
| A | `hrms/hr/doctype/monthly_attendance_sheet/test_monthly_attendance_sheet.py` | 682 | 10 | `miyano_hrm/miyano_timekeeping/doctype/monthly_attendance_sheet/test_monthly_attendance_sheet.py` | chép, đổi import; `default_company()` + nhân viên tự dựng thay công ty/nhân viên đầu tiên của site; lịch tuần mặc định T2-T6 trong savepoint (N5); `test_ignore` cho DocType liên kết (test tự dựng dữ liệu). 3 test cần lương MVL (`create_salary_slips` ×2, `sheet_gate` ×1) thêm ở Task 13; hai test `create_salary_slips` gán cấu trúc MVL cho nhân viên test (fork dựa vào cấu trúc có sẵn trên site, không có thì bỏ qua). Thêm `TestSheetWiring` và test màu ô bản in | 09/12/2026 |
| A | `hrms/hr/doctype/monthly_attendance_sheet_detail/__init__.py` | 0 | 10 | `miyano_hrm/miyano_timekeeping/doctype/monthly_attendance_sheet_detail/__init__.py` | chép (rỗng) | 09/12/2026 |
| A | `hrms/hr/doctype/monthly_attendance_sheet_detail/monthly_attendance_sheet_detail.json` | 380 | 10 | `miyano_hrm/miyano_timekeeping/doctype/monthly_attendance_sheet_detail/monthly_attendance_sheet_detail.json` | chép, `module` → `Miyano Timekeeping` (dòng duy nhất khác fork) | 09/12/2026 |
| A | `hrms/hr/doctype/monthly_attendance_sheet_detail/monthly_attendance_sheet_detail.py` | 3 | 10 | `miyano_hrm/miyano_timekeeping/doctype/monthly_attendance_sheet_detail/monthly_attendance_sheet_detail.py` | chép nguyên | 09/12/2026 |
| A | `hrms/hr/doctype/mvl_grossup_bracket/__init__.py` | 0 | 13 | `miyano_hrm/miyano_payroll/doctype/mvl_grossup_bracket/__init__.py` | chép | 09/12/2026 |
| A | `hrms/hr/doctype/mvl_grossup_bracket/mvl_grossup_bracket.json` | 50 | 13 | `miyano_hrm/miyano_payroll/doctype/mvl_grossup_bracket/mvl_grossup_bracket.json` | chép, `module` → `Miyano Payroll` (DocType con của hai Table trên Payroll Settings); test `test_settings.TestPayrollSettingsReadsMvlFields` | 09/12/2026 |
| A | `hrms/hr/doctype/mvl_grossup_bracket/mvl_grossup_bracket.py` | 3 | 13 | `miyano_hrm/miyano_payroll/doctype/mvl_grossup_bracket/mvl_grossup_bracket.py` | chép | 09/12/2026 |
| A | `hrms/hr/doctype/mvl_tax_bracket/__init__.py` | 0 | 13 | `miyano_hrm/miyano_payroll/doctype/mvl_tax_bracket/__init__.py` | chép | 09/12/2026 |
| A | `hrms/hr/doctype/mvl_tax_bracket/mvl_tax_bracket.json` | 50 | 13 | `miyano_hrm/miyano_payroll/doctype/mvl_tax_bracket/mvl_tax_bracket.json` | chép, `module` → `Miyano Payroll` (DocType con của hai Table trên Payroll Settings); test `test_settings.TestPayrollSettingsReadsMvlFields` | 09/12/2026 |
| A | `hrms/hr/doctype/mvl_tax_bracket/mvl_tax_bracket.py` | 3 | 13 | `miyano_hrm/miyano_payroll/doctype/mvl_tax_bracket/mvl_tax_bracket.py` | chép | 09/12/2026 |
| M | `hrms/hr/doctype/shift_assignment_tool/test_shift_assignment_tool.py` | 6 | 8 | không chuyển | fork chỉ tạo "Day Shift" khi thiếu (dữ liệu test), không khẳng định hành vi Miyano | 09/12/2026 |
| M | `hrms/hr/doctype/shift_location/shift_location.js` | 45 | 8 | `miyano_hrm/public/js/shift_location.js` | `doctype_js` Shift Location: bấm bản đồ đặt toạ độ, đổi bán kính/toạ độ thì gọi `set_geolocation` vẽ lại (phần ẩn trường khi tắt theo dõi vị trí giữ ở script gốc) | 09/12/2026 |
| M | `hrms/hr/doctype/shift_location/shift_location.json` | 25 | 5 | `miyano_hrm/fixtures/property_setter.json` | Property Setter `latitude-precision`, `longitude-precision`; thứ tự mảng `fields` đổi nhưng `field_order` giữ nguyên nên form không đổi (mục 7.3) | 09/12/2026 |
| M | `hrms/hr/doctype/shift_type/shift_type.json` | 8 | 5 | `miyano_hrm/fixtures/property_setter.json` | Property Setter `main-documentation`, `mark_auto_attendance_on_holidays-label`, `-description` (mục 7.3) | 09/12/2026 |
| M | `hrms/hr/doctype/shift_type/shift_type.py` | 85 | 8 | `miyano_hrm/overrides/shift_type.py` | lớp con `MiyanoShiftType`. 15.64 tách `process_auto_attendance` thành `process_auto_attendance` + `_process`: lớp con không chép `_process`, đặt hai bước fork chèn vào vòng xử lý ở cuối `get_attendance` (miễn chấm công → Present) và đầu `mark_absent_for_dates_with_no_attendance` (`ensure_exempt_days`), mã băm `_process` ghim. Chép thân 15.64 rồi chèn phần fork: `mark_absent_for_dates_with_no_attendance`, `get_dates_for_attendance` (`non_working_days_between`), `get_assigned_employees` (trừ mọi nhân viên không Active), `mark_absent_for_half_day_dates` (giữ hai điều kiện `last_sync_of_checkin` của 15.64, nối ba nhánh bỏ qua); `should_mark_attendance` thay (`is_working_day`). Giữ `get_scheduled_shift_at`, `get_actual_shift_end`, kiểm quyền và chạy nền của 15.64. Task 10: khoá kỳ ở 3 chỗ như fork (`get_dates_for_attendance`, `should_mark_attendance`, `mark_absent_for_half_day_dates`; import tại chỗ). Task 11: `reapply_attendance_request` ở đầu vòng chấm vắng của `mark_absent_for_dates_with_no_attendance`, trước nhánh miễn chấm công, import tại chỗ như fork | 09/12/2026 |
| M | `hrms/hr/doctype/shift_type/test_shift_type.py` | 316 | 8 | `miyano_hrm/miyano_timekeeping/tests/test_shift_type_override.py` | hành vi Miyano viết lại: ngày ngoài lịch tuần không bị chấm vắng (`TestRestDaysAreNotAbsent`, gồm `test_auto_attendance_does_not_mark_rest_day_absent` bắt buộc), `TestAutoAttendanceSkipsInactiveEmployees` (6, chép), huỷ/xoá ngày công bật lại lượt chấm qua `process_auto_attendance` (nhận từ Task 7). Phần chỉ đổi ngày (`checkin_day`, `processing_window`) bỏ | 09/12/2026 |
| M | `hrms/hr/doctype/travel_request/travel_request.json` | 25 | 5 | `miyano_hrm/fixtures/custom_field.json`, `miyano_hrm/miyano_business_trip/dashboards.py` | Custom Field `designation`; `links` thành hook `override_doctype_dashboards`; không chuyển `main-field_order` (chủ khác trên cloud) (mục 7.2, 7.3) | 09/12/2026 |
| M | `hrms/hr/doctype/upload_attendance/upload_attendance.py` | 23 | 6 | `miyano_hrm/core_patches.py` | CorePatch `upload_attendance_get_data` (khoá ngày nghỉ theo nhân viên, bỏ `get_holiday_list_for_employee`), `upload_attendance_get_holidays_for_employees` (`non_working_days_between`) | 09/12/2026 |
| A | `hrms/hr/doctype/work_calendar_day/__init__.py` | 0 | 6 | `miyano_hrm/miyano_timekeeping/doctype/work_calendar_day/__init__.py` | chép nguyên | 09/12/2026 |
| A | `hrms/hr/doctype/work_calendar_day/work_calendar_day.json` | 62 | 6 | `miyano_hrm/miyano_timekeeping/doctype/work_calendar_day/work_calendar_day.json` | chép, `module` HR → Miyano Timekeeping; DB của production đổi module ở Task 19 | 09/12/2026 |
| A | `hrms/hr/doctype/work_calendar_day/work_calendar_day.py` | 16 | 6 | `miyano_hrm/miyano_timekeeping/doctype/work_calendar_day/work_calendar_day.py` | chép nguyên | 09/12/2026 |
| A | `hrms/hr/doctype/work_calendar_settings/__init__.py` | 0 | 6 | `miyano_hrm/miyano_timekeeping/doctype/work_calendar_settings/__init__.py` | chép nguyên | 09/12/2026 |
| A | `hrms/hr/doctype/work_calendar_settings/test_work_calendar_settings.py` | 165 | 6 | `miyano_hrm/miyano_timekeeping/doctype/work_calendar_settings/test_work_calendar_settings.py` | chép, đổi import; 12/12 test; test chốt kỳ đã khoá thêm ở Task 10 cùng DocType `Monthly Attendance Sheet` | 09/12/2026 |
| A | `hrms/hr/doctype/work_calendar_settings/work_calendar_settings.js` | 70 | 6 | `miyano_hrm/miyano_timekeeping/doctype/work_calendar_settings/work_calendar_settings.js` | chép; đường dẫn `generate_holiday_list` đổi sang `miyano_hrm.miyano_timekeeping...` | 09/12/2026 |
| A | `hrms/hr/doctype/work_calendar_settings/work_calendar_settings.json` | 113 | 6 | `miyano_hrm/miyano_timekeeping/doctype/work_calendar_settings/work_calendar_settings.json` | chép, `module` HR → Miyano Timekeeping; DB của production đổi module ở Task 19 | 09/12/2026 |
| A | `hrms/hr/doctype/work_calendar_settings/work_calendar_settings.py` | 137 | 6 | `miyano_hrm/miyano_timekeeping/doctype/work_calendar_settings/work_calendar_settings.py` | chép, đổi import. `validate_period_not_locked` đọc DocType `Monthly Attendance Sheet` của Task 10 (test `test_editing_a_locked_period_is_blocked_even_for_another_department`) | 09/12/2026 |
| A | `hrms/hr/employee_picker.js` | 114 | 9 | `miyano_hrm/miyano_timekeeping/employee_picker.js` | chép; nạp như fork (commit `6c8e06b`) bằng directive include của Frappe ở dòng 2 của `monthly_attendance_report.js`, đường dẫn `miyano_hrm/miyano_timekeeping/employee_picker.js` (test `test_the_script_served_to_desk_carries_the_employee_picker`); namespace JS `hrms.employee_picker` → `miyano_hrm.employee_picker` (`.eslintrc` khai global `miyano_hrm`). Form Bảng Công Tháng (Task 10) include cùng file (test `test_the_form_script_served_to_desk_carries_the_employee_picker`) | 09/12/2026 |
| A | `hrms/hr/hr_dashboard/working_hours/working_hours.json` | 35 | 14 | `miyano_hrm/miyano_timekeeping/miyano_timekeeping_dashboard/working_hours/working_hours.json` | Dashboard (không phải page). Chép, `module` → `Miyano Timekeeping`. Thư mục `hr_dashboard` của HR là `<module>_dashboard` mà `sync_dashboards` đọc; module mới phải là `miyano_timekeeping_dashboard`. Không tạo Workspace (thuộc luồng 04/12) | 09/12/2026 |
| A | `hrms/hr/leave_type_code.py` | 91 | 7 | `miyano_hrm/miyano_timekeeping/leave_type_code.py` | chép nguyên; `doc_events` Leave Type `on_update` = [`sync_code_to_leave_type`, `warn_if_unmapped`]; test `TestLeaveTypeHooks` | 09/12/2026 |
| A | `hrms/hr/number_card/average_working_hours_per_employee/average_working_hours_per_employee.json` | 26 | 14 | `miyano_hrm/miyano_timekeeping/number_card/average_working_hours_per_employee/average_working_hours_per_employee.json` | chép, `module` → `Miyano Timekeeping`, `method` → `miyano_hrm.miyano_timekeeping.working_hours.<hàm>`; `sync_dashboards` | 09/12/2026 |
| A | `hrms/hr/number_card/employees_under_target/employees_under_target.json` | 26 | 14 | `miyano_hrm/miyano_timekeeping/number_card/employees_under_target/employees_under_target.json` | chép, `module` → `Miyano Timekeeping`, `method` → `miyano_hrm.miyano_timekeeping.working_hours.<hàm>`; `sync_dashboards` | 09/12/2026 |
| A | `hrms/hr/number_card/total_working_hours_(this_month)/total_working_hours_(this_month).json` | 26 | 14 | `miyano_hrm/miyano_timekeeping/number_card/total_working_hours_(this_month)/total_working_hours_(this_month).json` | chép, `module` → `Miyano Timekeeping`, `method` → `miyano_hrm.miyano_timekeeping.working_hours.<hàm>`; `sync_dashboards` | 09/12/2026 |
| A | `hrms/hr/page/attendance_review/__init__.py` | 0 | 9 | `miyano_hrm/miyano_timekeeping/page/attendance_review/__init__.py` | chép | 09/12/2026 |
| A | `hrms/hr/page/attendance_review/attendance_review.js` | 410 | 9 | `miyano_hrm/miyano_timekeeping/page/attendance_review/attendance_review.js` | chép; đổi 6 đường dẫn server: `attendance_review.*`, `employee_options`, `attendance_exempt.preview_month`/`generate_for_month` (Task 8), `get_or_create_sheet` tới đích Task 10. Test `test_every_server_call_of_the_page_resolves` | 09/12/2026 |
| A | `hrms/hr/page/attendance_review/attendance_review.json` | 26 | 9 | `miyano_hrm/miyano_timekeeping/page/attendance_review/attendance_review.json` | `module` → `Miyano Timekeeping`; `roles` của bản ghi Page giữ như fork (HR Manager, HR User), không tạo Custom Role. Bản ghi trên production đổi module ở patch Task 19 | 09/12/2026 |
| A | `hrms/hr/period_lock.py` | 99 | 8 | `miyano_hrm/miyano_timekeeping/period_lock.py` | chép, đổi import (AST trùng fork); `is_partial_sheet` từ DocType Bảng Công Tháng. `doc_events` (hooks.py, gộp vào khoá có sẵn của từng DocType): Attendance `before_insert`/`on_update_after_submit`/`before_cancel` → `guard_period_not_locked`; Attendance Request `before_submit` → `guard_attendance_request` (Task 11 đặt `attendance_request_miyano.guard_submit` trước, như fork); Leave Application `before_submit`/`before_cancel` → `guard_leave_application`. Chỗ gọi (import tại chỗ như fork): `MiyanoShiftType` ×3, `attendance_exempt.plan_day`, `attendance_review.apply_correction`, `attendance_code_sync.apply_sync`, `lunch.recompute_lunch_flags`; `business_trip` (Task 12), `sheet_gate` (Task 13) dùng cùng đường dẫn | 09/12/2026 |
| A | `hrms/hr/print_format/giay_di_duong/__init__.py` | 0 | 12 | `miyano_hrm/miyano_business_trip/print_format/giay_di_duong/__init__.py` | chép (rỗng) | 09/12/2026 |
| A | `hrms/hr/print_format/giay_di_duong/giay_di_duong.json` | 27 | 12 | `miyano_hrm/miyano_business_trip/print_format/giay_di_duong/giay_di_duong.json` | chép, `module` → `Miyano Business Trip`; tên `Giay Di Duong` giữ. Không có chuỗi `hrms.` trong HTML/jinja. Test `test_print_qd_and_giay_di_duong_render` | 09/12/2026 |
| A | `hrms/hr/print_format/monthly_attendance_sheet/__init__.py` | 0 | 10 | `miyano_hrm/miyano_timekeeping/print_format/monthly_attendance_sheet/__init__.py` | chép (rỗng); thêm `print_format/__init__.py` | 09/12/2026 |
| A | `hrms/hr/print_format/monthly_attendance_sheet/monthly_attendance_sheet.json` | 27 | 10 | `miyano_hrm/miyano_timekeeping/print_format/monthly_attendance_sheet/monthly_attendance_sheet.json` | chép, `module` → `Miyano Timekeeping`; tên `Monthly Attendance Sheet` giữ. Jinja method `attendance_cell_style`, `attendance_state_styles` khai ở `hooks.py` (Task 9). `modified` giữ như fork: trên production `sync` không nạp lại bản ghi có sẵn, patch Task 19 đổi module. Test `test_print_format_renders`, `test_print_format_has_a_marriage_leave_column`, `test_print_format_colours_the_cells_like_the_report` | 09/12/2026 |
| A | `hrms/hr/print_format/phieu_luong_mvl/__init__.py` | 0 | 13 | `miyano_hrm/miyano_payroll/print_format/phieu_luong_mvl/__init__.py` | chép | 09/12/2026 |
| A | `hrms/hr/print_format/phieu_luong_mvl/phieu_luong_mvl.json` | 27 | 13 | `miyano_hrm/miyano_payroll/print_format/phieu_luong_mvl/phieu_luong_mvl.json` | chép, `module` → `Miyano Payroll`; HTML/jinja không có chuỗi `hrms.`. Giữ `modified` của fork, nên production đổi module ở patch của Task 19 (như mẫu in Task 10). Mẫu in mặc định của Salary Slip do `setup_mvl.ensure_default_print_format` đặt; test `test_packaging` | 09/12/2026 |
| A | `hrms/hr/print_format/qd_cu_di_cong_tac/__init__.py` | 0 | 12 | `miyano_hrm/miyano_business_trip/print_format/qd_cu_di_cong_tac/__init__.py` | chép (rỗng) | 09/12/2026 |
| A | `hrms/hr/print_format/qd_cu_di_cong_tac/qd_cu_di_cong_tac.json` | 27 | 12 | `miyano_hrm/miyano_business_trip/print_format/qd_cu_di_cong_tac/qd_cu_di_cong_tac.json` | chép, `module` → `Miyano Business Trip`; tên `QD Cu Di Cong Tac` giữ. Test `test_print_qd_and_giay_di_duong_render` | 09/12/2026 |
| A | `hrms/hr/report/employee_working_hours/__init__.py` | 0 | 14 | `miyano_hrm/miyano_timekeeping/report/employee_working_hours/__init__.py` | chép | 09/12/2026 |
| A | `hrms/hr/report/employee_working_hours/employee_working_hours.js` | 69 | 14 | `miyano_hrm/miyano_timekeeping/report/employee_working_hours/employee_working_hours.js` | chép nguyên (không có chuỗi `hrms.`) | 09/12/2026 |
| A | `hrms/hr/report/employee_working_hours/employee_working_hours.json` | 32 | 14 | `miyano_hrm/miyano_timekeeping/report/employee_working_hours/employee_working_hours.json` | chép, `module` → `Miyano Timekeeping`; `roles` giữ nguyên (HR User, HR Manager, System Manager) | 09/12/2026 |
| A | `hrms/hr/report/employee_working_hours/employee_working_hours.py` | 361 | 14 | `miyano_hrm/miyano_timekeeping/report/employee_working_hours/employee_working_hours.py` | chép, import `working_hours` từ `miyano_hrm` | 09/12/2026 |
| A | `hrms/hr/report/employee_working_hours/test_employee_working_hours.py` | 332 | 14 | `miyano_hrm/miyano_timekeeping/report/employee_working_hours/test_employee_working_hours.py` | chép, đổi import; thêm lịch tuần T2-T6 ở `setUp` của `TestEmployeeWorkingHoursDaily` (miyano2 chưa khai lịch mặc định). 26 test OK; kiểm bản ghi đã đồng bộ ở `miyano_timekeeping/tests/test_working_hours_dashboard.py` | 09/12/2026 |
| M | `hrms/hr/report/employees_working_on_a_holiday/employees_working_on_a_holiday.py` | 54 | 6 | `miyano_hrm/core_patches.py` | CorePatch `employees_working_on_a_holiday_get_columns` (nhãn cột "Loại ngày"), `employees_working_on_a_holiday_get_data` (nghỉ tuần theo ca + lễ, bộ lọc `holiday_list` hết tác dụng như fork). `.js` chỉ khác copyright | 09/12/2026 |
| M | `hrms/hr/report/employees_working_on_a_holiday/test_employees_working_on_a_holiday.py` | 104 | 6 | `miyano_hrm/miyano_timekeeping/tests/test_holiday_list_readers.py` (`TestEmployeesWorkingOnAHoliday`) | viết lại thành test mới: lịch tuần theo ca của từng người, Holiday List chỉ ngày lễ, cột cuối gọi tên loại ngày. Bỏ `frappe.db.delete("Attendance")` của fork (lọc theo nhân viên test) | 09/12/2026 |
| M | `hrms/hr/report/leave_ledger/test_leave_ledger.py` | 17 | 11 | `miyano_hrm/miyano_timekeeping/tests/test_leave_application_override.py` | hành vi Miyano viết lại: đơn thứ Sáu tới thứ Hai trừ 2 ngày trong sổ phép (`test_the_leave_ledger_charges_only_working_days`, cơ chế Task 6); phần còn lại chỉ đổi dữ liệu test, không chuyển | 09/12/2026 |
| A | `hrms/hr/report/monthly_attendance_report/__init__.py` | 0 | 9 | `miyano_hrm/miyano_timekeeping/report/monthly_attendance_report/__init__.py` | chép | 09/12/2026 |
| A | `hrms/hr/report/monthly_attendance_report/monthly_attendance_report.js` | 422 | 9 | `miyano_hrm/miyano_timekeeping/report/monthly_attendance_report/monthly_attendance_report.js` | chép; đổi đường dẫn server (`attendance_code_sync.preview_sync`/`apply_sync`, `attendance_xlsx.download`, `get_color_map`, `employee_options`, `get_or_create_sheet` tới đích Task 10) và directive include; `get_attendance_years` vẫn gọi report chuẩn `hrms` (thân hàm 15.64 không đổi). Test `test_every_server_call_of_the_report_script_resolves` | 09/12/2026 |
| A | `hrms/hr/report/monthly_attendance_report/monthly_attendance_report.json` | 26 | 9 | `miyano_hrm/miyano_timekeeping/report/monthly_attendance_report/monthly_attendance_report.json` | `module` → `Miyano Timekeeping`; `roles` của bản ghi Report giữ như fork (System Manager, HR User, HR Manager), không tạo Custom Role (RBAC `reports_ui.json` là chủ). Bản ghi trên production đổi module ở patch Task 19 | 09/12/2026 |
| A | `hrms/hr/report/monthly_attendance_report/monthly_attendance_report.py` | 624 | 9 | `miyano_hrm/miyano_timekeeping/report/monthly_attendance_report/monthly_attendance_report.py` | chép, đổi import; `NON_PAID_LEAVE_CATEGORIES`, `is_paid_leave`, `paid_credit` import từ `work_credit.py` (Task 7), không chép thân (AST trùng fork ở mọi tên còn lại). `jinja.methods` `attendance_cell_style`, `attendance_state_styles` khai ở `hooks.py`. Đọc `lunch_days_map` (`miyano_payroll/lunch.py`) và `office_hours_map` (`working_hours.py`), hai module chuyển sớm ở Task 9 | 09/12/2026 |
| A | `hrms/hr/report/monthly_attendance_report/test_attendance_xlsx.py` | 391 | 9 | `miyano_hrm/miyano_timekeeping/report/monthly_attendance_report/test_attendance_xlsx.py` | chép; lịch tuần mặc định T2-T6 trong savepoint (bảng công hỏi lịch của mọi nhân viên, `miyano2` chưa khai: N5) | 09/12/2026 |
| A | `hrms/hr/report/monthly_attendance_report/test_monthly_attendance_report.py` | 820 | 9 | `miyano_hrm/miyano_timekeeping/report/monthly_attendance_report/test_monthly_attendance_report.py` | chép; lịch tuần mặc định T2-T6 trong savepoint; phần đọc trường `sort_by` của DocType Bảng Công Tháng trong `test_sort_options_are_one_list_for_every_screen` thêm ở Task 10; thêm `TestReportWiring` (bản ghi Report, đường dẫn JS, include, Jinja) | 09/12/2026 |
| M | `hrms/hr/report/monthly_attendance_sheet/monthly_attendance_sheet.js` | 7 | 9 | `miyano_hrm/public/js/monthly_attendance_sheet.js` | không sửa file. `app_include_js`: setter trên `frappe.query_reports["Monthly Attendance Sheet"]` thêm bộ lọc `working_hours_period` (Month/Week) vào cuối danh sách đúng lúc script gốc gán, không thêm lần hai khi Desk gán lại (test chạy hai script trong node). Chọn hướng này vì report chuẩn vẫn được dùng: workspace HR và "Tổng quan" trên cloud (bản xuất 04/12) link tới nó; giữ nguyên bản là mất bộ lọc và cột người dùng đang thấy. Upstream 15.64 đổi 85 dòng (Filter Based On/Date Range, Department, Branch): giữ nguyên | 09/12/2026 |
| M | `hrms/hr/report/monthly_attendance_sheet/monthly_attendance_sheet.py` | 105 | 9 | `miyano_hrm/core_patches.py`, `miyano_hrm/miyano_timekeeping/monthly_attendance_sheet_hours.py` | CorePatch `monthly_attendance_sheet_get_columns` (nối cột) và `monthly_attendance_sheet_execute` (gắn giá trị), sha256 trên 15.64.12; phần tính ở `monthly_attendance_sheet_hours.py` (`set_standard_and_variance` như fork). Không đổi chữ ký `get_attendance_map`/`get_data`/`get_rows` như fork: đọc giờ một lượt riêng cùng điều kiện, số liệu như fork. Giữ mọi sửa của 15.64 (khoá theo ngày, Date Range, nửa ngày). Chế độ Date Range: Q-T9-1 | 09/12/2026 |
| M | `hrms/hr/report/monthly_attendance_sheet/test_monthly_attendance_sheet.py` | 100 | 9 | `miyano_hrm/miyano_timekeeping/tests/test_monthly_attendance_sheet_hours.py` | 4 test fork thêm viết lại, cùng assert (thêm `filter_based_on`; dữ liệu 3/2099 với nhân viên tự dựng thay `setUp` upstream xoá Attendance của cả site); thêm test xem tổng hợp, nhóm, Date Range, bản vá, bộ lọc JS. Phần fork chỉ sửa dữ liệu test (`_Test Leave Type`) bỏ | 09/12/2026 |
| M | `hrms/hr/report/shift_attendance/test_shift_attendance.py` | 122 | 8 | `miyano_hrm/miyano_timekeeping/tests/test_shift_type_override.py` | hành vi Miyano (lượt chấm ngày nghỉ giữ lại, gắn ca, không sinh ngày công) viết lại thành `test_checkins_on_a_rest_day_are_kept_but_make_no_attendance`; phần đổi ngày test bỏ | 09/12/2026 |
| A | `hrms/hr/tests/test_attendance_category.py` | 55 | 7 | `miyano_hrm/miyano_timekeeping/tests/test_attendance_category.py` | Task 7: 4 test (options JSON, `NON_PAID_LEAVE_CATEGORIES` ở `work_credit.py`, chú thích, mã trên site). Task 9: `test_every_category_has_a_colour_state`, phần báo cáo của `test_report_constants_only_name_known_categories` (`REPORT_CATEGORIES`/`BUCKET_MARRIAGE`). Task 10: `test_every_category_has_a_sheet_column` (`CATEGORY_FIELD`) | 09/12/2026 |
| A | `hrms/hr/tests/test_attendance_code_sync.py` | 279 | 7 | `miyano_hrm/miyano_timekeeping/tests/test_attendance_code_sync.py` | Task 7: `TestSyncKeepsValidCodes`, `test_day_without_a_request_is_still_corrected`, thêm `test_credit_follows_the_paid_credit_rule`. Task 11: `TestSyncRespectsAttendanceRequestSource` (4 test còn lại, lịch tuần mặc định + `only_own_doc_events` (Task 16 thay bằng `use_fixed_approver(self, None)`)); `TestAttendanceCodeSync`, `TestSyncFixesWorkCredit` cần `attendance_review` (T9), `period_lock` (T10), Bảng Công Tháng (T10), `lunch` (đã chuyển sớm ở T9): thêm ở Task 13, lịch tuần mặc định trong savepoint | 09/12/2026 |
| A | `hrms/hr/tests/test_attendance_exempt.py` | 875 | 8 | `miyano_hrm/miyano_timekeeping/tests/test_attendance_exempt.py` | chép, đổi import; `setUp` khai lịch tuần mặc định T2-T6 (`miyano2`, N5). Test thứ tự hook thay bằng `TestJobOrder` (hook, Scheduled Job Type, hai thứ tự chạy). Thêm `TestExemptOtherHalf`, `TestExemptCheckinPath`. Task 10: 3 test khoá kỳ (vá `miyano_hrm.miyano_timekeeping.period_lock.is_period_locked`). Task 11: `TestAttendanceRequestWins` (2 + 1 test nhánh `approved_request_for`, `only_own_doc_events` (Task 16 thay bằng `use_fixed_approver(self, None)`)), `TestLeaveOverridesGeneratedDay` (3; cấp 12 ngày phép vì `max_leaves_allowed` của site; `last_sync_of_checkin` cho ca). Task 12: `TestBusinessTripOverridesGeneratedDay` (2) | 09/12/2026 |
| A | `hrms/hr/tests/test_attendance_review.py` | 345 | 9 | `miyano_hrm/miyano_timekeeping/tests/test_attendance_review.py` | chép; lịch tuần mặc định trong savepoint; `test_a_locked_period_is_refused` thêm ở Task 10; `test_correcting_a_work_day_to_leave_clears_the_lunch_flag`, `test_correcting_to_business_trip_gives_no_lunch` (cờ đặt khi lưu, `set_lunch_flag`) thêm ở Task 13 | 09/12/2026 |
| A | `hrms/hr/tests/test_custom_leave_type_end_to_end.py` | 126 | 7 | `miyano_hrm/tests/test_custom_leave_type_end_to_end.py` | chép, đổi import (`leave_attendance_code`, `get_sheet_rows`); lịch tuần mặc định trong savepoint | 09/12/2026 |
| A | `hrms/hr/tests/test_leave_type_code.py` | 148 | 7 | `miyano_hrm/miyano_timekeeping/tests/test_leave_type_code.py` | chép; thêm `TestLeaveTypeHooks` (hook `doc_events`, lưu form ghi ngược, cảnh báo, `doctype_js`) | 09/12/2026 |
| A | `hrms/hr/tests/test_period_lock.py` | 299 | 8 | `miyano_hrm/miyano_timekeeping/tests/test_period_lock.py` | chép, đổi import; lịch tuần mặc định trong savepoint (N5); `test_absent_marking_skips_locked_dates` thêm tiền đề (nhân viên có ca, kỳ còn mở thì có ngày chấm vắng — ở fork test xanh rỗng); test job nửa ngày đặt `last_sync_of_checkin` (15.64 bỏ qua ngày sau mốc) + test đối chứng; Yêu cầu chấm công đặt `flags.ignore_links` (N7). Thêm `TestLockedPeriodAutoAttendanceJob` (chạy `process_auto_attendance` trên kỳ đã chốt + đối chứng) và `TestPeriodLockHooks` | 09/12/2026 |
| A | `hrms/hr/tests/test_standard_hours.py` | 158 | 6 | `miyano_hrm/miyano_timekeeping/tests/test_standard_hours.py` | Task 6: 2 test chạy được với `work_schedule`. Task 7: `TestShiftHours`, `TestStandardHours` (giờ ca, `standard_hours_between`, trừ ngày nghỉ ghi bằng mã công). Task 9: hai nơi tiêu thụ (`TestStandardHoursConsumers`): `working_hours.get_standard_hours_map` (module chuyển sớm) và `set_standard_and_variance` (cột định mức của report chuẩn, nay ở `monthly_attendance_sheet_hours.py`) | 09/12/2026 |
| A | `hrms/hr/tests/test_work_schedule.py` | 288 | 6 | `miyano_hrm/miyano_timekeeping/tests/test_work_schedule.py` | chép, đổi import | 09/12/2026 |
| A | `hrms/hr/tests/test_working_hours.py` | 253 | 14 | `miyano_hrm/miyano_timekeeping/tests/test_working_hours.py` | chuyển sớm ở Task 9 cùng `working_hours.py`; chép; `TestWorkingHoursCards` dựng lịch tuần mặc định T2-T6 trong savepoint (N5) | 09/12/2026 |
| M | `hrms/hr/utils.py` | 11 | 8 | `miyano_hrm/overrides/shift_location.py`, `miyano_hrm/miyano_timekeeping/geofence.py` | `set_geolocation_from_coordinates` không vá: chỉ Shift Location có `checkin_radius`, nên lớp con `MiyanoShiftLocation.set_geolocation` (whitelisted) gọi bản gốc rồi `draw_checkin_radius` (cùng hai điều kiện thoát sớm, JSON trùng từng ký tự bản fork); mã băm hàm gốc ghim. Employee Checkin giữ Point | 09/12/2026 |
| A | `hrms/hr/work_schedule.py` | 406 | 6 | `miyano_hrm/miyano_timekeeping/work_schedule.py` | chép, đổi import. `shift_hours_per_day` (có ca) và `shift_window` (có `first_punch`) import `miyano_hrm.miyano_timekeeping.vn_day_classifier`, đặt ở Task 7 | 09/12/2026 |
| A | `hrms/hr/working_hours.py` | 466 | 14 | `miyano_hrm/miyano_timekeeping/working_hours.py` | chuyển sớm ở Task 9: báo cáo chấm công tháng (`office_hours_map`, cột "TB giờ/ngày") và cột giờ làm của report chuẩn (`compute_net_hours`, `get_week_buckets`) đọc nó. Chép, đổi import (AST trùng fork). Report, chart, number card dùng nó vẫn ở Task 14 | 09/12/2026 |
| M | `hrms/hr/workspace/employee_lifecycle/employee_lifecycle.json` | 226 | 17 | fixtures 04/12 (Q5) | chờ bản xuất 04/12: workspace thuộc fixtures 04/12 (Q5, spec 5.1); không tạo ở `miyano_hrm`, không sửa `miyano_workspace`. Phần fork sửa: mục 5.8.1 | chờ bản xuất 04/12 |
| M | `hrms/hr/workspace/expense_claims/expense_claims.json` | 79 | 17 | fixtures 04/12 (Q5) | chờ bản xuất 04/12: workspace thuộc fixtures 04/12 (Q5, spec 5.1); không tạo ở `miyano_hrm`, không sửa `miyano_workspace`. Phần fork sửa: mục 5.8.1 | chờ bản xuất 04/12 |
| M | `hrms/hr/workspace/hr/hr.json` | 341 | 17 | fixtures 04/12 (Q5) | chờ bản xuất 04/12: workspace thuộc fixtures 04/12 (Q5, spec 5.1); không tạo ở `miyano_hrm`, không sửa `miyano_workspace`. Phần fork sửa: mục 5.8.1 | chờ bản xuất 04/12 |
| M | `hrms/hr/workspace/leaves/leaves.json` | 10 | 17 | fixtures 04/12 (Q5) | chờ bản xuất 04/12: workspace thuộc fixtures 04/12 (Q5, spec 5.1); không tạo ở `miyano_hrm`, không sửa `miyano_workspace`. Phần fork sửa: mục 5.8.1 | chờ bản xuất 04/12 |
| M | `hrms/hr/workspace/performance/performance.json` | 150 | 17 | fixtures 04/12 (Q5) | chờ bản xuất 04/12: workspace thuộc fixtures 04/12 (Q5, spec 5.1); không tạo ở `miyano_hrm`, không sửa `miyano_workspace`. Phần fork sửa: mục 5.8.1 | chờ bản xuất 04/12 |
| M | `hrms/hr/workspace/recruitment/recruitment.json` | 13 | 17 | fixtures 04/12 (Q5) | chờ bản xuất 04/12: workspace thuộc fixtures 04/12 (Q5, spec 5.1); không tạo ở `miyano_hrm`, không sửa `miyano_workspace`. Phần fork sửa: mục 5.8.1 | chờ bản xuất 04/12 |
| M | `hrms/hr/workspace/shift_&_attendance/shift_&_attendance.json` | 223 | 17 | fixtures 04/12 (Q5) | chờ bản xuất 04/12: workspace thuộc fixtures 04/12 (Q5, spec 5.1); không tạo ở `miyano_hrm`, không sửa `miyano_workspace`. Phần fork sửa: mục 5.8.1 | chờ bản xuất 04/12 |
| D | `hrms/hrms.png` | nhị phân | 17 | không chuyển | bỏ: ảnh README/logo của fork; bỏ, theo Q1(a): dùng giao diện PWA và branding upstream (Task 18 gom danh sách thay đổi người dùng thấy) | 10/12/2026 |
| M | `hrms/install.py` | 14 | 15 | `miyano_hrm/hooks.py` `after_install` → `setup_vn_defaults.ensure_defaults` (Task 5) | chuyển phần có hành vi (`ensure_defaults` lúc cài) đã làm ở Task 5, test `test_setup_vn_defaults`; thông báo tiếng Việt, tên Miyano HR, email IT là nhãn hiệu: bỏ, theo upstream | 10/12/2026 |
| A | `hrms/miyano_xlsx.py` | 187 | 9 | `miyano_hrm/miyano_hrm/miyano_xlsx.py` | chép (AST trùng fork); dùng chung với bảng lương `salary_xlsx` (Task 13) nên đặt ở module nền `Miyano HRM`, cạnh `db_utils` | 09/12/2026 |
| M | `hrms/overrides/company.py` | 46 | 15 | — | bỏ, theo upstream: fork chỉ bỏ nhánh India/UAE (`run_regional_setup`, `delete_company_fixtures`, `make_salary_components(country)`). Với công ty VN bản 15.64 không đổi hành vi: không có file regional thì `read_data_file` trả `{}`, không tạo gì thêm. Test `test_upstream_parity_task15` | 10/12/2026 |
| M | `hrms/patches.txt` | 16 | 19 | `miyano_hrm/patches.txt` | patch tách của app này: `move_miyano_modules` (`pre_model_sync`, chuyển module bản ghi Miyano, tạo Module Def 3 module mới), `disable_converted_scripts` (`post_model_sync`). Công cụ kiểm `miyano_hrm/tools/find_hrms_paths.py` thay cho patch đổi chuỗi `hrms.` | 10/12/2026 |
| M | `hrms/patches/post_install/create_country_fixtures.py` | 7 | 15 | — | bỏ, theo upstream: patch đã chạy trên production, không chuyển (spec 5.3); chỉ bỏ nhánh regional, VN không khác. Site mới: `make_company_fixtures` của hrms gốc chạy lúc tạo Company | 10/12/2026 |
| D | `hrms/patches/v14_0/create_marginal_relief_field_for_india_localisation.py` | 8 | 15 | — | bỏ, theo upstream: patch India (Custom Field cho công ty India), fork xoá; VN không dùng, `install-app` đánh dấu đã chạy | 10/12/2026 |
| A | `hrms/patches/v15_0/backfill_attendance_codes.py` | 46 | 7 | `miyano_hrm/miyano_timekeeping/attendance_code_backfill.py` | chỉ chuyển logic (`backfill`), không đăng ký patch (đã có trong Patch Log production, spec 5.3), không gắn `after_install`; không chạy trên site, chỉ giữ để đối chiếu logic với fork (có test). Số công ghi là `work_fraction` như fork | 09/12/2026 |
| A | `hrms/patches/v15_0/backfill_sheet_total_paid_days.py` | 58 | 10 | không chuyển | patch đã chạy (Patch Log production `#2026-08-03`, có trong `patches.txt` của `2d5fbaa`; spec 5.3). Site mới: bảng lập sau khi có cột `total_paid_days` nên không cần điền | 09/12/2026 |
| M | `hrms/patches/v15_0/check_version_compatibility_with_frappe.py` | 9 | 15 | — | bỏ, theo upstream: chỉ dịch thông báo lỗi sang tiếng Việt; điều kiện kiểm giữ nguyên, patch đã chạy trên production | 10/12/2026 |
| D | `hrms/patches/v15_0/create_marginal_relief_field_for_india_localisation.py` | 8 | 15 | — | bỏ, theo upstream: patch India, như bản v14_0 | 10/12/2026 |
| A | `hrms/patches/v15_0/merge_mvl_payroll_settings.py` | 61 | 13 | không chuyển | patch đã chạy trên production (`patches.txt` của `2d5fbaa`, `#2026-11-04`), spec mục 5.3; site mới gieo tham số bằng `setup_mvl.ensure_settings`. Test của patch thay bằng `test_settings.TestPayrollSettingsReadsMvlFields` | 09/12/2026 |
| A | `hrms/patches/v15_0/recompute_work_credit_as_paid_cong.py` | 44 | 7 | không chuyển | patch đã chạy (Patch Log production, spec 5.3); luật `paid_credit` nó dùng nằm ở `miyano_timekeeping/work_credit.py` | 09/12/2026 |
| A | `hrms/patches/v15_0/remove_weekly_off_from_holiday_list.py` | 81 | 6 | không chuyển | đã có trong Patch Log production (`#2026-09-14`). Site mới: generator không sinh dòng nghỉ tuần | 09/12/2026 |
| A | `hrms/patches/v15_0/rename_bang_cham_cong_thang_report.py` | 8 | 9 | không chuyển | patch đã chạy (Patch Log production `#2026-07-15`, spec 5.3); site mới tạo thẳng Report `Monthly Attendance Report` | 09/12/2026 |
| A | `hrms/patches/v15_0/rename_bang_cong_thang_doctypes.py` | 21 | 10 | không chuyển | patch đã chạy (Patch Log production `#2026-07-15`, spec 5.3); site mới tạo thẳng `Monthly Attendance Sheet` (+Detail) và mẫu in cùng tên | 09/12/2026 |
| A | `hrms/patches/v15_0/rename_bang_luong_mvl_report.py` | 12 | 13 | không chuyển | patch đã chạy trên production (`patches.txt` của `2d5fbaa`, `#2026-08-25`), spec mục 5.3; site mới có thẳng Report `MVL Salary Register` | 09/12/2026 |
| A | `hrms/patches/v15_0/rename_cong_tac_doctypes.py` | 21 | 12 | không chuyển | vá một lần đổi `Cong Tac` → `Business Trip`: production (`2d5fbaa`) đã chạy (có trong `patches.txt` của fork), site mới không có DocType cũ. Dòng sổ vá của `hrms` ở lại vô hại. Không thêm vào `patches.txt` của `miyano_hrm` | 09/12/2026 |
| A | `hrms/patches/v15_0/rename_custom_cong.py` | 24 | 7 | không chuyển | patch đã chạy (Patch Log production, spec 5.3); site mới không có cột `custom_cong` | 09/12/2026 |
| A | `hrms/patches/v15_0/rename_lunar_holiday_doctype.py` | 21 | 6 | không chuyển | đã có trong Patch Log production (`#2026-08-30`). Site mới tạo thẳng `Work Calendar Day` | 09/12/2026 |
| A | `hrms/patches/v15_0/rename_sheet_detail_fields.py` | 33 | 10 | không chuyển | patch đã chạy (Patch Log production `#2026-07-15`, spec 5.3); site mới không có cột tên cũ | 09/12/2026 |
| A | `hrms/patches/v15_0/repair_half_day_leave_other_half_absent.py` | 94 | 11 | không chuyển | đã chạy trên production (`patches.txt` của `2d5fbaa`, nhãn `#2026-11-03-2`), spec mục 5.3; site mới không có dữ liệu hỏng. 3 test patch của `test_half_day_leave_other_half` không chuyển; `test_consistency_scan_flags_the_broken_day_and_clears_after_the_patch` (Task 13) phải dựng dữ liệu hỏng không qua patch | 09/12/2026 |
| A | `hrms/patches/v15_0/setup_cong_tac_workflow.py` | 68 | 12 | không chuyển | vá dựng role `COO`, Workflow State/Action, Workflow "Cong Tac Approval": Q4 bỏ phần Workflow. Role, State, Action sang `setup_vn_defaults.ensure_business_trip_defaults` (chỉ tạo khi thiếu). Test `TestBusinessTripDefaults` | 09/12/2026 |
| M | `hrms/payroll/doctype/bulk_salary_structure_assignment/test_bulk_salary_structure_assignment.py` | 16 | 15 | — | bỏ, theo upstream: chỉ chỉnh dữ liệu test upstream cho bộ phòng ban tiếng Việt; không phải hành vi | 10/12/2026 |
| M | `hrms/payroll/doctype/employee_tax_exemption_declaration/test_employee_tax_exemption_declaration.py` | 289 | 15 | — | bỏ, theo upstream: test thuế India (miễn thuế TNCN India) của upstream, fork cắt bớt; Miyano không dùng | 10/12/2026 |
| M | `hrms/payroll/doctype/employee_tax_exemption_proof_submission/test_employee_tax_exemption_proof_submission.py` | 45 | 15 | — | bỏ, theo upstream: test thuế India, như trên | 10/12/2026 |
| M | `hrms/payroll/doctype/gratuity/test_gratuity.py` | 35 | 15 | — | bỏ, theo upstream: fork thay fixture UAE bằng fixture trong file test để test chạy độc lập; chỉ chỉnh dữ liệu test, không phải hành vi | 10/12/2026 |
| M | `hrms/payroll/doctype/payroll_entry/payroll_entry.py` | 35 | 13 | `miyano_hrm/overrides/payroll_entry.py`, `miyano_hrm/core_patches.py` | upstream 15.64 không đổi bốn chỗ fork sửa. Lớp con `MiyanoPayrollEntry` (`override_doctype_class`): `validate_existing_salary_slips` chép thân 15.64, phiếu đã có = phiếu NẰM TRONG kỳ (mã băm ghim ở `test_salary_slip_override`). Ba hàm cấp module: CorePatch `payroll_entry_get_filtered_employees` (chỉ Active hoặc có ngày nghỉ việc), `payroll_entry_remove_payrolled_employees` (phiếu trong kỳ), `payroll_entry_create_salary_slips_for_employees` (tháng tách thử việc/chính thức lập 2 phiếu); chỉ được gọi theo tên trong chính module, không ai import (grep `hrms`, `erpnext`, `miyano_erp`). Hàm thứ ba còn là đích job RQ (`frappe.enqueue(create_salary_slips_for_employees, …)` khi hơn 30 nhân viên): worker có hàm gốc trong tay trước `before_job`, nên bản vá đặt `in_place=True` (thay cả mã của hàm gốc). Test `test_payroll_roster`, `test_probation_split.TestSplitSlipCreation` (kể cả `test_queued_payroll_job_also_splits_the_month`), `test_salary_slip_override.TestPayrollEntryPatches`, `test_core_patches.test_job_entry_points_are_patched_in_place` | 09/12/2026 |
| M | `hrms/payroll/doctype/payroll_settings/payroll_settings.json` | 141 | 5 | `miyano_hrm/fixtures/custom_field.json` | 14 Custom Field `mvl_tab` … `tax_section` (Task 5). Task 13: `tax_brackets`, `grossup_section`, `grossup_brackets` (Table → `Mvl Tax Bracket` / `Mvl Grossup Bracket` của app). Quyền không chuyển (mục 7.4) | 09/12/2026 |
| M | `hrms/payroll/doctype/payroll_settings/payroll_settings.py` | 13 | 13 | `miyano_hrm/overrides/payroll_settings.py` | lớp con `MiyanoPayrollSettings`: `validate` gọi `super()` rồi `validate_mvl_rates` (tỷ lệ BH/KPCĐ trong [0, 1)); mã băm `PayrollSettings.validate` ghim. Test `test_settings.TestUnionFeeRate.test_rates_must_be_fractions` | 09/12/2026 |
| M | `hrms/payroll/doctype/salary_slip/salary_slip.json` | 25 | 5 | `miyano_hrm/fixtures/custom_field.json`, `property_setter.json` | Custom Field `so_nguoi_phu_thuoc`, `ma_chinh_sach_bhxh`; 4 Property Setter `precision` của ngày công (mục 7.2, 7.3) | 09/12/2026 |
| M | `hrms/payroll/doctype/salary_slip/salary_slip.py` | 230 | 13 | `miyano_hrm/overrides/salary_slip.py` | lớp con `MiyanoSalarySlip`. Upstream 15.51 → 15.64 không đổi phương thức đếm ngày nào (so thân hàm hai tag; mã băm 13 phương thức ghim ở `test_salary_slip_override.UPSTREAM_SALARY_SLIP_METHODS`), nên `payment_days`/`absent_days`/LWP như fork. `get_holidays_for_employee` (fork), `get_rest_days_for_employee` (mới), `get_working_days_details` (thân 15.64, `holidays` → `rest_days` ở hai chỗ), `set_salary_structure_assignment` (thân 15.64, thông báo + gợi ý tách 2 phiếu), `add_additional_salary_components` (thân 15.64 gộp lọc khoản định kỳ của fork), `email_salary_slip`/`deliver_email`/`slip_html_for_email` (fork, gộp `send_after` của 15.64). `enqueue_email_salary_slips` → `override_whitelisted_methods` (chỉ `salary_slip_list.js` gọi; POST như 15.64), hàm `split_slips_by_receiver`, `deliver_salary_slip_email`, `email_salary_slips` ở cùng file. Phần 15.64 đổi tính tiền (thuế theo Income Tax Slab, khoản Additional Salary bằng 0, `default_amount` theo công đủ kỳ) không vá: phiếu MVL bị `apply_mvl` ghi đè số tiền nên không đổi; phiếu cấu trúc khác theo 15.64 (`cho-nguoi-dung.md` Q-T13-1) | 09/12/2026 |
| A | `hrms/payroll/doctype/salary_slip/test_attendance_code_payroll_invariance.py` | 147 | 13 | `miyano_hrm/tests/test_attendance_code_payroll_invariance.py` | chuyển sớm ở Task 7 (cổng bất biến lương của cầu nối mã công); `payroll_based_on` ghi thẳng Singles trong savepoint thay `change_settings` (lưu Payroll Settings vấp trường MVL bắt buộc chưa có giá trị tới T13); thêm `TestCodeLayerMovesNoPayrollNumber` | 09/12/2026 |
| A | `hrms/payroll/doctype/salary_slip/test_exempt_payroll.py` | 52 | 13 | `miyano_hrm/tests/test_exempt_payroll.py` | chép, đổi import (liên module: người miễn chấm công + phiếu lương); lịch tuần mặc định trong savepoint | 09/12/2026 |
| M | `hrms/payroll/doctype/salary_slip/test_salary_slip.py` | 291 | 13 | `miyano_hrm/miyano_payroll/tests/test_salary_slip_override.py` | không chuyển nguyên file (test upstream). Hành vi Miyano fork khẳng định: mẫu số theo lịch tuần, lễ trong mẫu số, vào/nghỉ giữa kỳ (đã có ở `test_working_days_invariance`, `tests/test_holiday_separation_e2e`), vắng trên ngày nghỉ tuần chỉ trừ khi bật cờ còn vắng ngày lễ luôn trừ (`TestAbsenceOnRestDayVersusPublicHoliday`), nghỉ không lương qua cuối tuần (`TestUnpaidLeaveAcrossWeekends`); bỏ phần chỉ đổi dữ liệu test (`get_no_of_days`, `custom_half_day_period` của `make_leave_application`, test India bỏ) | 09/12/2026 |
| A | `hrms/payroll/doctype/salary_slip/test_salary_slip_email.py` | 163 | 13 | `miyano_hrm/miyano_payroll/tests/test_salary_slip_email.py` | chép, `module` → `miyano_hrm.overrides.salary_slip`; thêm `TestEmailHooks` (đường dẫn whitelisted của `hrms` trỏ về app, chỉ POST) và `test_future_posting_date_holds_the_email` | 09/12/2026 |
| A | `hrms/payroll/doctype/salary_slip/test_working_days_invariance.py` | 155 | 13 | `miyano_hrm/miyano_payroll/tests/test_working_days_invariance.py` | chép, chỉ đổi đường dẫn import (AST trùng fork sau khi đổi) | 09/12/2026 |
| M | `hrms/payroll/doctype/salary_structure_assignment/salary_structure_assignment.json` | 5 | 5 | không chuyển | fork chỉ đổi `modified`, `row_format` | 09/12/2026 |
| M | `hrms/payroll/module_onboarding/payroll/payroll.json` | 4 | 15 | — | bỏ, theo upstream: fork bỏ liên kết tài liệu Frappe HR (nhãn hiệu); không đổi hành vi nghiệp vụ | 10/12/2026 |
| M | `hrms/payroll/print_format/salary_slip_standard/salary_slip_standard.json` | 16 | 13 | không chuyển | fork chỉ khác JSON xuất từ site: `default_print_language` `vi`, lề 0, vài cờ mặc định; `format_data` giữ nguyên. Production giữ bản ghi của fork: `modified` 2026-01-30 mới hơn JSON 15.64 (2018), `migrate` không nạp lại. Site mới dùng mẫu in mặc định `Phiếu lương MVL` (`setup_mvl`) | 09/12/2026 |
| M | `hrms/payroll/report/income_tax_deductions/income_tax_deductions.py` | 8 | 13 | `miyano_hrm/core_patches.py` | CorePatch `income_tax_deductions_execute`: cột PAN chỉ khi Employee có trường `pan_number`; test `test_salary_slip_override.TestIncomeTaxDeductionsPanColumn` | 09/12/2026 |
| M | `hrms/payroll/report/income_tax_deductions/test_income_tax_deductions.py` | 5 | 13 | `miyano_hrm/miyano_payroll/tests/test_salary_slip_override.py` | không chuyển nguyên file (test upstream); hành vi fork khẳng định (không có khoá `pan_number` khi Employee thiếu trường) viết lại thành `TestIncomeTaxDeductionsPanColumn` | 09/12/2026 |
| A | `hrms/payroll/report/mvl_salary_register/__init__.py` | 0 | 13 | `miyano_hrm/miyano_payroll/report/mvl_salary_register/__init__.py` | chép | 09/12/2026 |
| A | `hrms/payroll/report/mvl_salary_register/mvl_salary_register.js` | 169 | 13 | `miyano_hrm/miyano_payroll/report/mvl_salary_register/mvl_salary_register.js` | chép, `hrms.vn_payroll.salary_xlsx.download` → `miyano_hrm.miyano_payroll.salary_xlsx.download` | 09/12/2026 |
| A | `hrms/payroll/report/mvl_salary_register/mvl_salary_register.json` | 26 | 13 | `miyano_hrm/miyano_payroll/report/mvl_salary_register/mvl_salary_register.json` | chép, `module` → `Miyano Payroll` (Report của module `Payroll` trên production: patch module của Task 19) | 09/12/2026 |
| A | `hrms/payroll/report/mvl_salary_register/mvl_salary_register.py` | 146 | 13 | `miyano_hrm/miyano_payroll/report/mvl_salary_register/mvl_salary_register.py` | chép, chỉ đổi đường dẫn import (AST trùng fork sau khi đổi) | 09/12/2026 |
| A | `hrms/payroll/report/mvl_salary_register/test_mvl_salary_register.py` | 161 | 13 | `miyano_hrm/miyano_payroll/report/mvl_salary_register/test_mvl_salary_register.py` | chép, đổi import; lịch tuần mặc định trong savepoint | 09/12/2026 |
| A | `hrms/payroll/report/mvl_salary_register/test_salary_xlsx.py` | 395 | 13 | `miyano_hrm/miyano_payroll/report/mvl_salary_register/test_salary_xlsx.py` | chép, đổi import | 09/12/2026 |
| M | `hrms/payroll/workspace/payroll/payroll.json` | 14 | 17 | fixtures 04/12 (Q5) | chờ bản xuất 04/12: workspace thuộc fixtures 04/12 (Q5, spec 5.1); không tạo ở `miyano_hrm`, không sửa `miyano_workspace`. Phần fork sửa: mục 5.8.1 | chờ bản xuất 04/12 |
| M | `hrms/payroll/workspace/salary_payout/salary_payout.json` | 222 | 17 | fixtures 04/12 (Q5) | chờ bản xuất 04/12: workspace thuộc fixtures 04/12 (Q5, spec 5.1); không tạo ở `miyano_hrm`, không sửa `miyano_workspace`. Phần fork sửa: mục 5.8.1 | chờ bản xuất 04/12 |
| M | `hrms/payroll/workspace/tax_&_benefits/tax_&_benefits.json` | 95 | 17 | fixtures 04/12 (Q5) | chờ bản xuất 04/12: workspace thuộc fixtures 04/12 (Q5, spec 5.1); không tạo ở `miyano_hrm`, không sửa `miyano_workspace`. Phần fork sửa: mục 5.8.1 | chờ bản xuất 04/12 |
| A | `hrms/payroll_gate.py` | 275 | 13 | `miyano_hrm/miyano_payroll/payroll_gate.py` | chép, chỉ đổi đường dẫn import (AST trùng fork sau khi đổi); lệnh `bench execute` ghi ở README | 09/12/2026 |
| D | `hrms/public/images/frappe-hr-logo.png` | nhị phân | 17 | không chuyển | bỏ, theo Q1(a): dùng giao diện PWA và branding upstream (Task 18 gom danh sách thay đổi người dùng thấy) | 10/12/2026 |
| D | `hrms/public/images/frappe-hr-logo.svg` | 12 | 17 | không chuyển | bỏ, theo Q1(a): dùng giao diện PWA và branding upstream (Task 18 gom danh sách thay đổi người dùng thấy) | 10/12/2026 |
| A | `hrms/public/images/miyano-hr-logo.png` | nhị phân | 17 | không chuyển | bỏ, theo Q1(a): dùng giao diện PWA và branding upstream (Task 18 gom danh sách thay đổi người dùng thấy) | 10/12/2026 |
| M | `hrms/public/manifest/apple-icon-180.png` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-1125-2436.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-1136-640.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-1170-2532.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-1179-2556.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-1242-2208.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-1242-2688.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-1284-2778.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-1290-2796.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-1334-750.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-1536-2048.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-1620-2160.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-1668-2224.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-1668-2388.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-1792-828.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-2048-1536.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-2048-2732.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-2160-1620.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-2208-1242.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-2224-1668.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-2388-1668.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-2436-1125.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-2532-1170.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-2556-1179.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-2688-1242.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-2732-2048.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-2778-1284.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-2796-1290.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-640-1136.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-750-1334.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/apple-splash-828-1792.jpg` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/favicon-196.png` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| D | `hrms/public/manifest/frappe-hr-logo.svg` | 12 | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/manifest-icon-192.maskable.png` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `hrms/public/manifest/manifest-icon-512.maskable.png` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| A | `hrms/rebuild_attendance_from_checkin.py` | 231 | 8 | `miyano_hrm/miyano_timekeeping/rebuild_attendance_from_checkin.py` | chép, đổi import; `bench execute` mới ở docstring và README; `rebuild` tự gọi `core_patches.apply()` (job chấm công dùng bản vá `employee_checkin.py`) | 09/12/2026 |
| D | `hrms/regional/india/data/salary_components.json` | 44 | 15 | — | bỏ, theo upstream: mặc định chỉ chạy với công ty India; Miyano là công ty VN | 10/12/2026 |
| D | `hrms/regional/india/setup.py` | 266 | 15 | — | bỏ, theo upstream: mặc định chỉ chạy với công ty India | 10/12/2026 |
| D | `hrms/regional/india/utils.py` | 178 | 15 | — | bỏ, theo upstream: mặc định chỉ chạy với công ty India | 10/12/2026 |
| D | `hrms/regional/united_arab_emirates/setup.py` | 48 | 15 | — | bỏ, theo upstream: mặc định chỉ chạy với công ty UAE | 10/12/2026 |
| A | `hrms/seed_data/attendance_code.json` | 240 | 5 | `miyano_hrm/miyano_hrm/seed_data/attendance_code.json` | chép nguyên văn, không vào `fixtures`; hàm gieo `seed_master_data` (Task 7, nối vào `ensure_defaults`) | 09/12/2026 |
| A | `hrms/seed_data/leave_type.json` | 292 | 5 | `miyano_hrm/miyano_hrm/seed_data/leave_type.json` | chép nguyên văn, không vào `fixtures`; hàm gieo `seed_master_data` (Task 7, mã công là mỏ neo) | 09/12/2026 |
| M | `hrms/setup.py` | 2 | 15 | — | bỏ, theo upstream: fork chỉ bỏ `delete_company_fixtures` ở `before_uninstall` (regional); hrms gốc gọi nó, với công ty VN không có gì để xoá | 10/12/2026 |
| A | `hrms/setup_vn_defaults.py` | 153 | 5 | `miyano_hrm/miyano_hrm/setup_vn_defaults.py` | `ensure_defaults`, `check_fixture_master_data`, `fixture_names`, hằng `FIXTURE_CUSTOM_FIELDS`, `FIXTURE_PROPERTY_SETTERS`. Task 6: `warn_shifts_without_working_days`. Task 7: `seed_master_data`, `insert_seed`, `seed_records` (đọc `miyano_hrm/miyano_hrm/seed_data/`), `leave_types_without_code`, nối vào `ensure_defaults` (khoá `seeded`, `leave_types_without_code`), 10 tên mã công vào `FIXTURE_CUSTOM_FIELDS`. Task 12: `ensure_business_trip_defaults` (role `COO`, 6 Workflow State, 5 Workflow Action Master, chỉ tạo khi thiếu, không đọc/sửa/tạo Workflow, Q4), nối vào `ensure_defaults` (khoá `business_trip`), `Expense Claim-custom_business_trip` vào `FIXTURE_CUSTOM_FIELDS`. Bỏ phần `ensure_workflow` của fork | 09/12/2026 |
| A | `hrms/setup_vn_holiday.py` | 103 | 6 | `miyano_hrm/miyano_timekeeping/setup_vn_holiday.py` | chép, đổi import; đường dẫn `bench execute` mới ghi ở README | 09/12/2026 |
| A | `hrms/setup_vn_leave.py` | 174 | 11 | `miyano_hrm/miyano_timekeeping/setup_vn_leave.py` | chép nguyên thân hàm; không gắn hook (chạy tay mỗi năm, như fork); đường dẫn `bench execute` mới ghi ở docstring và README | 09/12/2026 |
| A | `hrms/skip_attendance_diag.py` | 252 | 8 | `miyano_hrm/miyano_timekeeping/skip_attendance_diag.py` | chép, đổi import; `bench execute` mới ở docstring và README; không gọi hàm `hrms` đã vá | 09/12/2026 |
| D | `hrms/subscription_utils.py` | 139 | 15 | `override_whitelisted_methods` -> `miyano_hrm/miyano_hrm/blocked_endpoints.py` | xong (đề xuất, chờ xác nhận Q-T15-1). Fork xoá module thuê bao SaaS. `update_erpnext_access` vô hại (chỉ chạy trên `*.frappehr.com`); `get_add_on_details` là endpoint `allow_guest` trả số nhân viên, nay bị chặn cho mọi người như production. Chi tiết ở `docs/cho-nguoi-dung.md` | 10/12/2026 |
| A | `hrms/tests/isolation.py` | 54 | 2 | `miyano_hrm/tests/isolation.py` | chuyển sang harness test của `miyano_hrm` (Task 2) | 10/12/2026 |
| A | `hrms/tests/test_backfill_attendance_codes.py` | 59 | 7 | `miyano_hrm/miyano_timekeeping/tests/test_backfill_attendance_codes.py` | chép; `test_dry_run_writes_nothing` đếm chênh lệch (site test có sẵn ngày công chưa mã) | 09/12/2026 |
| A | `hrms/tests/test_employee_identity_fields.py` | 48 | 5 | `miyano_hrm/tests/test_employee_identity_fields.py` | 3/4 test chuyển, thêm test meta; `test_tax_id_translated_to_mst` chuyển ở Task 17 (bản dịch có "Tax ID,Mã số thuế") | 10/12/2026 |
| A | `hrms/tests/test_flex_shift_payroll_gate.py` | 158 | 8,13 | `miyano_hrm/tests/test_flex_shift_payroll_gate.py` | chép cả file, đổi import; `TestLiveSalarySlipsAreUnmoved` dựng lịch tuần mặc định trong savepoint. Cổng đo dữ liệu thật của site: trên `miyano2` `TestEveryLiveDayKeepsItsPaidFraction` bỏ qua (không có ngày công có giờ vào/ra), 13 phiếu đã submit tính lại ra đúng số | 09/12/2026 |
| A | `hrms/tests/test_half_day_leave_other_half.py` | 389 | 7,11 | `miyano_hrm/tests/test_half_day_leave_other_half.py` | Task 7: 2 test bản ghi nhập tay (mục 5 của fork). Task 11: `setUp` của fork (ca `setup_shift_type` neo hôm nay, phân ca, hỏi khoá kỳ) và 11 test còn lại, `only_own_doc_events` (Task 16 thay bằng `use_fixed_approver(self, None)`). Không chuyển 3 test của patch `repair_half_day_leave_other_half_absent` (patch đã chạy trên production, spec mục 5.3). Task 13: `test_consistency_scan_flags_the_broken_day_and_clears_after_the_fix` (viết lại không qua patch: dựng ngày hỏng bằng tay như `damage_like_the_old_hourly_job`, sửa tay `half_day_status`) | 09/12/2026 |
| A | `hrms/tests/test_half_day_request_with_checkin.py` | 220 | 8 | `miyano_hrm/miyano_timekeeping/tests/test_employee_checkin_override.py` (Task 8); `miyano_hrm/tests/test_half_day_request_with_checkin.py` (Task 11) | Task 8: gộp lượt chấm chiều vào ngày nửa buổi của Yêu cầu chấm công (`TestHalfDayRequestThenCheckin`). Task 11: 6 test đầu của fork (mã công, số công, lương; cần đoạn `set_attendance_request_code` của CorePatch checkin). Task 13: 4 test ăn trưa. Task 14: 5 test giờ làm + `report_row`, `office_hours` | 09/12/2026 (đủ) |
| A | `hrms/tests/test_holiday_separation_e2e.py` | 171 | 6 | `miyano_hrm/tests/test_holiday_separation_e2e.py` | chép ở Task 13, đổi import; lịch tuần mặc định của công ty trong savepoint (bảng công dựng hàng cho mọi nhân viên của công ty) | 09/12/2026 |
| A | `hrms/tests/test_holiday_separation_migration.py` | 134 | 6 | không chuyển | test của patch `remove_weekly_off_from_holiday_list`, patch không chuyển | 09/12/2026 |
| A | `hrms/tests/test_isolation.py` | 32 | 2 | `miyano_hrm/tests/test_isolation.py` | chuyển sang harness test của `miyano_hrm` (Task 2) | 10/12/2026 |
| A | `hrms/tests/test_leave_on_public_holiday.py` | 114 | 6 | `miyano_hrm/tests/test_leave_on_public_holiday.py` | chép ở Task 13, đổi import | 09/12/2026 |
| A | `hrms/tests/test_manual_attendance_on_rest_day.py` | 115 | 6 | `miyano_hrm/tests/test_manual_attendance_on_rest_day.py` | chép ở Task 13, đổi import | 09/12/2026 |
| A | `hrms/tests/test_merge_mvl_payroll_settings.py` | 106 | 13 | không chuyển | patch `merge_mvl_payroll_settings` không chuyển; thay bằng `miyano_payroll/tests/test_settings.TestPayrollSettingsReadsMvlFields` (engine đọc tham số và hai bảng bậc từ Payroll Settings) | 09/12/2026 |
| A | `hrms/tests/test_payroll_gate.py` | 294 | 13 | `miyano_hrm/tests/test_payroll_gate.py` | chép, đổi import; lịch tuần mặc định trong savepoint cho `TestClassifierDelta`, `TestSimulatePayrollModeDelta` | 09/12/2026 |
| A | `hrms/tests/test_rebuild_attendance_from_checkin.py` | 85 | 8 | `miyano_hrm/miyano_timekeeping/tests/test_rebuild_attendance_from_checkin.py` | chép, đổi import; thêm `test_rebuild_applies_the_core_patches_itself` | 09/12/2026 |
| A | `hrms/tests/test_setup_vn_defaults.py` | 109 | 5 | `miyano_hrm/tests/test_setup_vn_defaults.py` | chuyển 5 test, thêm 4 test (hook, không ghi quyền/Workflow, hằng = bộ lọc, file gieo). Task 7: `test_reports_leave_types_without_any_attendance_code`, 5 test `TestSeedNeverOverwritesHrChoices`, thêm `test_ensure_defaults_seeds_master_data`. Task 12: 2 test Workflow/role của fork viết lại theo Q4 thành `TestBusinessTripDefaults` (4 test: `test_ensure_defaults_creates_no_workflow`, `test_ensure_defaults_creates_missing_states_and_actions_only`, `test_ensure_defaults_keeps_existing_workflow_flag`, `test_ensure_defaults_does_not_touch_existing_coo_role`) | 09/12/2026 |
| A | `hrms/tests/test_setup_vn_holiday.py` | 133 | 6 | `miyano_hrm/miyano_timekeeping/tests/test_setup_vn_holiday.py` | chép, đổi import | 09/12/2026 |
| A | `hrms/tests/test_setup_vn_leave.py` | 448 | 11 | `miyano_hrm/miyano_timekeeping/tests/test_setup_vn_leave.py` | chép, đổi import; seed `miyano_hrm/miyano_hrm/seed_data/leave_type.json`; `default_company()`; lịch tuần mặc định ở lớp có đơn nghỉ. `test_compensatory_leave_request_submits_and_credits_nghi_bu` (luôn `unittest.skip` ở fork) không chuyển, hành vi chốt ở `TestCompensatoryLeaveRequestStaysUnusable` | 09/12/2026 |
| A | `hrms/tests/test_skip_attendance_diag.py` | 133 | 8 | `miyano_hrm/miyano_timekeeping/tests/test_skip_attendance_diag.py` | chép, đổi import; nhân viên test bằng `test_employee` | 09/12/2026 |
| A | `hrms/tests/test_timekeeping_api_permissions.py` | 76 | 9 | `miyano_hrm/tests/test_timekeeping_api_permissions.py` | chép; lịch tuần mặc định trong savepoint; nhân viên tự dựng thay nhân viên Active của site; 2 test `recompute_lunch_flags` thêm ở Task 10 (hàm import `period_lock` trước khi kiểm vai trò) | 09/12/2026 |
| A | `hrms/tests/test_timekeeping_e2e.py` | 261 | 9 | `miyano_hrm/tests/test_timekeeping_e2e.py` | chép; `PerTestRollback` (job chấm công commit giữa chừng); lịch tuần mặc định trong savepoint; `TestPayrollDaysScenarios` thêm ở Task 13; `skip_if_period_locked` + hai lời gọi thêm ở Task 10 | 09/12/2026 |
| M | `hrms/tests/test_utils.py` | 19 | 6 | không chuyển | `set_work_calendar_defaults` dựng lịch mặc định cho site test của `hrms`; test của app tự dựng lịch bằng `work_calendar_fixture` trong savepoint | 09/12/2026 |
| A | `hrms/tests/test_vn_translations.py` | 48 | 17 | `miyano_hrm/tests/test_vn_translations.py` | viết lại cho nhà mới: đọc `miyano_hrm/translations/vi.csv`; thêm test chỉ giữ dòng khác `hrms/locale/vi.po`, `vi_backup.csv` đã bỏ, chuỗi chỉ miyano_hrm dịch ra tiếng Việt, miyano_hrm thắng hrms theo thứ tự cài của spec | 10/12/2026 |
| A | `hrms/tests/test_work_calendar_fixture.py` | 114 | 6 | `miyano_hrm/tests/test_work_calendar_fixture.py` | chép, đổi import | 09/12/2026 |
| A | `hrms/tests/test_work_calendar_integration.py` | 129 | 6 | `miyano_hrm/tests/test_work_calendar_integration.py` | chép, đổi import; hai endpoint override gọi qua `call_endpoint` (đúng đường `/api/method`) | 09/12/2026 |
| A | `hrms/tests/test_workspace_links.py` | 62 | 17 | `miyano_hrm/tests/` (chưa viết) | chờ bản xuất 04/12: phải chạy trên workspace fixtures 04/12 (nay chưa có trong `miyano_hrm`); không viết test bỏ qua | chờ bản xuất 04/12 |
| A | `hrms/tests/vn_test_utils.py` | 110 | 2 | `miyano_hrm/tests/vn_test_utils.py` | chuyển sang harness test của `miyano_hrm` (Task 2) | 10/12/2026 |
| A | `hrms/tests/work_calendar_fixture.py` | 165 | 6 | `miyano_hrm/tests/work_calendar_fixture.py` | harness, chép, đổi import | 09/12/2026 |
| M | `hrms/translations/bs.csv` | 2 | 17 | không chuyển | bỏ: fork chỉ xoá dòng "Install/Login to Frappe HR" (branding); theo Q1(a) dùng upstream | 10/12/2026 |
| M | `hrms/translations/de.csv` | 2 | 17 | không chuyển | bỏ: fork chỉ xoá dòng "Install/Login to Frappe HR" (branding); theo Q1(a) dùng upstream | 10/12/2026 |
| M | `hrms/translations/fa.csv` | 1 | 17 | không chuyển | bỏ: fork chỉ xoá dòng "Install/Login to Frappe HR" (branding); theo Q1(a) dùng upstream | 10/12/2026 |
| M | `hrms/translations/sv.csv` | 2 | 17 | không chuyển | bỏ: fork chỉ xoá dòng "Install/Login to Frappe HR" (branding); theo Q1(a) dùng upstream | 10/12/2026 |
| M | `hrms/translations/tr.csv` | 1 | 17 | không chuyển | bỏ: fork chỉ xoá dòng "Install/Login to Frappe HR" (branding); theo Q1(a) dùng upstream | 10/12/2026 |
| M | `hrms/translations/vi.csv` | 1740 | 17 | `miyano_hrm/miyano_hrm/translations/vi.csv` | 894 dòng của fork: BOM và dòng tiêu đề bảng tính `Column1,Column2` (bỏ, 10/12/2026), 117 trùng `hrms/locale/vi.po` 15.64 (bỏ), 776 giữ (636 khác bản upstream, 140 upstream chưa có chuỗi đó) | 10/12/2026 |
| M | `hrms/uninstall.py` | 11 | 15 | — | bỏ, theo upstream: chỉ thông báo tiếng Việt và email IT; không đổi hành vi | 10/12/2026 |
| M | `hrms/utils/holiday_list.py` | 16 | 6 | không chuyển | fork chỉ gỡ `get_holiday_dates_between` khi hết người gọi. Ở 15.64 người gọi là `ShiftType.get_dates_for_attendance` (Task 8) và `SalarySlip.get_holidays_for_employee` (Task 13), thay ở task đó; bản thân hàm không đổi nghĩa | 09/12/2026 |
| A | `hrms/vn_payroll/__init__.py` | 0 | 13 | `miyano_hrm/miyano_payroll/__init__.py` | có sẵn (module Task 2) | 09/12/2026 |
| A | `hrms/vn_payroll/lunch.py` | 431 | 13 | `miyano_hrm/miyano_payroll/lunch.py` | chuyển sớm ở Task 9: báo cáo chấm công tháng (`lunch_days_map`) và soát công (`lunch_flag_for_attendance`) gọi nó. Chép, đổi import (AST trùng fork); `recompute_lunch_flags` import `period_lock` nên chạy từ Task 10; nơi gọi khác (`Attendance.set_lunch_flag`, phiếu lương: Task 13; Yêu cầu chấm công, đơn nghỉ: Task 11; Công tác: Task 12). Lệnh `backfill_lunch_flags` ghi ở README | 09/12/2026 |
| A | `hrms/vn_payroll/mvl.py` | 170 | 13 | `miyano_hrm/miyano_payroll/mvl.py` | chép, chỉ đổi đường dẫn import (AST trùng fork sau khi đổi) | 09/12/2026 |
| A | `hrms/vn_payroll/probation_split.py` | 216 | 13 | `miyano_hrm/miyano_payroll/probation_split.py` | chép, chỉ đổi đường dẫn import (AST trùng fork sau khi đổi) | 09/12/2026 |
| A | `hrms/vn_payroll/salary_slip_hook.py` | 229 | 13 | `miyano_hrm/miyano_payroll/salary_slip_hook.py` | chép, chỉ đổi đường dẫn import (AST trùng fork sau khi đổi) | 09/12/2026 |
| A | `hrms/vn_payroll/salary_xlsx.py` | 541 | 13 | `miyano_hrm/miyano_payroll/salary_xlsx.py` | chép, chỉ đổi đường dẫn import (AST trùng fork sau khi đổi) | 09/12/2026 |
| A | `hrms/vn_payroll/settings.py` | 35 | 13 | `miyano_hrm/miyano_payroll/settings.py` | chép, chỉ đổi đường dẫn import (AST trùng fork sau khi đổi) | 09/12/2026 |
| A | `hrms/vn_payroll/setup_mvl.py` | 481 | 13 | `miyano_hrm/miyano_payroll/setup_mvl.py` | chép, chỉ đổi đường dẫn import (AST trùng fork sau khi đổi); `ensure_mvl_defaults` ở `after_install` và `after_migrate` như fork (13 Custom Field Salary Slip/SSA vẫn tạo bằng code, không vào fixtures). `after_install` đồng bộ fixtures của app trước (`setup_vn_defaults.sync_own_fixtures`): `install-app` chạy `after_install` trước `sync_fixtures`, mà tham số MVL nằm trên Custom Field của fixtures | 09/12/2026 |
| A | `hrms/vn_payroll/sheet_gate.py` | 151 | 13 | `miyano_hrm/miyano_payroll/sheet_gate.py` | chép, chỉ đổi đường dẫn import (AST trùng fork sau khi đổi) | 09/12/2026 |
| A | `hrms/vn_payroll/tests/test_lunch.py` | 200 | 13 | `miyano_hrm/miyano_payroll/tests/test_lunch.py` | chuyển sớm ở Task 9 cùng `lunch.py`; chép | 09/12/2026 |
| A | `hrms/vn_payroll/tests/test_mvl.py` | 210 | 13 | `miyano_hrm/miyano_payroll/tests/test_mvl.py` | chép, đổi import | 09/12/2026 |
| A | `hrms/vn_payroll/tests/test_packaging.py` | 171 | 13 | `miyano_hrm/miyano_payroll/tests/test_packaging.py` | chép, đổi import; `reload_doc` mẫu in theo module `miyano_payroll`; lịch tuần mặc định trong savepoint | 09/12/2026 |
| A | `hrms/vn_payroll/tests/test_payroll_roster.py` | 69 | 13 | `miyano_hrm/miyano_payroll/tests/test_payroll_roster.py` | đổi import; cấu trúc lương MVL + tài khoản phải trả mặc định của công ty thay bản phân bổ đầu tiên của site (site CI không có thì fork bỏ qua cả bộ) | 09/12/2026 |
| A | `hrms/vn_payroll/tests/test_probation_split.py` | 401 | 13 | `miyano_hrm/miyano_payroll/tests/test_probation_split.py` | chép, đổi import; lịch tuần mặc định trong savepoint | 09/12/2026 |
| A | `hrms/vn_payroll/tests/test_salary_slip_mvl.py` | 489 | 13 | `miyano_hrm/miyano_payroll/tests/test_salary_slip_mvl.py` | chép, đổi import; lịch tuần mặc định trong savepoint | 09/12/2026 |
| A | `hrms/vn_payroll/tests/test_settings.py` | 81 | 13 | `miyano_hrm/miyano_payroll/tests/test_settings.py` | đổi import; bỏ `reload_doc` (trường MVL là Custom Field); không chuyển `test_hr_manager_can_edit_payroll_settings` (quyền không chuyển, mục 7.4); `test_rates_must_be_fractions` gieo tham số trước và đòi đúng lỗi tỷ lệ; thêm `TestPayrollSettingsReadsMvlFields` | 09/12/2026 |
| A | `hrms/vn_payroll/tests/test_setup_mvl.py` | 142 | 13 | `miyano_hrm/miyano_payroll/tests/test_setup_mvl.py` | đổi import; bỏ `reload_doc`; `test_lunch_component_is_tax_exempt` xoá component có sẵn trong savepoint trước khi gieo (`miyano2` có sẵn một `Phụ cấp ăn trưa` chịu thuế) | 09/12/2026 |
| A | `hrms/vn_payroll/tests/test_sheet_gate.py` | 115 | 13 | `miyano_hrm/miyano_payroll/tests/test_sheet_gate.py` | chép, đổi import; lịch tuần mặc định trong savepoint | 09/12/2026 |
| D | `license.txt` | 561 | 15 | — | bỏ, theo upstream: fork xoá giấy phép GPL của Frappe; `miyano_hrm` có `license.txt` riêng | 10/12/2026 |
| M | `package.json` | 14 | 15 | — | bỏ, theo upstream: chỉ đổi thông tin tác giả, giấy phép, đường dẫn kho (nhãn hiệu) | 10/12/2026 |
| M | `pyproject.toml` | 8 | 15 | — | bỏ, theo upstream: chỉ đổi tác giả, mô tả, URL (nhãn hiệu); ràng buộc phiên bản Frappe/ERPNext nằm ở `miyano_hrm/pyproject.toml` | 10/12/2026 |
| M | `roster/public/favicon.png` | nhị phân | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| M | `roster/src/components/NavBar.vue` | 6 | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| D | `roster/src/icons/FrappeHRLogo.vue` | 29 | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| A | `roster/src/icons/MiyanoLogo.vue` | 8 | 18 | không chuyển | bỏ, theo Q1(a): branding (tên, logo, biểu tượng PWA/roster); dùng bản gốc, danh sách thay đổi ở mục N13 `docs/cho-nguoi-dung.md` | 10/12/2026 |
| A | `scripts/check_file_placement.py` | 209 | 21 | — | bỏ: công cụ dev của fork (hook pre-commit `file-placement`, đã bỏ ở dòng `.pre-commit-config.yaml`); fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| A | `scripts/tests/test_check_file_placement.py` | 181 | 21 | — | bỏ: test của công cụ dev `check_file_placement.py` của fork; fork giữ làm kho tra cứu (spec mục 6), không chép vào repo này | 10/12/2026 |
| M | `yarn.lock` | 2618 | 15 | — | bỏ, theo upstream: khoá phụ thuộc giao diện của fork; PWA theo upstream (Q1 chọn (a)) | 10/12/2026 |
<!-- /bang:files -->

## 3. Upstream sửa trùng file fork sửa (`v15.51.0` → `v15.64.12`)

File M thật của mục 2 mà upstream cũng đổi từ `v15.51.0` tới `v15.64.12`. Phần sửa của fork trên
các file này phải đọc lại trên code 15.64. `xoá ở 15.64` = upstream bỏ file (bản dịch `.csv` chuyển
sang `hrms/locale/*.po`).

| đường dẫn | dòng fork đổi thật | dòng upstream đổi | task |
|---|---|---|---|
| `hrms/translations/bs.csv` | 2 | xoá ở 15.64 | 17 |
| `hrms/translations/de.csv` | 2 | xoá ở 15.64 | 17 |
| `hrms/translations/fa.csv` | 1 | xoá ở 15.64 | 17 |
| `hrms/translations/sv.csv` | 2 | xoá ở 15.64 | 17 |
| `hrms/translations/tr.csv` | 1 | xoá ở 15.64 | 17 |
| `hrms/translations/vi.csv` | 1740 | xoá ở 15.64 | 17 |
| `hrms/hr/report/monthly_attendance_sheet/test_monthly_attendance_sheet.py` | 100 | 453 | 9 |
| `hrms/hr/doctype/attendance_request/test_attendance_request.py` | 59 | 349 | 11 |
| `hrms/payroll/doctype/salary_slip/test_salary_slip.py` | 291 | 334 | 13 |
| `hrms/hr/doctype/expense_claim/test_expense_claim.py` | 23 | 242 | 12 |
| `hrms/hr/doctype/attendance_request/attendance_request.py` | 90 | 201 | 11 |
| `hrms/hr/report/monthly_attendance_sheet/monthly_attendance_sheet.py` | 105 | 199 | 9 |
| `hrms/hr/doctype/leave_application/test_leave_application.py` | 137 | 187 | 11 |
| `hrms/hr/report/shift_attendance/test_shift_attendance.py` | 122 | 173 | 8 |
| `hrms/hr/doctype/employee_checkin/test_employee_checkin.py` | 160 | 143 | 8 |
| `hrms/hr/doctype/shift_type/test_shift_type.py` | 316 | 128 | 8 |
| `hrms/payroll/doctype/salary_slip/salary_slip.py` | 230 | 98 | 13 |
| `hrms/hr/doctype/leave_application/leave_application.py` | 72 | 91 | 6,11 |
| `hrms/hr/report/monthly_attendance_sheet/monthly_attendance_sheet.js` | 7 | 85 | 9 |
| `hrms/payroll/doctype/payroll_entry/payroll_entry.py` | 35 | 84 | 13 |
| `hrms/hr/doctype/shift_type/shift_type.py` | 85 | 80 | 8 |
| `hrms/hr/doctype/attendance/attendance.py` | 456 | 78 | 6,7 |
| `frontend/src/views/Login.vue` | 10 | 74 | 18 |
| `hrms/api/__init__.py` | 24 | 62 | 6 |
| `hrms/hr/utils.py` | 11 | 61 | 8 |
| `hrms/hr/doctype/employee_advance/test_employee_advance.py` | 12 | 38 | 12 |
| `hrms/hr/doctype/full_and_final_statement/test_full_and_final_statement.py` | 8 | 29 | 15 |
| `frontend/src/views/leave/Form.vue` | 38 | 20 | 18 |
| `hrms/setup.py` | 2 | 17 | 15 |
| `hrms/payroll/doctype/salary_structure_assignment/salary_structure_assignment.json` | 5 | 16 | 5 |
| `hrms/tests/test_utils.py` | 19 | 14 | 6 |
| `hrms/hooks.py` | 303 | 13 | 5-17 |
| `hrms/payroll/doctype/bulk_salary_structure_assignment/test_bulk_salary_structure_assignment.py` | 16 | 12 | 15 |
| `hrms/hr/doctype/shift_type/shift_type.json` | 8 | 11 | 5 |
| `pyproject.toml` | 8 | 11 | 15 |
| `hrms/hr/doctype/attendance_request/attendance_request.json` | 13 | 10 | 5 |
| `frontend/src/components/InstallPrompt.vue` | 4 | 6 | 18 |
| `hrms/hr/doctype/attendance_request/attendance_request.js` | 20 | 5 | 11 |
| `frontend/src/components/AttendanceRequestItem.vue` | 2 | 4 | 18 |
| `frontend/src/components/BaseLayout.vue` | 2 | 4 | 18 |
| `hrms/hr/doctype/attendance/attendance.json` | 11 | 4 | 5 |
| `hrms/hr/doctype/employee_checkin/employee_checkin.py` | 115 | 4 | 8 |
| `hrms/patches.txt` | 16 | 4 | 19 |
| `hrms/hr/doctype/expense_claim/expense_claim.json` | 42 | 3 | 5 |
| `hrms/payroll/print_format/salary_slip_standard/salary_slip_standard.json` | 16 | 3 | 13 |
| `.pre-commit-config.yaml` | 11 | 2 | 15 |
| `hrms/hr/doctype/compensatory_leave_request/compensatory_leave_request.py` | 13 | 2 | 11 |
| `hrms/hr/doctype/employee_checkin/employee_checkin.js` | 39 | 2 | 8 |
| `frontend/vite.config.js` | 7 | 1 | 18 |

## 4. Holiday List (spec mục 5.8)

Hàm trong `hrms` `v15.64.12` đọc Holiday List: **48** = 19 fork đã vá + 28 chưa vá + 1 mới ở 15.64.

**Cách đếm** (`holiday_readers` trong script):

- Quét mọi file `.py` trong `hrms/` của bản upstream, trừ test và `hrms/patches/`.
- Một hàm được tính nếu nó (1) tự đọc bảng `Holiday`/`Holiday List` (`frappe.get_all`, `get_value`,
  `qb.DocType`… với tên DocType đó, hoặc SQL có `tabHoliday`), (2) gọi `is_holiday` hoặc
  `get_holiday_list_for_employee` của `erpnext`, hoặc (3) gọi một hàm đã được tính mà tên có chữ
  `holiday` (`get_holidays_for_employee`, `get_holiday_dates_for_employee`, `add_holidays`…). Không
  lan qua hàm không mang tên `holiday`.
- `fork đã vá`: thân hàm ở `0c2e5de` khác `v15.51.0` (so `ast.dump`, bỏ qua comment), hoặc fork
  bỏ hàm. Hàm fork có sửa nhưng không đụng phần ngày nghỉ được xếp lại `chưa vá` bằng tay
  (`HOLIDAY_STATUS_OVERRIDES`, lý do ở cột `cách`).
- `mới ở 15.64`: `v15.51.0` chưa có hàm, hoặc hàm chưa đọc Holiday List.
- Task của hàm đã vá theo danh sách Nguồn của plan: lớp `ShiftType` ở Task 8, `SalarySlip` ở Task 13,
  `EmployeeBoardingController` ở Task 15, không chỉ Task 6 và 11.
- Hàm `chưa vá`: giữ hành vi production, không vá. Cột `cách` ghi khi dữ liệu ngày nghỉ của hàm đi qua
  một hàm đã vá (task của hàm kia vá thì hàm này theo). Dòng `chưa vá` do script viết trọn; muốn đổi
  thì sửa `HOLIDAY_STATUS_OVERRIDES`.

<!-- bang:holiday -->
| file | hàm | đọc qua | fork | task | đích | cách | xong |
|---|---|---|---|---|---|---|---|
| `hrms/api/__init__.py` | `get_attendance_calendar_events` | `get_holidays_for_calendar` | chưa vá | — | giữ hành vi production, ngoài phạm vi | đi theo `get_holidays_for_calendar` (đã vá) | không cần |
| `hrms/api/__init__.py` | `get_holidays_for_calendar` | trực tiếp; `get_holiday_list_for_employee` | fork đã vá | 6 | `miyano_hrm/core_patches.py` | CorePatch `api_get_holidays_for_calendar` → `non_working_days_between`; test `test_work_calendar_integration.TestCalendarEndpoints`, `test_holiday_list_readers.TestPwaAttendanceCalendar` | xong |
| `hrms/api/__init__.py` | `get_holidays_for_employee` | trực tiếp; `get_holiday_list_for_employee` | fork đã vá | 6 | `miyano_hrm/miyano_timekeeping/work_calendar_api.py` | `override_whitelisted_methods` (chỉ PWA gọi qua HTTP) → `holiday_list_for(employee, today)`, giữ kiểm quyền 15.64; test `TestUpcomingHolidays`, mã băm hàm gốc `OVERRIDDEN_UPSTREAM` | xong |
| `hrms/api/roster.py` | `get_events` | `get_holidays` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/api/roster.py` | `get_holidays` | trực tiếp; `get_holiday_list_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/controllers/employee_boarding_controller.py` | `EmployeeBoardingController.create_task_and_notify_user` | `get_holiday_list` | chưa vá | — | giữ hành vi production, ngoài phạm vi | fork chỉ sửa mô tả task (`activity_name`), không sửa phần ngày nghỉ | không cần |
| `hrms/controllers/employee_boarding_controller.py` | `EmployeeBoardingController.get_holiday_list` | `get_holiday_list_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/controllers/employee_boarding_controller.py` | `EmployeeBoardingController.get_task_dates` | `update_if_holiday` | chưa vá | — | giữ hành vi production, ngoài phạm vi | đi theo `EmployeeBoardingController.update_if_holiday` (đã vá) | không cần |
| `hrms/controllers/employee_boarding_controller.py` | `EmployeeBoardingController.update_if_holiday` | `is_holiday` | fork đã vá | 15 | `miyano_hrm/overrides/employee_boarding.py` | lớp con `MiyanoEmployeeOnboarding`, `MiyanoEmployeeSeparation` (mixin): `is_holiday` → `work_schedule.is_working_day` của nhân viên, đơn chưa gắn nhân viên giữ `is_holiday(holiday_list)`; test `test_employee_boarding_override.TestTaskDatesFollowTheWorkWeek` | xong |
| `hrms/controllers/employee_reminders.py` | `send_advance_holiday_reminders` | `get_holidays_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/controllers/employee_reminders.py` | `send_reminders_in_advance_monthly` | `send_advance_holiday_reminders` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/controllers/employee_reminders.py` | `send_reminders_in_advance_weekly` | `send_advance_holiday_reminders` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/hr/doctype/attendance/attendance.py` | `add_holidays` | `get_holidays_for_employee` | fork đã vá | 6 | `miyano_hrm/core_patches.py` | CorePatch `attendance_add_holidays` → nghỉ tuần + lễ, tên "Ngày nghỉ"/"Holiday"; test `TestCalendarEndpoints.test_desk_*` | xong |
| `hrms/hr/doctype/attendance/attendance.py` | `get_events` | `add_holidays` | chưa vá | — | giữ hành vi production, ngoài phạm vi | đi theo `add_holidays` (đã vá) | không cần |
| `hrms/hr/doctype/attendance/attendance.py` | `get_unmarked_days` | `get_holiday_dates_for_employee` | fork đã vá | 6 | `miyano_hrm/miyano_timekeeping/work_calendar_api.py` | `override_whitelisted_methods` (chỉ `attendance_list.js` gọi qua HTTP) → `non_working_days_between`, giữ kiểm quyền 15.64; test `TestMarkAttendanceSuggestions`, `TestUnmarkedDaysEndpoint` | xong |
| `hrms/hr/doctype/attendance_request/attendance_request.py` | `AttendanceRequest.get_attendance_warnings` | `is_holiday` | fork đã vá | 11 | `miyano_hrm/overrides/attendance_request.py` | lớp con `MiyanoAttendanceRequest` (bản fork): `is_holiday` → `not work_schedule.is_working_day`; test `test_the_form_warns_that_the_weekend_is_skipped` | 09/12/2026 |
| `hrms/hr/doctype/attendance_request/attendance_request.py` | `AttendanceRequest.get_shifts_by_date` | `is_holiday` | mới ở 15.64 | 11 | `miyano_hrm/overrides/attendance_request.py` | lớp con: thân 15.64 chép (mã băm ghim), `is_holiday` → `not work_schedule.is_working_day` như hai chỗ fork đã vá; ngày có đơn nghỉ theo `blocked_by_leave`; test `test_request_spanning_weekend_skips_rest_days` (+ ca sáu ngày, ngày lễ, tick gồm ngày nghỉ) | 09/12/2026 |
| `hrms/hr/doctype/attendance_request/attendance_request.py` | `AttendanceRequest.should_mark_attendance` | `is_holiday` | fork đã vá | 11 | `miyano_hrm/overrides/attendance_request.py` | lớp con (bản fork): `is_holiday` → `not work_schedule.is_working_day`; test `test_request_spanning_weekend_skips_rest_days` | 09/12/2026 |
| `hrms/hr/doctype/compensatory_leave_request/compensatory_leave_request.py` | `CompensatoryLeaveRequest.validate` | `validate_holidays` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/hr/doctype/compensatory_leave_request/compensatory_leave_request.py` | `CompensatoryLeaveRequest.validate_holidays` | `get_holiday_dates_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/hr/doctype/daily_work_summary_group/daily_work_summary_group.py` | `trigger_emails` | `is_holiday` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/hr/doctype/leave_application/leave_application.py` | `LeaveApplication.create_leave_ledger_entry` | `get_holiday_list_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/hr/doctype/leave_application/leave_application.py` | `LeaveApplication.create_ledger_entry_for_intermediate_allocation_expiry` | `get_holiday_list_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/hr/doctype/leave_application/leave_application.py` | `LeaveApplication.create_separate_ledger_entries` | `get_holiday_list_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/hr/doctype/leave_application/leave_application.py` | `LeaveApplication.update_attendance` | `get_holiday_dates_for_employee` | fork đã vá | 11 | `miyano_hrm/overrides/leave_application.py` | lớp con `MiyanoLeaveApplication` (bản fork): `get_holiday_dates_for_employee` → `work_schedule.non_working_days_between`; test `test_leave_spanning_a_weekend_marks_only_working_days` | 09/12/2026 |
| `hrms/hr/doctype/leave_application/leave_application.py` | `LeaveApplication.validate_applicable_after` | `get_holidays` | chưa vá | — | giữ hành vi production, ngoài phạm vi | đi theo `get_holidays` (đã vá) | không cần |
| `hrms/hr/doctype/leave_application/leave_application.py` | `add_holidays` | trực tiếp; `get_holiday_list_for_employee` | fork đã vá | 6 | `miyano_hrm/core_patches.py` | CorePatch `leave_application_add_holidays` → nghỉ tuần + lễ; test `TestLeaveDays.test_leave_calendar_shows_rest_days_and_names_holidays` | xong |
| `hrms/hr/doctype/leave_application/leave_application.py` | `get_events` | `add_holidays` | chưa vá | — | giữ hành vi production, ngoài phạm vi | đi theo `add_holidays` (đã vá) | không cần |
| `hrms/hr/doctype/leave_application/leave_application.py` | `get_holidays` | trực tiếp; `get_holiday_list_for_employee` | fork đã vá | 6 | `miyano_hrm/core_patches.py` | CorePatch `leave_application_get_holidays` → `len(non_working_days_between)`, bỏ qua `holiday_list` như fork; test `TestLeaveDays.test_leave_spanning_weekend_excludes_rest_days` (T6→T2 = 2 ngày) | xong |
| `hrms/hr/doctype/leave_application/leave_application.py` | `get_number_of_leave_days` | `get_holidays` | chưa vá | — | giữ hành vi production, ngoài phạm vi | đi theo `get_holidays` (đã vá) | không cần |
| `hrms/hr/doctype/shift_type/shift_type.py` | `ShiftType.get_dates_for_attendance` | `get_holiday_dates_between`; `get_holiday_list` | fork đã vá | 8 | `miyano_hrm/overrides/shift_type.py` | lớp con `MiyanoShiftType`: ngày không chấm vắng = `non_working_days_between` (nghỉ tuần theo ca + lễ); test `TestRestDaysAreNotAbsent` (`test_auto_attendance_does_not_mark_rest_day_absent`, `test_dates_for_absent_marking_are_only_working_days`), `TestPublicHolidayIsNotAbsent` | xong |
| `hrms/hr/doctype/shift_type/shift_type.py` | `ShiftType.get_holiday_list` | `get_holiday_list_for_employee` | fork đã vá | 8 | `miyano_hrm/overrides/shift_type.py` | fork xoá hàm vì hết người gọi; `MiyanoShiftType` không gọi nữa (hai người gọi đã thay), hàm gốc để nguyên, mã băm ghim ở `test_shift_type_override.UPSTREAM_METHODS` | xong |
| `hrms/hr/doctype/shift_type/shift_type.py` | `ShiftType.should_mark_attendance` | `get_holiday_list`; `is_holiday` | fork đã vá | 8 | `miyano_hrm/overrides/shift_type.py` | lớp con: `mark_auto_attendance_on_holidays` → True, còn lại `work_schedule.is_working_day`; test `test_checkins_on_a_rest_day_are_kept_but_make_no_attendance`, `test_a_shift_that_marks_holidays_still_marks_a_rest_day_checkin`. Khoá kỳ ở đầu hàm (Task 10, `test_should_mark_attendance_says_no_inside_a_locked_period`) | xong |
| `hrms/hr/doctype/upload_attendance/upload_attendance.py` | `get_data` | `get_holiday_list_for_employee`; `get_holidays_for_employees` | fork đã vá | 6 | `miyano_hrm/core_patches.py` | CorePatch `upload_attendance_get_data` (khoá theo nhân viên); test `TestUploadAttendanceTemplate` | xong |
| `hrms/hr/doctype/upload_attendance/upload_attendance.py` | `get_holidays_for_employees` | `get_holiday_dates_for_employee`; `get_holiday_list_for_employee` | fork đã vá | 6 | `miyano_hrm/core_patches.py` | CorePatch `upload_attendance_get_holidays_for_employees` → `{nhân viên: non_working_days_between}`; test `TestMarkAttendanceSuggestions.test_upload_*` | xong |
| `hrms/hr/report/employees_working_on_a_holiday/employees_working_on_a_holiday.py` | `get_data` | trực tiếp; `get_holiday_list_for_employee` | fork đã vá | 6 | `miyano_hrm/core_patches.py` | CorePatch `employees_working_on_a_holiday_get_data` (+ `get_columns`: cột "Loại ngày"); test `TestWorkingOnOffDaysReport`, `TestEmployeesWorkingOnAHoliday` | xong |
| `hrms/hr/report/monthly_attendance_sheet/monthly_attendance_sheet.py` | `get_data` | `get_holiday_map` | chưa vá | — | giữ hành vi production, ngoài phạm vi | fork chỉ thêm `net_hours_map`, không sửa phần ngày nghỉ | không cần |
| `hrms/hr/report/monthly_attendance_sheet/monthly_attendance_sheet.py` | `get_holiday_map` | trực tiếp | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/hr/utils.py` | `get_holiday_dates_for_employee` | `get_holidays_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/hr/utils.py` | `get_holidays_for_employee` | trực tiếp; `get_holiday_list_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/payroll/doctype/employee_benefit_application/employee_benefit_application.py` | `get_max_benefits_remaining` | `get_holiday_dates_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/payroll/doctype/payroll_entry/payroll_entry.py` | `PayrollEntry.get_employees_with_unmarked_attendance` | `get_holidays_count` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/payroll/doctype/payroll_entry/payroll_entry.py` | `PayrollEntry.get_holidays_count` | trực tiếp | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/payroll/doctype/payroll_period/payroll_period.py` | `get_payroll_period_days` | `get_holiday_dates_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/payroll/doctype/salary_slip/salary_slip.py` | `SalarySlip.get_holidays_for_employee` | `get_holiday_dates_between`; `get_holiday_list_for_employee` | fork đã vá | 13 | `miyano_hrm/overrides/salary_slip.py` | lớp con `MiyanoSalarySlip` (bản fork): ngày không phải đi làm = `non_working_days_between` (nghỉ tuần theo ca + lễ), nhớ theo phiếu; mã băm hàm gốc ghim; test `test_salary_slip_override.TestUnpaidLeaveAcrossWeekends`, `test_working_days_invariance` | xong |
| `hrms/payroll/doctype/salary_slip/salary_slip.py` | `SalarySlip.get_payment_days` | `get_holidays_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | đi theo `SalarySlip.get_holidays_for_employee` (đã vá) | không cần |
| `hrms/payroll/doctype/salary_slip/salary_slip.py` | `SalarySlip.get_working_days_details` | `get_holidays_for_employee` | fork đã vá | 13 | `miyano_hrm/overrides/salary_slip.py` | lớp con: thân 15.64 (= 15.51) chép, bản ghi nghỉ/vắng chỉ bỏ qua trên ngày nghỉ TUẦN (`get_rest_days_for_employee`), ngày lễ vẫn trừ; mẫu số đặt lại ở `salary_slip_hook.set_working_days`; test `TestAbsenceOnRestDayVersusPublicHoliday`, `tests/test_leave_on_public_holiday` | xong |
| `hrms/utils/holiday_list.py` | `get_holiday_dates_between` | trực tiếp | fork đã vá | 6 | không vá | fork chỉ gỡ hàm khi hết người gọi; hàm không đổi nghĩa. Người gọi ở 15.64: `ShiftType.get_dates_for_attendance` (Task 8), `SalarySlip.get_holidays_for_employee` (Task 13) | xong (không cần vá) |
<!-- /bang:holiday -->

<!-- viet-tay: script giu nguyen moi thu tu dong nay tro xuong -->

## 5. Cloud (viết tay)

> Viết tay ngày 09/12/2026 ở Task 3, đọc từ `$KK` (`/home/miyano/frappe-bench/apps/hrms/docs/kiem_ke_cloud/`, chỉ
> đọc): kiểm kê 30/11 (`kiem_ke_miyano_20261130_1509.json`, có cột `_origin` "code" / "tạo tay") và bản lấy
> cấu hình 04/12 (`miyano_20261204_1708/`). Trên DocType nhân sự, Custom Field, Property Setter, Workflow, script
> và workspace của hai bản trùng nhau; 04/12 chỉ thêm một Server Script trên Sales Order. Mục này chỉ ghi tên cấu
> hình và số đếm. Một Server Script có tên riêng của một người trong tên: ghi là `‹tên người›`.
>
> Script không sinh lại mục này (dữ liệu nằm ngoài repo và có thông tin cá nhân). Muốn đo lại thì đọc `$KK` theo
> cùng quy tắc dưới đây.

**DocType nhân sự** (172) = 159 DocType có JSON trong `hrms` ở fork `0c2e5de`, cộng 10 DocType tạo tay module `HR`
(6 bếp ăn, Employment Contract, Daily Uniform 5S Check, Document Record, Clinical Procedure Template), cộng Employee,
Department, Designation (spec mục 5.1, Q3).

**Chủ dự kiến:**

- `fixtures fork`: `miyano_hrm/fixtures/` (spec mục 5.3), Task 5. Công cụ 04/12 phải loại khỏi `custom/*.json`.
- `code fork`: tạo bằng code của fork ở `after_migrate` (`setup_mvl`), chuyển ở Task 13.
- `custom/*.json` luồng 04/12: tạo tay trên cloud, công cụ 04/12 xuất vào module `Miyano HRM`. Task 16 kiểm không
  trùng fixtures fork.
- `fixtures` luồng 04/12: script, workspace công cụ 04/12 xuất vào `miyano_hrm`.
- `RBAC`: `miyano_erp/access` ghi (ma trận `permlevel`, `config.json`, Workflow `WF-*`). `miyano_hrm` không tạo.
- `hrms gốc`: code `hrms` upstream tự tạo (`setup.py`, HR Settings, Payroll Settings). Không app Miyano nào sở hữu.
- `giữ trong DB`: Frappe tạo khi người dùng đổi cài đặt trên giao diện (List View Settings, Document Naming
  Settings, mẫu in mặc định), `_origin` là "code / hệ thống". Kế hoạch 04/12 loại mọi Property Setter loại này khỏi
  `custom/*.json`, nên không app nào sinh lại. Production giữ nguyên vì `migrate` không xoá.
- `bỏ`: không đưa vào app nào.

### 5.1 Tổng

| loại | số trên DocType nhân sự | chia theo chủ dự kiến |
|---|---|---|
| Custom Field | 110 (77 trên DocType `hrms`, 33 trên Employee/Department/Designation) | fixtures fork 29 (thêm `custom_had_lunch` chưa deploy), code fork 12, `custom/*.json` 11, RBAC 11, hrms gốc 25, bỏ 22 |
| Property Setter | 133 (106 trên DocType `hrms`, 27 trên Employee/Department) | fixtures fork 1, code fork 1, `custom/*.json` 8, RBAC 66, hrms gốc 6, giữ trong DB 47, bỏ 4 |
| Custom DocPerm | 587 dòng trên 107 DocType (toàn site 2.578) | RBAC |
| Workflow | 12, đều tắt | RBAC 11 (`WF-*`); "Cong Tac Approval" giữ trong DB |
| Server Script | 20 (14 bật) | fixtures 04/12; 5 cái đã viết thành code: Task 16 |
| Client Script | 4 (2 bật) | fixtures 04/12; 2 cái đã viết thành code: Task 16 |
| Workspace | 13 | fixtures 04/12 (Q5); 11 cái còn ở `miyano_workspace`: Task 17 |

### 5.2 Custom Field

| DocType | trường | số | trên cloud | chủ dự kiến | task | xong |
|---|---|---|---|---|---|---|
| Attendance | `custom_afternoon_code`, `custom_attendance_code`, `custom_auto_filled`, `custom_lunch`, `custom_lunch_kept`, `custom_lunch_override`, `custom_morning_code`, `custom_work_credit` | 8 | code | fixtures fork | 7 (từ 5) | 09/12/2026 |
| Attendance Request | `custom_half_day_session` | 1 | code | fixtures fork | 5 | 09/12/2026 |
| Attendance Request | `custom_approver` | 1 | code | fixtures fork; cũng có trong `tuy_bien.json` của `miyano_erp` | 5 | 09/12/2026 (mục 7.6) |
| Employee | `custom_auto_lunch_when_exempt`, `custom_citizen_id`, `custom_exempt_from_checkin`, `custom_exempt_from_checkin_from`, `custom_social_insurance_no` | 5 | code | fixtures fork | 5 | 09/12/2026 |
| Employee Checkin | `custom_outside_reason`, `custom_outside_schedule` | 2 | code | fixtures fork | 5 | 09/12/2026 |
| Expense Claim | `custom_business_trip` | 1 | code | fixtures fork | 12 (từ 5) | 09/12/2026 |
| Leave Application | `custom_half_day_period`, `custom_leave_reason` | 2 | code | fixtures fork | 5 | 09/12/2026 |
| Leave Application | `custom_attendance_code` | 1 | code | fixtures fork | 7 (từ 5) | 09/12/2026 |
| Leave Type | `custom_attendance_code` | 1 | code | fixtures fork | 7 (từ 5) | 09/12/2026 |
| Shift Type | `custom_flex_band_minutes`, `custom_flexible_shift`, `custom_lunch_end`, `custom_lunch_start`, `custom_min_work_hours`, `custom_split_half_day`, `custom_working_days` | 7 | code | fixtures fork | 5 | 09/12/2026 |
| Salary Slip | `custom_coefficient`, `custom_dependents_slip`, `custom_lunch_days`, `custom_mvl_section`, `custom_salary_type` | 5 | code | code fork (`setup_mvl.ensure_custom_fields`) | 13 | 09/12/2026: `miyano_payroll/setup_mvl.py`, `after_install` + `after_migrate`. Code của fork còn tạo trường thứ 6 `custom_lunch_kept_days`, nhưng chỉ khi site chưa có hai trường mốc của guard: production đã có nên không bao giờ tạo (lỗi có sẵn của fork, `cho-nguoi-dung.md` N10); site mới có đủ 6 |
| Salary Structure Assignment | `custom_bhxh_salary`, `custom_dependents`, `custom_is_resident`, `custom_lunch_days_override`, `custom_mvl_section`, `custom_register_personal_deduction`, `custom_salary_type` | 7 | code | code fork (`setup_mvl.ensure_custom_fields`) | 13 | 09/12/2026: `miyano_payroll/setup_mvl.py`; mô tả đồng bộ mỗi `migrate` (`sync_field_descriptions`) |
| Department | `custom_truong_bo_phan` | 1 | tạo tay | `custom/*.json` luồng 04/12; cũng có trong `tuy_bien.json` của `miyano_erp` | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Employee | `custom_employee_code`, `custom_exclude_from_attendance_sheet` | 2 | tạo tay | `custom/*.json` luồng 04/12; cũng có trong `tuy_bien.json` của `miyano_erp` | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Expense Claim | `custom_bank`, `custom_nguoi_yeu_cau`, `custom_ten_nguoi_yeu_cau` | 3 | tạo tay | `custom/*.json` luồng 04/12; cũng có trong `tuy_bien.json` của `miyano_erp` | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Travel Request | `custom_công_tác_tại_`, `custom_department`, `custom_designation`, `custom_fromdate_`, `custom_todate` | 5 | tạo tay | `custom/*.json` luồng 04/12; cũng có trong `tuy_bien.json` của `miyano_erp` | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| 11 DocType | `workflow_state` trên Attendance Request, Compensatory Leave Request, Employee Advance, Employee Promotion, Employee Transfer, Expense Claim, Job Offer, Leave Application, Payroll Entry, Salary Structure Assignment, Shift Request | 11 | code | RBAC (Workflow `WF-*` tạo) | 16 | RBAC — ngoài `miyano_hrm`; Task 16 kiểm bằng `test_single_owner` |
| Department | `approvers`, `column_break_9`, `expense_approvers`, `leave_approvers`, `leave_block_list`, `payroll_cost_center`, `section_break_4`, `shift_request_approver` | 8 | code | hrms gốc (`setup.py`) | — | không cần |
| Designation | `appraisal_template`, `required_skills_section`, `skills` | 3 | code | hrms gốc (`setup.py`) | — | không cần |
| Employee | `approvers_section`, `column_break_45`, `default_shift`, `employment_type`, `expense_approver`, `grade`, `health_insurance_no`, `health_insurance_provider`, `health_insurance_section`, `job_applicant`, `leave_approver`, `payroll_cost_center`, `salary_cb`, `shift_request_approver` | 14 | code | hrms gốc (`setup.py`) | — | không cần |
| Clinical Procedure Template | 20 trường `custom_*` tạo tay | 20 | tạo tay | bỏ (luồng 04/12 bỏ DocType này) | 16 | bỏ: không có gì để chuyển (luồng 04/12 bỏ DocType này) |
| Shift Type | `custom_half_day_grace_minutes`, `custom_half_day_min_fraction` | 2 | tạo tay | bỏ (trường mồ côi, fork đã bỏ ở `4bc2c60`) | 16 | bỏ: không có gì để chuyển (trường mồ côi, fork đã bỏ ở `4bc2c60`) |
| Attendance Request | `custom_had_lunch` | 0 | chưa có (thuộc 31 commit chưa deploy) | fixtures fork | 5 | 09/12/2026 |

### 5.3 Property Setter

| DocType | Property Setter (`trường-thuộc tính`) | số | trên cloud | chủ dự kiến | task | xong |
|---|---|---|---|---|---|---|
| Attendance Request | `reason-options` | 1 | tạo tay | fixtures fork | 5 | 09/12/2026 |
| Salary Slip | `main-default_print_format` | 1 | code / hệ thống | code fork (`setup_mvl`) | 13 | 09/12/2026: `setup_mvl.ensure_default_print_format` (`Phiếu lương MVL`) |
| Expense Claim | `employee_name-in_list_view`, `main-field_order`, `posting_date-in_list_view`, `total_amount_reimbursed-in_list_view`, `total_claimed_amount-in_list_view` | 5 | tạo tay | `custom/*.json` luồng 04/12; cũng có trong `tuy_bien.json` của `miyano_erp` | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Leave Allocation | `total_leaves_allocated-read_only` | 1 | tạo tay | `custom/*.json` luồng 04/12 | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Shift Location | `fetch_geolocation-hidden` | 1 | tạo tay | `custom/*.json` luồng 04/12; cũng có trong `tuy_bien.json` của `miyano_erp` | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Travel Request | `main-field_order` | 1 | tạo tay | `custom/*.json` luồng 04/12; cũng có trong `tuy_bien.json` của `miyano_erp` | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Additional Salary | `amount-permlevel` | 1 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 | RBAC — ngoài `miyano_hrm`; Task 16 kiểm bằng `test_single_owner` |
| Business Trip | `approver_coo-reqd` | 1 | code / hệ thống | RBAC (`config.json`) | 16 | RBAC — ngoài `miyano_hrm`; Task 16 kiểm bằng `test_single_owner` |
| Employee | `bank_ac_no-permlevel`, `bank_name-permlevel`, `ctc-permlevel`, `iban-permlevel`, `salary_currency-permlevel`, `salary_mode-permlevel` | 6 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 | RBAC — ngoài `miyano_hrm`; Task 16 kiểm bằng `test_single_owner` |
| Employee | `create_user_permission-default`, `expense_approver-reqd`, `leave_approver-reqd` | 3 | code / hệ thống | RBAC (`config.json`) | 16 | RBAC — ngoài `miyano_hrm`; Task 16 kiểm bằng `test_single_owner` |
| Employee Incentive | `incentive_amount-permlevel` | 1 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 | RBAC — ngoài `miyano_hrm`; Task 16 kiểm bằng `test_single_owner` |
| Employee Promotion | `current_ctc-permlevel`, `revised_ctc-permlevel` | 2 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 | RBAC — ngoài `miyano_hrm`; Task 16 kiểm bằng `test_single_owner` |
| Full and Final Statement | `payables-permlevel`, `receivables-permlevel`, `total_asset_recovery_cost-permlevel`, `total_payable_amount-permlevel`, `total_receivable_amount-permlevel` | 5 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 | RBAC — ngoài `miyano_hrm`; Task 16 kiểm bằng `test_single_owner` |
| Gratuity | `amount-permlevel`, `paid_amount-permlevel` | 2 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 | RBAC — ngoài `miyano_hrm`; Task 16 kiểm bằng `test_single_owner` |
| Retention Bonus | `bonus_amount-permlevel` | 1 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 | RBAC — ngoài `miyano_hrm`; Task 16 kiểm bằng `test_single_owner` |
| Salary Component | `amount-permlevel`, `max_benefit_amount-permlevel` | 2 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 | RBAC — ngoài `miyano_hrm`; Task 16 kiểm bằng `test_single_owner` |
| Salary Slip | 30 PS `*-permlevel` | 30 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 | RBAC — ngoài `miyano_hrm`; Task 16 kiểm bằng `test_single_owner` |
| Salary Structure | `deductions-permlevel`, `earnings-permlevel`, `hour_rate-permlevel`, `leave_encashment_amount_per_day-permlevel`, `max_benefits-permlevel`, `net_pay-permlevel`, `total_deduction-permlevel`, `total_earning-permlevel` | 8 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 | RBAC — ngoài `miyano_hrm`; Task 16 kiểm bằng `test_single_owner` |
| Salary Structure Assignment | `base-permlevel`, `tax_deducted_till_date-permlevel`, `taxable_earnings_till_date-permlevel`, `variable-permlevel` | 4 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 | RBAC — ngoài `miyano_hrm`; Task 16 kiểm bằng `test_single_owner` |
| Employee | `employee_number-reqd`, `naming_series-hidden` | 2 | code / hệ thống | hrms gốc (HR Settings, `set_by_naming_series`) | — | không cần |
| Employee | `employee_number-hidden`, `naming_series-reqd` | 2 | code / hệ thống | hrms gốc (HR Settings, `set_by_naming_series`); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 | hrms gốc tạo; không cần |
| Salary Slip | `rounded_total-hidden`, `rounded_total-print_hide` | 2 | code / hệ thống | hrms gốc (Payroll Settings) | — | không cần |
| Attendance | `attendance_date-in_list_view` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings) | — | không cần |
| Attendance | `employee_name-in_list_view`, `working_hours-in_list_view` | 2 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 | giữ trong DB production, không ai tạo lại trên site mới (Q-T3-1); không ghi trong `miyano_hrm` |
| Attendance | `naming_series-options` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo, Document Naming Settings) | — | không cần |
| Department | `department_name-in_list_view`, `is_group-in_list_view`, `parent_department-in_list_view` | 3 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings) | — | không cần |
| Department | `leave_block_list-in_list_view` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 | giữ trong DB production, không ai tạo lại trên site mới (Q-T3-1); không ghi trong `miyano_hrm` |
| Employee | `date_of_birth-in_list_view`, `employee_name-in_list_view`, `reason_for_leaving-in_list_view` | 3 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings) | — | không cần |
| Employee | `date_of_joining-in_list_view`, `department-in_list_view`, `designation-in_list_view`, `luong_dong_bhxh-in_list_view`, `ma_chinh_sach_bhxh-in_list_view`, `permanent_address-in_list_view` | 6 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 | giữ trong DB production, không ai tạo lại trên site mới (Q-T3-1); không ghi trong `miyano_hrm` |
| Employee | `naming_series-options` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo, Document Naming Settings) | — | không cần |
| Employee Advance | `main-default_print_format` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo khi đặt mẫu in mặc định); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 | giữ trong DB production, không ai tạo lại trên site mới (Q-T3-1); không ghi trong `miyano_hrm` |
| Employee Advance | `naming_series-options` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo, Document Naming Settings) | — | không cần |
| Employee Checkin | `employee_name-in_list_view`, `log_type-in_list_view`, `shift_actual_end-in_list_view`, `shift_actual_start-in_list_view`, `time-in_list_view` | 5 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings) | — | không cần |
| Employee Checkin | `verification_image-in_list_view` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 | giữ trong DB production, không ai tạo lại trên site mới (Q-T3-1); không ghi trong `miyano_hrm` |
| Expense Claim | `main-default_print_format` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo khi đặt mẫu in mặc định); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 | giữ trong DB production, không ai tạo lại trên site mới (Q-T3-1); không ghi trong `miyano_hrm` |
| Expense Claim | `naming_series-options` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo, Document Naming Settings) | — | không cần |
| Leave Allocation | `employee-in_list_view`, `employee_name-in_list_view`, `expired-in_list_view`, `leave_type-in_list_view` | 4 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings) | — | không cần |
| Leave Allocation | `from_date-in_list_view`, `to_date-in_list_view`, `total_leaves_allocated-in_list_view` | 3 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 | giữ trong DB production, không ai tạo lại trên site mới (Q-T3-1); không ghi trong `miyano_hrm` |
| Leave Allocation | `naming_series-options` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo, Document Naming Settings) | — | không cần |
| Monthly Attendance Sheet | `naming_series-default`, `naming_series-options` | 2 | code / hệ thống | giữ trong DB (hệ thống tạo, Document Naming Settings) | — | không cần |
| Salary Slip | `company-in_list_view`, `employee-in_list_view`, `employee_name-in_list_view`, `posting_date-in_list_view`, `salary_structure-in_list_view` | 5 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings) | — | không cần |
| Salary Slip | `end_date-in_list_view`, `start_date-in_list_view`, `total_working_days-in_list_view` | 3 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 | giữ trong DB production, không ai tạo lại trên site mới (Q-T3-1); không ghi trong `miyano_hrm` |
| Travel Request | `main-default_print_format` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo khi đặt mẫu in mặc định); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 | giữ trong DB production, không ai tạo lại trên site mới (Q-T3-1); không ghi trong `miyano_hrm` |
| Clinical Procedure Template | `consume_stock-default`, `consume_stock-hidden`, `items-label`, `main-field_order` | 4 | tạo tay | bỏ (luồng 04/12 bỏ DocType này) | 16 | bỏ: không có gì để chuyển (luồng 04/12 bỏ DocType này) |

### 5.4 Custom DocPerm

| loại | số | chủ dự kiến | task | xong |
|---|---|---|---|---|
| Custom DocPerm trên DocType nhân sự | 587 dòng, 107 DocType | RBAC (583 dòng ghi ngày 26/10/2026 theo ma trận) | 16 | RBAC — ngoài `miyano_hrm`; Task 16 kiểm bằng `test_single_owner` |

Số dòng theo DocType: Additional Salary 9, Appointment Letter 4, Appointment Letter Template 4, Appraisal 6, Appraisal Cycle 5, Appraisal Template 5, Attendance 6, Attendance Code 5, Attendance Correction Log 4, Attendance Request 6, Bulk Salary Structure Assignment 3, Business Trip 6, Compensatory Leave Request 6, Daily Work Summary 2, Daily Work Summary Group 2, Department 5, Designation 5, Employee 10, Employee Advance 7, Employee Attendance Tool 4, Employee Benefit Application 5, Employee Benefit Claim 5, Employee Checkin 10, Employee Feedback Criteria 5, Employee Grade 5, Employee Grievance 2, Employee Health Insurance 4, Employee Incentive 9, Employee Onboarding 6, Employee Onboarding Template 4, Employee Other Income 5, Employee Performance Feedback 7, Employee Promotion 10, Employee Referral 8, Employee Separation 6, Employee Separation Template 4, Employee Skill Map 6, Employee Tax Exemption Category 5, Employee Tax Exemption Declaration 6, Employee Tax Exemption Proof Submission 6, Employee Tax Exemption Sub Category 5, Employee Transfer 7, Employment Type 5, Exit Interview 5, Expense Claim 14, Expense Claim Type 6, Expense Invoice 6, Full and Final Statement 8, Goal 6, Gratuity 9, Gratuity Rule 4, Grievance Type 4, HR Settings 3, Identification Document Type 5, Income Tax Slab 4, Interest 4, Interview 5, Interview Feedback 6, Interview Round 4, Interview Type 4, Job Applicant 5, Job Applicant Source 5, Job Offer 5, Job Offer Term Template 4, Job Opening 5, Job Requisition 6, KRA 5, Leave Allocation 6, Leave Application 10, Leave Block List 5, Leave Control Panel 4, Leave Encashment 5, Leave Ledger Entry 6, Leave Period 5, Leave Policy 5, Leave Policy Assignment 5, Leave Type 5, Monthly Attendance Sheet 5, Offer Term 4, Payroll Entry 6, Payroll Period 5, Payroll Settings 4, Purpose of Travel 4, Retention Bonus 9, Salary Component 7, Salary Slip 11, Salary Structure 7, Salary Structure Assignment 9, Salary Withholding 4, Shift Assignment 6, Shift Assignment Tool 4, Shift Location 5, Shift Request 6, Shift Schedule 5, Shift Schedule Assignment 6, Shift Type 5, Skill 5, Staffing Plan 6, Training Event 6, Training Feedback 5, Training Program 6, Training Result 5, Travel Request 3, Upload Attendance 4, Vehicle Log 2, Vehicle Service Item 2, Work Calendar Settings 4.

Leave Allocation (6 dòng) và Payroll Settings (4 dòng) có Custom DocPerm, nên quyền fork sửa trong JSON của hai
DocType này không có hiệu lực trên production (spec mục 3.3). Task 5 ghi so sánh từng dòng.

### 5.5 Workflow

| workflow | DocType | trên cloud | chủ dự kiến | task | xong |
|---|---|---|---|---|---|
| Cong Tac Approval | Business Trip | tắt | giữ trong DB; `miyano_hrm` không tạo, RBAC dùng `WF-BT` (Q4) | 12 | 09/12/2026: `ensure_defaults` không tạo, không đọc; test `test_ensure_defaults_keeps_existing_workflow_flag` |
| WF-AR Attendance Request | Attendance Request | tắt | RBAC | 16 | RBAC — ngoài `miyano_hrm`, Workflow giữ tắt trên cloud; Task 16 kiểm bằng `test_single_owner` |
| WF-AR Compensatory Leave Request | Compensatory Leave Request | tắt | RBAC | 16 | RBAC — ngoài `miyano_hrm`, Workflow giữ tắt trên cloud; Task 16 kiểm bằng `test_single_owner` |
| WF-EC Employee Advance | Employee Advance | tắt | RBAC | 16 | RBAC — ngoài `miyano_hrm`, Workflow giữ tắt trên cloud; Task 16 kiểm bằng `test_single_owner` |
| WF-EC Expense Claim | Expense Claim | tắt | RBAC | 16 | RBAC — ngoài `miyano_hrm`, Workflow giữ tắt trên cloud; Task 16 kiểm bằng `test_single_owner` |
| WF-HR Employee Promotion | Employee Promotion | tắt | RBAC | 16 | RBAC — ngoài `miyano_hrm`, Workflow giữ tắt trên cloud; Task 16 kiểm bằng `test_single_owner` |
| WF-HR Employee Transfer | Employee Transfer | tắt | RBAC | 16 | RBAC — ngoài `miyano_hrm`, Workflow giữ tắt trên cloud; Task 16 kiểm bằng `test_single_owner` |
| WF-HR Job Offer | Job Offer | tắt | RBAC | 16 | RBAC — ngoài `miyano_hrm`, Workflow giữ tắt trên cloud; Task 16 kiểm bằng `test_single_owner` |
| WF-HR Salary Structure Assignment | Salary Structure Assignment | tắt | RBAC | 16 | RBAC — ngoài `miyano_hrm`, Workflow giữ tắt trên cloud; Task 16 kiểm bằng `test_single_owner` |
| WF-LA Leave Application | Leave Application | tắt | RBAC | 16 | RBAC — ngoài `miyano_hrm`, Workflow giữ tắt trên cloud; Task 16 kiểm bằng `test_single_owner` |
| WF-LA Shift Request | Shift Request | tắt | RBAC | 16 | RBAC — ngoài `miyano_hrm`, Workflow giữ tắt trên cloud; Task 16 kiểm bằng `test_single_owner` |
| WF-PAY Payroll Entry | Payroll Entry | tắt | RBAC | 16 | RBAC — ngoài `miyano_hrm`, Workflow giữ tắt trên cloud; Task 16 kiểm bằng `test_single_owner` |

### 5.6 Server Script

| Server Script | loại | gắn với | trên cloud | chủ dự kiến | task | xong |
|---|---|---|---|---|---|---|
| Bếp ăn - API dữ liệu ngày (trang /bep-an) | API | API `bep_an_ngay` | bật | fixtures 04/12 | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Employee - Cấp Mã nhân viên MVL-HR | DocType Event | Employee, Before Save | tắt | fixtures 04/12 | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| HĐLĐ - Cập nhật hồ sơ nhân viên | DocType Event | Employment Contract, After Save | bật | fixtures 04/12, rồi code `miyano_hrm`: gỡ khỏi fixtures, tắt bằng patch (spec 5.1) | 16 | code: T16; tắt: patch `disable_converted_scripts` T16, dòng `patches.txt` T19; loại khỏi fixtures 04/12: chờ bản xuất 04/12 |
| HĐLĐ - Kiểm tra và trạng thái | DocType Event | Employment Contract, Before Save | bật | fixtures 04/12, rồi code `miyano_hrm`: gỡ khỏi fixtures, tắt bằng patch (spec 5.1) | 16 | code: T16; tắt: patch `disable_converted_scripts` T16, dòng `patches.txt` T19; loại khỏi fixtures 04/12: chờ bản xuất 04/12 |
| HĐLĐ - Trạng thái và nhắc hết hạn hằng ngày | Scheduler Event | lịch `5 7 * * *` | bật | fixtures 04/12, rồi code `miyano_hrm`: gỡ khỏi fixtures, tắt bằng patch (spec 5.1) | 16 | code: T16; tắt: patch `disable_converted_scripts` T16, dòng `patches.txt` T19; loại khỏi fixtures 04/12: chờ bản xuất 04/12 |
| In words expense invoice | DocType Event | Expense Claim, Before Save | tắt | fixtures 04/12 | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Kiểm tra đồng phục & 5S - Chỉ xem của mình | Permission Query | Daily Uniform 5S Check | bật | fixtures 04/12 | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Lịch tháng - dữ liệu theo người | API | API `mg_lich_thang` | bật | fixtures 04/12, rồi code `miyano_hrm`: gỡ khỏi fixtures, tắt bằng patch (spec 5.1) | 16 | code: T16; tắt: patch `disable_converted_scripts` T16, dòng `patches.txt` T19; loại khỏi fixtures 04/12: chờ bản xuất 04/12 |
| Nhắc check in và check out | Scheduler Event | lịch `All` | tắt | fixtures 04/12 (công cụ 04/12 xếp theo DocType mã dùng: Employee) | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Quỹ bếp ăn - Cập nhật chi thực tế (After Cancel) | DocType Event | Lunch Fund Entry, After Cancel | bật | fixtures 04/12 | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Quỹ bếp ăn - Cập nhật chi thực tế (After Submit) | DocType Event | Lunch Fund Entry, After Submit | bật | fixtures 04/12 | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Quỹ bếp ăn - Chặn chi vượt tồn (Before Submit) | DocType Event | Lunch Fund Entry, Before Submit | bật | fixtures 04/12 | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Quỹ bếp ăn - Kiểm tra & tính thu tháng (Before Save) | DocType Event | Lunch Fund Entry, Before Save | bật | fixtures 04/12 | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Quỹ bếp ăn - Lập phiếu thu đầu tháng | Scheduler Event | lịch `5 8 1 * *` | tắt | fixtures 04/12 | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Suất ăn trưa - Chốt 9h30 hằng ngày | Scheduler Event | lịch `30 9 * * *` | bật | fixtures 04/12 | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Suất ăn trưa - Gửi thông báo bếp (After Save) | DocType Event | Daily Lunch Count, After Save | bật | fixtures 04/12 | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Suất ăn trưa - Kiểm tra điều chỉnh | DocType Event | Lunch Adjustment, Before Save | bật | fixtures 04/12 | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Suất ăn trưa - Tính suất & chi phí (Before Save) | DocType Event | Daily Lunch Count, Before Save | tắt | fixtures 04/12 | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Xóa nhắc_check_in_và_check_out_all log theo tuần | Scheduler Event | lịch `Weekly` | tắt | fixtures 04/12 (công cụ 04/12 xếp theo DocType mã dùng: Employee) | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Yêu cầu chấm công - Người duyệt mặc định ‹tên người› | DocType Event | Attendance Request, Before Save | bật | fixtures 04/12, rồi code `miyano_hrm`: gỡ khỏi fixtures, tắt bằng patch (spec 5.1) | 16 | code: T16; tắt: patch `disable_converted_scripts` T16, dòng `patches.txt` T19; loại khỏi fixtures 04/12: chờ bản xuất 04/12 |

### 5.7 Client Script

| Client Script | DocType | view | trên cloud | chủ dự kiến | task | xong |
|---|---|---|---|---|---|---|
| Action travel request | Travel Request | Form | bật | fixtures 04/12, rồi code `miyano_hrm`: gỡ khỏi fixtures, tắt bằng patch (spec 5.1) | 16 | code: T16; tắt: patch `disable_converted_scripts` T16, dòng `patches.txt` T19; loại khỏi fixtures 04/12: chờ bản xuất 04/12 |
| Check IP device - Employee checkin | Employee Checkin | Form | tắt | fixtures 04/12 | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |
| Expense Claim List - Do rong cot | Expense Claim | List | bật | fixtures 04/12, rồi code `miyano_hrm`: gỡ khỏi fixtures, tắt bằng patch (spec 5.1) | 16 | code: T16; tắt: patch `disable_converted_scripts` T16, dòng `patches.txt` T19; loại khỏi fixtures 04/12: chờ bản xuất 04/12 |
| In words expense invoice | Expense Claim | Form | tắt | fixtures 04/12 | 16 | chờ bản xuất 04/12 (chủ: luồng 04/12) |

### 5.8 Workspace

| workspace | module | chủ dự kiến | task | xong |
|---|---|---|---|---|
| Nhân sự Miyano | không có | fixtures 04/12 (Q5) | 17 | chờ bản xuất 04/12 |
| Bếp ăn | HR | fixtures 04/12 (Q5) | 17 | chờ bản xuất 04/12 |
| Employee Lifecycle | HR | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 | chờ bản xuất 04/12 |
| Expense Claims | HR | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 | chờ bản xuất 04/12 |
| HR | HR | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 | chờ bản xuất 04/12 |
| Leaves | HR | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 | chờ bản xuất 04/12 |
| Performance | HR | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 | chờ bản xuất 04/12 |
| Recruitment | HR | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 | chờ bản xuất 04/12 |
| Shift & Attendance | HR | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 | chờ bản xuất 04/12 |
| Tổng quan | HR | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 | chờ bản xuất 04/12 |
| Payroll | Payroll | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 | chờ bản xuất 04/12 |
| Salary Payout | Payroll | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 | chờ bản xuất 04/12 |
| Tax & Benefits | Payroll | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 | chờ bản xuất 04/12 |

### 5.8.1 Phần fork sửa trong 10 workspace (chuẩn bị đối chiếu, Task 17 chờ bản xuất 04/12)

Đo ngày 10/12/2026: `git diff v15.51.0 0c2e5de` trên `hrms/hr/workspace/*` và `hrms/payroll/workspace/*`
(10 file JSON; upstream `v15.64.12` không đổi 10 file này so với `v15.51.0`). Chỉ ghi tên thẻ, DocType, Report; Workspace
"Tổng quan", "Nhân sự Miyano", "Bếp ăn" không nằm trong cây `hrms` của fork nên không có diff. Mọi workspace còn có
đổi các trường hiển thị (`sequence_id`, `parent_page`, `icon`, `indicator_color`, `is_hidden`, `custom_blocks`, `roles`
tuỳ cái) và `content`. Khi bản xuất 04/12 về: với mỗi workspace dưới đây, kiểm bản xuất có các link thêm, không còn các
link bỏ; thiếu thì báo người dùng (sửa theo quy trình 04/12, không sửa tay).

| workspace | link/shortcut thêm | link/shortcut bỏ | thẻ (Card Break) đổi |
|---|---|---|---|
| Employee Lifecycle | shortcut Employee Promotion, Employee Transfer | link Employee Promotion, Employee Transfer, Exit Interview, Full and Final Statement | thêm Employee Grievance, Employee Separation, Report, Train; bỏ Employee Exit, Employee Journey, Grievance, Reports, Training |
| Expense Claims | không | link Driver, Vehicle, Vehicle Log, Vehicle Service Item | bỏ Fleet Management; biểu đồ "Expense Claims" |
| HR | không | không | thêm HR Settings, Report, Setting; bỏ Key Reports, Settings, Setup; biểu đồ "Hiring vs Attrition Count" |
| Leaves | không | không | không (chỉ trường hiển thị, `content`) |
| Performance | link Daily Work Summary, Daily Work Summary Group, Training Event, Training Feedback, Training Program, Training Result, Report Daily Work Summary Replies | link Appraisal Template, Employee Feedback Criteria, KRA; shortcut Employee Performance Feedback | thêm Employee Promotion, Report, Train, "Đào tạo"; bỏ Masters, Promotion, Reports |
| Recruitment | không | không | biểu đồ "Department Wise Openings" |
| Shift & Attendance | link Attendance Code, Attendance Correction Log, Business Trip, Monthly Attendance Sheet, Shift Location, Work Calendar Settings, Report Employee Working Hours, Report Monthly Attendance Report; shortcut Monthly Attendance Sheet, Report Employee Working Hours | link Report Monthly Attendance Sheet | thêm "Báo cáo", "Bảng chấm công", "Chấm công VN"; bỏ Reports, Time |
| Payroll | không | không | biểu đồ "Outgoing Salary" |
| Salary Payout | không | không | thêm Salary, bỏ Payroll; biểu đồ "Outgoing Salary" |
| Tax & Benefits | không | không | thêm Deduction, Report, Setting; bỏ Exemption, Reports, Tax Setup |

Chờ bản xuất 04/12 (không làm ở nhánh này): (1) đối chiếu bảng trên với `fixtures/workspace.json` của luồng 04/12;
(2) `test_workspace_links` (mọi link tới DocType, Report, Page Miyano trỏ tới bản ghi có thật) chạy trên workspace fixtures
đó; (3) bỏ 11 workspace HR/Payroll, 4 biểu đồ, 2 khối HTML khỏi `miyano_erp` `miyano_workspace/du_lieu/` (các dòng
`| 17 |` ở bảng trên).

### 5.9 Chỗ phải để ý (đo ở Task 3)

1. **21 Property Setter của `tuy_bien.json` (`miyano_erp`) không có trong `custom/*.json` của 04/12.** Trong 28
   Property Setter của `tuy_bien.json` (25 dòng `property_setters` cộng 3 mẫu in mặc định), 7 cái là "tạo tay" trên
   cloud nên có trong `custom/*.json`. 21 cái còn lại là "code / hệ thống": 16 `in_list_view`, 2 của HR Settings
   (`Employee-employee_number-hidden`, `Employee-naming_series-reqd`), 3 `default_print_format` (Employee Advance,
   Expense Claim, Travel Request). Kế hoạch 04/12 loại loại này, nên khi Task 16 bỏ `tuy_bien.json` thì site mới
   không còn ai tạo chúng. Production không mất gì (bản ghi nằm trong DB). Task 16 phải quyết chủ cho site mới
   hoặc ghi rõ là bỏ. Spec mục 5.1 ("đã có trong bản xuất 04/12") sai ở 21 mục này.
2. **`Attendance Request-custom_approver` có hai chủ:** fixtures fork và `tuy_bien.json`. Theo spec mục 3.2, fixtures
   fork giữ; Task 16 bỏ khỏi `tuy_bien.json`.
3. **Task 5 không được sinh Property Setter từ JSON fork ở bốn chỗ trùng tên với bản ghi cloud do chủ khác giữ.**
   Spec mục 5.3 đổi "thuộc tính trường bị đổi" thành Property Setter trong fixtures fork. Bốn thuộc tính dưới đây
   đã có Property Setter cùng tên trên cloud, với giá trị khác JSON fork, và giá trị cloud là giá trị đang có hiệu
   lực:
   - `Leave Allocation-total_leaves_allocated-read_only`: JSON fork bỏ `read_only`; cloud "tạo tay" = 1, chủ
     `custom/*.json`.
   - `Expense Claim-main-field_order`, `Travel Request-main-field_order`: JSON fork đổi thứ tự trường; cloud "tạo
     tay", chủ `custom/*.json`.
   - `Employee Checkin-time-in_list_view`: JSON fork bỏ `in_list_view`; cloud "code / hệ thống" = 1, giữ trong DB.

   Sinh fixtures fork cho bốn chỗ này thì một bản ghi có hai chủ, và giá trị trên production đổi.
   **Task 5: không chuyển — chủ khác trên cloud** (mục 7.3). Test `test_cloud_owned_property_setters_are_not_fixtures`
   giữ điều này.
4. **Danh sách loại của công cụ 04/12** phải có: 30 Custom Field và `Attendance Request-reason-options` của
   fixtures fork (kiểm kê ghi Property Setter này là "tạo tay"); 2 trường mồ côi `Shift Type-custom_half_day_*`.
   Clinical Procedure Template (20 Custom Field, 4 Property Setter) kế hoạch 04/12 đã bỏ.
5. **"Cong Tac Approval"** đang tắt, không ai sở hữu sau tách: `ensure_defaults` không tạo nữa (Q4), RBAC dùng
   `WF-BT`. Bản ghi giữ nguyên trong DB.

## 6. Từ `miyano_erp` (viết tay, spec mục 3.2)

> Viết tay ngày 09/12/2026 ở Task 3, đọc `$B2/apps/miyano_erp` nhánh `develop` tại `cc94c4f` (chỉ đọc). Một dòng
> một mục. Phần chuyển sang `miyano_hrm` và phần bỏ: Task 16. Workspace và mục đi kèm: Task 17. Phần ở lại
> `miyano_erp` cũng ghi để Task 16 kiểm một chủ.

| mục | ở `miyano_erp` | loại | task | đích | cách | xong |
|---|---|---|---|---|---|---|
| Người duyệt mặc định Attendance Request | `miyano_hr/cham_cong.py`, `doc_events` Attendance Request `validate` | code | 16 | `miyano_timekeeping/attendance_request_miyano.py::set_default_approver` | gộp MỘT hàm với luật quản lý trực tiếp của fork (fork trước, Server Script sau, spec mục 5.1), hằng `FIXED_APPROVER` (giá trị chuyển từ `cham_cong.APPROVER`), `FIXED_APPROVER_SINCE`; hook `before_insert`, `validate` giữ nguyên; file và hook ở `miyano_erp` đã gỡ | T16 |
| Lịch tháng dạng lưới | `miyano_hr/lich_thang.py`, `override_whitelisted_methods` `mg_lich_thang` | code | 16 | `miyano_hrm/miyano_hrm/lich_thang.py` | chép nguyên; `override_whitelisted_methods` `mg_lich_thang` (tên trần giữ nguyên); file và hook ở `miyano_erp` đã gỡ | T16 |
| HĐLĐ: kiểm tra, cập nhật hồ sơ, nhắc hết hạn | `miyano_hr/hop_dong_lao_dong.py`, `doc_events` Employment Contract (`validate`, `on_update`), cron `5 7 * * *` | code | 16 | `miyano_hrm/miyano_hrm/hop_dong_lao_dong.py` | chép nguyên; `doc_events` Employment Contract, `scheduler_events` cron `5 7 * * *`; file và hook ở `miyano_erp` đã gỡ. Vẫn cần DocType "Contract Reminder Log" (Contract Management của `miyano_erp`), như script gốc | T16 |
| DocType Employment Contract | `miyano_hr/doctype/employment_contract/` (`.json`, `.py`, `__init__.py`), module `Miyano HR` | DocType | 16 | `miyano_hrm/miyano_hrm/doctype/employment_contract/` (module `Miyano HRM`), JSON theo bản xuất 04/12 | controller là lớp trần (`pass`), không có logic: ở lại cạnh JSON và đi cùng JSON; không `override_doctype_class` (Task 16, `test_controller_has_no_logic`) | chờ bản xuất 04/12 |
| Nút tạo tạm ứng, thanh toán trên Travel Request | `public/js/miyano_hr/travel_request.js`, `doctype_js` | JS | 16 | `public/js/travel_request.js` | chép nguyên; `doctype_js` Travel Request; file và hook ở `miyano_erp` đã gỡ | T16 |
| Độ rộng cột danh sách Expense Claim | `public/js/miyano_hr/expense_claim_list.js`, `doctype_list_js` | JS | 16 | `public/js/expense_claim_list.js` | chép nguyên; `doctype_list_js` Expense Claim; file và hook ở `miyano_erp` đã gỡ | T16 |
| Test người duyệt mặc định | `miyano_hr/tests/test_cham_cong_va_noi_day.py` | test | 16 | `miyano_timekeeping/tests/test_attendance_request_miyano.py::TestDefaultApproverProductionRule` | 7 tình huống của Server Script (kết quả như bản gốc đã so với script) + 3 ca lưu thật, User của test; phần hook/API/JS của file gốc sang `test_lich_thang`, `test_travel_expense_scripts`; phần cấu trúc, DocType, patch ở lại `miyano_erp` (chờ bản xuất 04/12) | T16 (phần code) |
| Test lịch tháng | `miyano_hr/tests/test_lich_thang.py` | test | 16 | `miyano_hrm/miyano_hrm/tests/test_lich_thang.py` | 37 tổ hợp so với kết quả của script gốc đã chụp (`lich_thang_expected.json`, chạy sandbox trên `miyano2` 10/12); Task có mô tả (bản gốc vỡ ở `setUpClass` trên `miyano2`) | T16 |
| Test HĐLĐ | `miyano_hr/tests/test_hop_dong_lao_dong.py` | test | 16 | `miyano_hrm/miyano_hrm/tests/test_hop_dong_lao_dong.py` | 17 + 6 tình huống, chuỗi 8 ngày và ngày nghỉ so với kết quả của script gốc đã chụp (`hop_dong_lao_dong_expected.json`) | T16 |
| Test mẫu in | `miyano_hr/tests/test_mau_in.py` | test | 16 | ở lại `miyano_erp` tới bản xuất 04/12 (luồng 04/12 là chủ, spec mục 5.1) | test cấu hình, ở lại cùng `tuy_bien.json` | chờ bản xuất 04/12 |
| Test tuỳ biến còn lại | `miyano_hr/tests/test_tuy_bien_con_lai.py` | test | 16 | ở lại `miyano_erp` tới bản xuất 04/12 (luồng 04/12 là chủ, spec mục 5.1) | test cấu hình, ở lại cùng `tuy_bien.json` | chờ bản xuất 04/12 |
| Tiện ích test | `miyano_hr/tests/chung.py`, `miyano_hr/tests/goc/server_scripts.json` | test | 16 | `miyano_hrm/miyano_hrm/tests/people.py` (người dùng, nhân viên) | `chay_goc` không chuyển: nội dung script không vào `miyano_hrm`, thay bằng kết quả đã chụp; `chay_goc`, `nguoi_dung` đã gỡ khỏi `chung.py`; `script_goc`, `goc/` ở lại cho test patch `tat_script_cu` | T16 (phần code); `goc/`: chờ bản xuất 04/12 |
| 12 Custom Field | `tuy_bien.json` `custom_fields`: Attendance Request 1, Department 1, Employee 2, Expense Claim 3, Travel Request 5 | cấu hình | 16 | ở lại `miyano_erp` tới bản xuất 04/12 (luồng 04/12 là chủ, spec mục 5.1) | cấu hình thuộc luồng 04/12: `miyano_hrm` không tạo lại, không sửa `tuy_bien.json` ở nhánh này; bỏ khỏi `miyano_erp` khi bản xuất về | chờ bản xuất 04/12 |
| 25 Property Setter | `tuy_bien.json` `property_setters` (18 là "code / hệ thống" trên cloud, mục 5.9) | cấu hình | 16 | ở lại `miyano_erp` tới bản xuất 04/12 (luồng 04/12 là chủ, spec mục 5.1) | cấu hình thuộc luồng 04/12: `miyano_hrm` không tạo lại, không sửa `tuy_bien.json` ở nhánh này; bỏ khỏi `miyano_erp` khi bản xuất về | chờ bản xuất 04/12 |
| 3 mẫu in mặc định | `tuy_bien.json` `default_print_formats`: Employee Advance, Expense Claim, Travel Request | cấu hình | 16 | ở lại `miyano_erp` tới bản xuất 04/12 (luồng 04/12 là chủ, spec mục 5.1) | cấu hình thuộc luồng 04/12: `miyano_hrm` không tạo lại, không sửa `tuy_bien.json` ở nhánh này; bỏ khỏi `miyano_erp` khi bản xuất về | chờ bản xuất 04/12 |
| 7 List View Settings | `tuy_bien.json` `list_view_settings`: Attendance, Department, Employee, Employee Checkin, Expense Claim, Leave Allocation, Salary Slip | cấu hình | 16 | ở lại `miyano_erp` tới bản xuất 04/12 (luồng 04/12 là chủ, spec mục 5.1) | cấu hình thuộc luồng 04/12: `miyano_hrm` không tạo lại, không sửa `tuy_bien.json` ở nhánh này; bỏ khỏi `miyano_erp` khi bản xuất về | chờ bản xuất 04/12 |
| 7 mẫu in | `tuy_bien.json` `print_formats`: Employee Advance 1, Expense Claim 1, Salary Slip 1, Travel Request 4 | cấu hình | 16 | ở lại `miyano_erp` tới bản xuất 04/12 (luồng 04/12 là chủ, spec mục 5.1) | cấu hình thuộc luồng 04/12: `miyano_hrm` không tạo lại, không sửa `tuy_bien.json` ở nhánh này; bỏ khỏi `miyano_erp` khi bản xuất về | chờ bản xuất 04/12 |
| Mẫu in "HĐLĐ Miyano" | `tuy_bien.json` `print_format` (Employment Contract) | cấu hình | 16 | ở lại `miyano_erp` tới bản xuất 04/12 (luồng 04/12 là chủ, spec mục 5.1) | cấu hình thuộc luồng 04/12: `miyano_hrm` không tạo lại, không sửa `tuy_bien.json` ở nhánh này; bỏ khỏi `miyano_erp` khi bản xuất về | chờ bản xuất 04/12 |
| Custom HTML Block "Lịch tháng dạng lưới" | `tuy_bien.json` `custom_html_block` | cấu hình | 16 | ở lại `miyano_erp` tới bản xuất 04/12 (luồng 04/12 là chủ, spec mục 5.1) | cấu hình thuộc luồng 04/12: `miyano_hrm` không tạo lại, không sửa `tuy_bien.json` ở nhánh này; bỏ khỏi `miyano_erp` khi bản xuất về | chờ bản xuất 04/12 |
| Role "HĐLĐ - Xem lương" | `miyano_hr/setup.py::dam_bao_vai_tro` | cấu hình | 16 | ở lại `miyano_erp` tới bản xuất 04/12 (luồng 04/12 là chủ, spec mục 5.1) | cấu hình thuộc luồng 04/12: `miyano_hrm` không tạo lại, không sửa `tuy_bien.json` ở nhánh này; bỏ khỏi `miyano_erp` khi bản xuất về | chờ bản xuất 04/12 |
| Gieo cấu hình | `miyano_hr/setup.py`, hook `before_install`, `after_install`, `before_migrate` (`dam_bao_vai_tro`), `after_migrate` | code | 16 | ở lại `miyano_erp` tới bản xuất 04/12 (luồng 04/12 là chủ, spec mục 5.1) | phần gieo cấu hình đi theo `tuy_bien.json`; `miyano_hrm` có `ensure_defaults` riêng (Task 5), không gọi `setup.py` của `miyano_erp`; bỏ khỏi `miyano_erp` khi bản xuất về | chờ bản xuất 04/12 |
| Patch `chuyen_doctype_tuy_bien` | `miyano_hr/patches/v1_0/`, dòng trong `patches.txt` | patch | 16 | ở lại `miyano_erp` tới bản xuất 04/12 (luồng 04/12 là chủ, spec mục 5.1) | patch của `miyano_erp` gắn với `tuy_bien.json`; bỏ khỏi `miyano_erp` cùng lúc bản xuất về, `miyano_hrm` không tạo patch tương đương | chờ bản xuất 04/12 |
| Patch `tat_script_cu` (5 Server Script, 2 Client Script) | `miyano_hr/patches/v1_0/`, dòng trong `patches.txt` | patch | 16 | `miyano_hrm/patches/v1_0/disable_converted_scripts.py` (`CONVERTED_SCRIPTS`) | patch của `miyano_hrm` làm như `tat_script_cu`, tạo ở T16; dòng `post_model_sync` trong `patches.txt` ở T19; bỏ `tat_script_cu` khỏi `miyano_erp`: chờ bản xuất 04/12 | T16 (patch) |
| Patch `gieo_lan_dau` (spec mục 3.2 chưa ghi) | `miyano_hr/patches/v1_0/`, dòng trong `patches.txt` | patch | 16 | ở lại `miyano_erp` tới bản xuất 04/12 (luồng 04/12 là chủ, spec mục 5.1) | patch của `miyano_erp` gắn với `tuy_bien.json`; bỏ khỏi `miyano_erp` cùng lúc bản xuất về, `miyano_hrm` không tạo patch tương đương | chờ bản xuất 04/12 |
| Module `Miyano HR` | dòng trong `modules.txt`; Module Def trên site đã cài `miyano_erp` | module | 16 | ở lại `miyano_erp` tới bản xuất 04/12 (luồng 04/12 là chủ, spec mục 5.1) | Module Def `Miyano HR` giữ ở `miyano_erp` tới khi bản xuất về; `miyano_hrm` dùng module riêng (`Miyano HRM`...) và patch `move_miyano_modules` (Task 19) | chờ bản xuất 04/12 |
| Ma trận quyền DocType nhân sự | `access/permissions/matrix/doctypes_hrms.json` (114 DocType, có Leave Allocation, Payroll Settings) | RBAC | 16 | ở lại `miyano_erp` | không chuyển (ngoại lệ spec mục 5.1); `miyano_hrm` không khai cùng bản ghi / hook (`test_single_owner`) | T16 (kiểm) |
| Workflow nhân sự | `access/permissions/matrix/workflows.json`: `WF-AR`, `WF-EC`, `WF-HR`, `WF-LA`, `WF-PAY`, `WF-BT` | RBAC | 16 | ở lại `miyano_erp` | không chuyển (ngoại lệ spec mục 5.1); `miyano_hrm` không khai cùng bản ghi / hook (`test_single_owner`) | T16 (kiểm) |
| Role của report Miyano | `access/permissions/matrix/reports_ui.json`: MVL Salary Register, Monthly Attendance Report, Employee Working Hours, Monthly Attendance Sheet | RBAC | 16 | ở lại `miyano_erp` | không chuyển (ngoại lệ spec mục 5.1); `miyano_hrm` không khai cùng bản ghi / hook (`test_single_owner`) | T16 (kiểm) |
| Property Setter và Settings của RBAC | `access/permissions/matrix/config.json`: 3 Property Setter trên Employee, 1 trên Business Trip, giá trị HR Settings, Payroll Settings | RBAC | 16 | ở lại `miyano_erp` | không chuyển (ngoại lệ spec mục 5.1); `miyano_hrm` không khai cùng bản ghi / hook (`test_single_owner`) | T16 (kiểm) |
| Lọc quyền theo phạm vi | `hooks.py` `permission_query_conditions` (35 DocType nhân sự), `has_permission` (34) trỏ `access.scope` | RBAC | 16 | ở lại `miyano_erp` | không chuyển (ngoại lệ spec mục 5.1); `miyano_hrm` không khai cùng bản ghi / hook (`test_single_owner`) | T16 (kiểm) |
| Báo cáo quyết toán thuế TNCN | `vietnam_accounting/report/quyet_toan_tncn` (chỉ đọc Salary Slip) | report | 16 | ở lại `miyano_erp` | không chuyển (ngoại lệ spec mục 5.1); `miyano_hrm` không khai cùng bản ghi / hook (`test_single_owner`) | T16 (kiểm) |
| Workspace "HR" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 | ở lại `miyano_erp` tới bản xuất 04/12 | chờ bản xuất 04/12: không sửa `miyano_workspace` ở nhánh này; bỏ cùng workspace khi bản xuất về (plan Task 17) | chờ bản xuất 04/12 |
| Workspace "Employee Lifecycle" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 | ở lại `miyano_erp` tới bản xuất 04/12 | chờ bản xuất 04/12: không sửa `miyano_workspace` ở nhánh này; bỏ cùng workspace khi bản xuất về (plan Task 17) | chờ bản xuất 04/12 |
| Workspace "Expense Claims" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 | ở lại `miyano_erp` tới bản xuất 04/12 | chờ bản xuất 04/12: không sửa `miyano_workspace` ở nhánh này; bỏ cùng workspace khi bản xuất về (plan Task 17) | chờ bản xuất 04/12 |
| Workspace "Leaves" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 | ở lại `miyano_erp` tới bản xuất 04/12 | chờ bản xuất 04/12: không sửa `miyano_workspace` ở nhánh này; bỏ cùng workspace khi bản xuất về (plan Task 17) | chờ bản xuất 04/12 |
| Workspace "Performance" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 | ở lại `miyano_erp` tới bản xuất 04/12 | chờ bản xuất 04/12: không sửa `miyano_workspace` ở nhánh này; bỏ cùng workspace khi bản xuất về (plan Task 17) | chờ bản xuất 04/12 |
| Workspace "Recruitment" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 | ở lại `miyano_erp` tới bản xuất 04/12 | chờ bản xuất 04/12: không sửa `miyano_workspace` ở nhánh này; bỏ cùng workspace khi bản xuất về (plan Task 17) | chờ bản xuất 04/12 |
| Workspace "Shift & Attendance" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 | ở lại `miyano_erp` tới bản xuất 04/12 | chờ bản xuất 04/12: không sửa `miyano_workspace` ở nhánh này; bỏ cùng workspace khi bản xuất về (plan Task 17) | chờ bản xuất 04/12 |
| Workspace "Tổng quan" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 | ở lại `miyano_erp` tới bản xuất 04/12 | chờ bản xuất 04/12: không sửa `miyano_workspace` ở nhánh này; bỏ cùng workspace khi bản xuất về (plan Task 17) | chờ bản xuất 04/12 |
| Workspace "Payroll" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 | ở lại `miyano_erp` tới bản xuất 04/12 | chờ bản xuất 04/12: không sửa `miyano_workspace` ở nhánh này; bỏ cùng workspace khi bản xuất về (plan Task 17) | chờ bản xuất 04/12 |
| Workspace "Salary Payout" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 | ở lại `miyano_erp` tới bản xuất 04/12 | chờ bản xuất 04/12: không sửa `miyano_workspace` ở nhánh này; bỏ cùng workspace khi bản xuất về (plan Task 17) | chờ bản xuất 04/12 |
| Workspace "Tax & Benefits" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 | ở lại `miyano_erp` tới bản xuất 04/12 | chờ bản xuất 04/12: không sửa `miyano_workspace` ở nhánh này; bỏ cùng workspace khi bản xuất về (plan Task 17) | chờ bản xuất 04/12 |
| Dashboard Chart "Department Wise Openings" (chỉ Recruitment dùng) | `miyano_workspace/du_lieu/dashboard_charts.json` | workspace | 17 | ở lại `miyano_erp` tới bản xuất 04/12 | chờ bản xuất 04/12: không sửa `miyano_workspace` ở nhánh này; bỏ cùng workspace khi bản xuất về (plan Task 17) | chờ bản xuất 04/12 |
| Dashboard Chart "Expense Claims" (chỉ Expense Claims dùng) | `miyano_workspace/du_lieu/dashboard_charts.json` | workspace | 17 | ở lại `miyano_erp` tới bản xuất 04/12 | chờ bản xuất 04/12: không sửa `miyano_workspace` ở nhánh này; bỏ cùng workspace khi bản xuất về (plan Task 17) | chờ bản xuất 04/12 |
| Dashboard Chart "Hiring vs Attrition Count" (chỉ HR dùng) | `miyano_workspace/du_lieu/dashboard_charts.json` | workspace | 17 | ở lại `miyano_erp` tới bản xuất 04/12 | chờ bản xuất 04/12: không sửa `miyano_workspace` ở nhánh này; bỏ cùng workspace khi bản xuất về (plan Task 17) | chờ bản xuất 04/12 |
| Dashboard Chart "Outgoing Salary" (Payroll, Salary Payout dùng) | `miyano_workspace/du_lieu/dashboard_charts.json` | workspace | 17 | ở lại `miyano_erp` tới bản xuất 04/12 | chờ bản xuất 04/12: không sửa `miyano_workspace` ở nhánh này; bỏ cùng workspace khi bản xuất về (plan Task 17) | chờ bản xuất 04/12 |
| Custom HTML Block "Chi phí (Tạm ứng + hoàn ứng)" (chỉ Expense Claims dùng) | `miyano_workspace/du_lieu/custom_html_blocks.json` | workspace | 17 | ở lại `miyano_erp` tới bản xuất 04/12 | chờ bản xuất 04/12: không sửa `miyano_workspace` ở nhánh này; bỏ cùng workspace khi bản xuất về (plan Task 17) | chờ bản xuất 04/12 |
| Custom HTML Block "Phần dưới module chi phí" (chỉ Expense Claims dùng) | `miyano_workspace/du_lieu/custom_html_blocks.json` | workspace | 17 | ở lại `miyano_erp` tới bản xuất 04/12 | chờ bản xuất 04/12: không sửa `miyano_workspace` ở nhánh này; bỏ cùng workspace khi bản xuất về (plan Task 17) | chờ bản xuất 04/12 |
| 4 Custom HTML Block HR dùng chung với "Home": "Attendance", "Biểu đồ chấm công của tôi", "Chưa chấm công hôm nay + …", "Phần dưới module nhân sự" | `miyano_workspace/du_lieu/custom_html_blocks.json` | workspace | 17 | ở lại `miyano_erp` ("Home" còn dùng) | không chuyển: khối HTML HR còn được workspace "Home" của `miyano_erp` dùng, nên ở lại cùng chủ cũ | không đổi, ở lại `miyano_erp` |

## 7. Task 5: cấu hình nền (viết tay)

> Viết tay ngày 09/12/2026 ở Task 5. Nguồn: JSON DocType và `hrms/fixtures/` của fork `0c2e5de`, so với `v15.51.0` và
> `v15.64.12`; quyền cloud đọc từ `$KK` (chỉ vai trò, cờ, số đếm); ma trận RBAC `miyano_erp/access/permissions/matrix/`.

### 7.1 Fixtures của fork trong `miyano_hrm` (chủ của bản ghi)

`miyano_hrm/hooks.py`: `fixtures = _FORK_FIXTURES`, lọc `name in` theo hai hằng `FIXTURE_CUSTOM_FIELDS`,
`FIXTURE_PROPERTY_SETTERS` của `miyano_hrm/miyano_hrm/setup_vn_defaults.py`. Công cụ 04/12 phải loại mọi tên dưới đây
khỏi `custom/*.json`, kể cả `Attendance Request-reason-options` (kiểm kê ghi "tạo tay") và các tên còn chờ task sau.

| loại | tên | số | task | xong |
|---|---|---|---|---|
| Custom Field | Leave Application: `custom_leave_reason`, `custom_half_day_period` | 2 | 5 | 09/12/2026 |
| Custom Field | Attendance Request: `custom_approver`, `custom_half_day_session`, `custom_had_lunch` | 3 | 5 | 09/12/2026 |
| Custom Field | Shift Type: `custom_split_half_day`, `custom_lunch_start`, `custom_lunch_end`, `custom_flexible_shift`, `custom_flex_band_minutes`, `custom_min_work_hours`, `custom_working_days` | 7 | 5 | 09/12/2026 |
| Custom Field | Employee Checkin: `custom_outside_schedule`, `custom_outside_reason`, `verification_image`, `device_ip` | 4 | 5 | 09/12/2026 |
| Custom Field | Employee: `custom_citizen_id`, `custom_social_insurance_no`, `custom_exempt_from_checkin`, `custom_auto_lunch_when_exempt`, `custom_exempt_from_checkin_from` | 5 | 5 | 09/12/2026 |
| Custom Field | Employee Advance: `designation`, `travel_request` | 2 | 5 | 09/12/2026 |
| Custom Field | Expense Claim: `travel_request`, `to_employee`, `recipients_name` | 3 | 5 | 09/12/2026 |
| Custom Field | Travel Request: `designation` | 1 | 5 | 09/12/2026 |
| Custom Field | Salary Slip: `so_nguoi_phu_thuoc`, `ma_chinh_sach_bhxh` | 2 | 5 | 09/12/2026 |
| Custom Field | Payroll Settings: `mvl_tab`, `mvl_intro_html`, `deductions_section`, `personal_deduction`, `dependent_deduction`, `column_break_ded`, `lunch_rate_per_day`, `probation_coefficient`, `insurance_section`, `insurance_company_rate`, `column_break_ins`, `insurance_employee_rate`, `union_fee_rate`, `tax_section` | 14 | 5 | 09/12/2026 |
| Custom Field | Attendance: `custom_attendance_code`, `custom_morning_code`, `custom_afternoon_code`, `custom_work_credit`, `custom_lunch`, `custom_lunch_override`, `custom_lunch_kept`, `custom_auto_filled`; Leave Type: `custom_attendance_code`; Leave Application: `custom_attendance_code` | 10 | 7 | 09/12/2026 |
| Custom Field | Expense Claim: `custom_business_trip` | 1 | 12 | 09/12/2026 |
| Custom Field | Payroll Settings: `tax_brackets`, `grossup_section`, `grossup_brackets` | 3 | 13 | 09/12/2026 |
| Property Setter | Attendance Request: `reason-options`, `half_day-depends_on`, `half_day-description`, `half_day_date-description`, `half_day_date-hidden`, `half_day_date-mandatory_depends_on`, `half_day_date-read_only`, `include_holidays-description`, `include_holidays-label` | 9 | 5 | 09/12/2026 |
| Property Setter | Employee Checkin: `time-read_only_depends_on` | 1 | 5 | 09/12/2026 |
| Property Setter | Expense Claim: `main-track_changes`, `expense_details-label` | 2 | 5 | 09/12/2026 |
| Property Setter | Leave Allocation: `expired-hidden`, `expired-read_only` | 2 | 5 | 09/12/2026 |
| Property Setter | Shift Location: `latitude-precision`, `longitude-precision` | 2 | 5 | 09/12/2026 |
| Property Setter | Shift Type: `main-documentation`, `mark_auto_attendance_on_holidays-description`, `mark_auto_attendance_on_holidays-label` | 3 | 5 | 09/12/2026 |
| Property Setter | Salary Slip: `payment_days-precision`, `absent_days-precision`, `total_working_days-precision`, `leave_without_pay-precision` | 4 | 5 | 09/12/2026 |

Sau Task 13: đủ 57 Custom Field (30 của fixtures fork, 27 trường chuẩn), 23 Property Setter. Custom Field MVL trên Salary
Slip / Salary Structure Assignment do `setup_mvl.ensure_custom_fields` tạo bằng code, không vào fixtures (production có 12;
code của fork tạo 13 trên site mới, xem mục 5.2).

### 7.2 Trường fork thêm thẳng vào JSON chuẩn → Custom Field

Mỗi trường thành Custom Field cùng `fieldname`, `fieldtype`, `options`, nhãn và mọi thuộc tính khác của DocField
fork (bỏ `oldfieldname`, `oldfieldtype` mà Custom Field không có). `insert_after` = trường đứng trước trong `field_order`
của fork. `is_system_generated = 1`. Không trường nào có sẵn trong JSON của `v15.64.12`, nên không bỏ trường nào.
Cột cũ trên DB production được dùng lại: `test_existing_column_is_reused`.

| DocType | fieldname | fieldtype | options | insert_after | có ở 15.64 | cách | xong |
|---|---|---|---|---|---|---|---|
| Employee Advance | `designation` | Data | — | `employee_name` | không | Custom Field trong fixtures | 09/12/2026 |
| Employee Advance | `travel_request` | Link | Travel Request | `purpose` | không | Custom Field trong fixtures | 09/12/2026 |
| Employee Checkin | `verification_image` | Attach Image | — | `shift` | không | Custom Field trong fixtures | 09/12/2026 |
| Employee Checkin | `device_ip` | Data | — | `attendance` | không | Custom Field trong fixtures | 09/12/2026 |
| Expense Claim | `travel_request` | Link | Travel Request | `company` | không | Custom Field trong fixtures | 09/12/2026 |
| Expense Claim | `to_employee` | Link | Employee | `naming_series` | không | Custom Field trong fixtures | 09/12/2026 |
| Expense Claim | `recipients_name` | Data | — | `to_employee` | không | Custom Field trong fixtures | 09/12/2026 |
| Travel Request | `designation` | Data | — | `company` | không | Custom Field trong fixtures | 09/12/2026 |
| Salary Slip | `so_nguoi_phu_thuoc` | Int | — | `branch` | không | Custom Field trong fixtures | 09/12/2026 |
| Salary Slip | `ma_chinh_sach_bhxh` | Data | — | `so_nguoi_phu_thuoc` | không | Custom Field trong fixtures | 09/12/2026 |
| Payroll Settings | `mvl_tab` | Tab Break | — | `column_break_zi9y` | không | Custom Field trong fixtures | 09/12/2026 |
| Payroll Settings | `mvl_intro_html` | HTML | HTML giới thiệu | `mvl_tab` | không | Custom Field trong fixtures | 09/12/2026 |
| Payroll Settings | `deductions_section` | Section Break | — | `mvl_intro_html` | không | Custom Field trong fixtures | 09/12/2026 |
| Payroll Settings | `personal_deduction` | Currency | — | `deductions_section` | không | Custom Field trong fixtures | 09/12/2026 |
| Payroll Settings | `dependent_deduction` | Currency | — | `personal_deduction` | không | Custom Field trong fixtures | 09/12/2026 |
| Payroll Settings | `column_break_ded` | Column Break | — | `dependent_deduction` | không | Custom Field trong fixtures | 09/12/2026 |
| Payroll Settings | `lunch_rate_per_day` | Currency | — | `column_break_ded` | không | Custom Field trong fixtures | 09/12/2026 |
| Payroll Settings | `probation_coefficient` | Float | — | `lunch_rate_per_day` | không | Custom Field trong fixtures | 09/12/2026 |
| Payroll Settings | `insurance_section` | Section Break | — | `probation_coefficient` | không | Custom Field trong fixtures | 09/12/2026 |
| Payroll Settings | `insurance_company_rate` | Float | — | `insurance_section` | không | Custom Field trong fixtures | 09/12/2026 |
| Payroll Settings | `column_break_ins` | Column Break | — | `insurance_company_rate` | không | Custom Field trong fixtures | 09/12/2026 |
| Payroll Settings | `insurance_employee_rate` | Float | — | `column_break_ins` | không | Custom Field trong fixtures | 09/12/2026 |
| Payroll Settings | `union_fee_rate` | Float | — | `insurance_employee_rate` | không | Custom Field trong fixtures | 09/12/2026 |
| Payroll Settings | `tax_section` | Section Break | — | `union_fee_rate` | không | Custom Field trong fixtures | 09/12/2026 |
| Payroll Settings | `tax_brackets` | Table | Mvl Tax Bracket | `tax_section` | không | Custom Field trong fixtures (Task 13, cùng DocType con của module `Miyano Payroll`) | 09/12/2026 |
| Payroll Settings | `grossup_section` | Section Break | — | `tax_brackets` | không | Custom Field trong fixtures (Task 13) | 09/12/2026 |
| Payroll Settings | `grossup_brackets` | Table | Mvl Grossup Bracket | `grossup_section` | không | Custom Field trong fixtures (Task 13, cùng DocType con của module `Miyano Payroll`) | 09/12/2026 |

### 7.3 Thuộc tính fork đổi trong JSON chuẩn → Property Setter

Giá trị lấy từ JSON của fork, bỏ qua `row_format`, `modified`, `modified_by`. Kiểu thuộc tính theo `docfield_properties` /
`doctype_properties` của Customize Form. Property Setter mới có `is_system_generated = 1` ("Reset to defaults" của
Customize Form không xoá). Test: `test_changed_properties_match_fork`, `test_salary_slip_day_precisions`.

| Property Setter | giá trị fork | 15.64.12 | cách | xong |
|---|---|---|---|---|
| `Attendance Request-reason-options` | `Work From Home On Duty Remote Work Misse…` | `Work From Home On Duty` | fixtures fork, chép nguyên văn | 09/12/2026 |
| `Attendance Request-half_day-depends_on` | `eval:doc.from_date && doc.to_date && doc…` | (bỏ) | Property Setter trong fixtures | 09/12/2026 |
| `Attendance Request-half_day-description` | `Chỉ chọn được khi Từ ngày và Đến ngày là…` | (bỏ) | Property Setter trong fixtures | 09/12/2026 |
| `Attendance Request-half_day_date-description` | `Tự lấy theo Từ ngày khi chọn nửa ngày.` | (bỏ) | Property Setter trong fixtures | 09/12/2026 |
| `Attendance Request-half_day_date-hidden` | `1` | (bỏ) | Property Setter trong fixtures | 09/12/2026 |
| `Attendance Request-half_day_date-mandatory_depends_on` | (bỏ) | `half_day` | Property Setter trong fixtures | 09/12/2026 |
| `Attendance Request-half_day_date-read_only` | `1` | (bỏ) | Property Setter trong fixtures | 09/12/2026 |
| `Attendance Request-include_holidays-description` | `Gồm cả ngày KHÔNG phải đi làm — nghỉ cuố…` | `Select if any of the days selected for r…` | Property Setter trong fixtures | 09/12/2026 |
| `Attendance Request-include_holidays-label` | `Include Non-Working Days` | `Include Holidays` | Property Setter trong fixtures | 09/12/2026 |
| `Employee Checkin-time-read_only_depends_on` | (bỏ) | `eval:doc.attendance;` | Property Setter trong fixtures | 09/12/2026 |
| `Expense Claim-main-track_changes` | `1` | (bỏ) | Property Setter trong fixtures | 09/12/2026 |
| `Expense Claim-expense_details-label` | `Expense` | (bỏ) | Property Setter trong fixtures | 09/12/2026 |
| `Leave Allocation-expired-hidden` | `0` | `1` | Property Setter trong fixtures | 09/12/2026 |
| `Leave Allocation-expired-read_only` | `0` | `1` | Property Setter trong fixtures | 09/12/2026 |
| `Shift Location-latitude-precision` | `5` | (bỏ) | Property Setter trong fixtures | 09/12/2026 |
| `Shift Location-longitude-precision` | `5` | (bỏ) | Property Setter trong fixtures | 09/12/2026 |
| `Shift Type-main-documentation` | (bỏ) | `https://docs.frappe.io/hr/shift-type` | Property Setter trong fixtures | 09/12/2026 |
| `Shift Type-mark_auto_attendance_on_holidays-description` | `Ngày nghỉ (T7/CN/lễ) mà nhân viên có chấ…` | `If enabled, auto attendance will be mark…` | Property Setter trong fixtures | 09/12/2026 |
| `Shift Type-mark_auto_attendance_on_holidays-label` | `Mark Auto Attendance on Non-Working Days` | `Mark Auto Attendance on Holidays` | Property Setter trong fixtures | 09/12/2026 |
| `Salary Slip-payment_days-precision` | `2` | (bỏ) | Property Setter trong fixtures | 09/12/2026 |
| `Salary Slip-absent_days-precision` | `2` | (bỏ) | Property Setter trong fixtures | 09/12/2026 |
| `Salary Slip-total_working_days-precision` | `2` | (bỏ) | Property Setter trong fixtures | 09/12/2026 |
| `Salary Slip-leave_without_pay-precision` | `2` | (bỏ) | Property Setter trong fixtures | 09/12/2026 |
| `Leave Allocation-total_leaves_allocated-read_only` | (bỏ) | `1` | **không chuyển — chủ khác trên cloud**: Property Setter "tạo tay" = 1, chủ `custom/*.json` (mục 5.9 ghi chú 3) | 09/12/2026 |
| `Expense Claim-main-field_order` | thứ tự fork | thứ tự gốc | **không chuyển — chủ khác trên cloud**: Property Setter "tạo tay", chủ `custom/*.json` | 09/12/2026 |
| `Travel Request-main-field_order` | thứ tự fork (chỉ thêm `designation`) | thứ tự gốc | **không chuyển — chủ khác trên cloud**: Property Setter "tạo tay", chủ `custom/*.json` | 09/12/2026 |
| `Employee Checkin-time-in_list_view` | (bỏ) | `1` | **không chuyển — chủ khác trên cloud**: Property Setter "code / hệ thống" = 1, giữ trong DB | 09/12/2026 |
| `Attendance-status-search_index` | (bỏ) | `1` | không chuyển: chỉ là chỉ mục DB, người dùng không thấy khác | 09/12/2026 |
| `Attendance-half_day_status-depends_on` | `eval: doc.status == "Half Day"` | `eval:doc.status=="Half Day";` | không chuyển: cùng điều kiện, chỉ khác khoảng trắng và dấu `;` | 09/12/2026 |
| `Employee Checkin-main-naming_rule` | `Expression` | `Expression (old style)` | không chuyển: `autoname` hai bản giống nhau (`EMP-CKIN-.MM.-.YYYY.-.######`), `naming_rule` không đổi cách đặt tên | 09/12/2026 |
| `Expense Claim-main-name_case` | (bỏ) | `Title Case` | không chuyển: frappe 15 không đọc `name_case` ở Python hay JS | 09/12/2026 |
| Travel Request: `links` | Expense Claim, Employee Advance qua `travel_request` | không có | hook `override_doctype_dashboards` → `miyano_hrm.miyano_business_trip.dashboards.travel_request`; test `test_travel_request_connections` | 09/12/2026 |

### 7.4 Quyền fork đổi trên Leave Allocation và Payroll Settings

Không tạo Custom DocPerm (spec mục 5.3). Cả hai DocType đã có Custom DocPerm trên cloud do RBAC ghi ngày 26/10/2026,
nên quyền trong JSON không có hiệu lực. Chữ theo ô ma trận RBAC: C tạo, R đọc, W sửa, D xoá, S gửi, X huỷ, A sửa đổi,
P in, E email, B báo cáo, O xuất, I nhập, H chia sẻ. Cột RBAC là ô ma trận `doctypes_hrms.json` sau khi
`expand.py` mở rộng (thêm B cho dòng có R, G1 thêm System Manager R và MVL Viewer RP). Cloud khớp ma trận ở mọi dòng.

| DocType | vai trò | 15.64.12 (gốc) | fork `0c2e5de` | cloud (Custom DocPerm) | ma trận RBAC | lệch với ý fork |
|---|---|---|---|---|---|---|
| Leave Allocation | HR Manager | CRWDSXAPEBOIH | CRWDSPEBOH (bỏ X, A, I) | CRWSXAB | `CRWSXA` → CRWSXAB | fork bỏ huỷ và sửa đổi; RBAC cho cả hai. Fork giữ D, P, E, O, H; RBAC không cho |
| Leave Allocation | HR User | CRWDSXAPEBH | CRWDSPEBOH (bỏ X, A; thêm O) | CRWB | `CRW` → CRWB | fork cho gửi (S), xoá, in, email, xuất, chia sẻ; RBAC không cho. Không huỷ, không sửa đổi: khớp |
| Leave Allocation | Employee | — | — | RB | `R`, phạm vi `e` → RB | RBAC thêm, fork không có dòng này |
| Leave Allocation | MVL Department Head | — | — | RB | `R`, phạm vi `d` → RB | RBAC thêm |
| Leave Allocation | System Manager | — | — | RB | G1 → RB | RBAC thêm |
| Leave Allocation | MVL Viewer | — | — | RPB | G1 → RPB | RBAC thêm |
| Payroll Settings | System Manager | CRWPEH | CRWPEH (giữ như gốc) | RB | G1 → RB | fork và bản gốc cho sửa; RBAC chỉ cho đọc |
| Payroll Settings | HR Manager | — | CRWPEH (fork thêm) | RWB | `RW` → RWB | ý chính khớp (HR Manager sửa được tham số lương MVL); fork cho thêm tạo, in, email, chia sẻ |
| Payroll Settings | Accounts Manager | — | — | RB | `R` → RB | RBAC thêm |
| Payroll Settings | MVL Viewer | — | — | RPB | G1 → RPB | RBAC thêm |

Chỗ lệch đã ghi cho người phụ trách RBAC quyết: `docs/cho-nguoi-dung.md` mục Q-T5-1 (Leave Allocation), Q-T5-2 (Payroll
Settings). Production không đổi vì Custom DocPerm là dữ liệu, `migrate` không đụng.

### 7.5 Phần của Task 5 chờ task sau

Không dùng kiểu "có DocType thì làm": phần nào cần DocType hay trường của task sau thì chuyển cùng task đó.

| phần | lý do | task | xong |
|---|---|---|---|
| 8 Custom Field Attendance (`custom_attendance_code`, `custom_morning_code`, `custom_afternoon_code`, `custom_work_credit`, `custom_lunch`, `custom_lunch_override`, `custom_lunch_kept`, `custom_auto_filled`) | 3 trường Link tới Attendance Code; 5 trường còn lại có `insert_after` nối chuỗi từ chúng | 7 | 09/12/2026: `fixtures/custom_field.json` + `FIXTURE_CUSTOM_FIELDS`, migrate `miyano2` tạo đủ |
| Custom Field `Leave Type-custom_attendance_code`, `Leave Application-custom_attendance_code` | Link tới Attendance Code | 7 | 09/12/2026 |
| Custom Field `Expense Claim-custom_business_trip` | Link tới Business Trip | 12 | 09/12/2026: `fixtures/custom_field.json` + `FIXTURE_CUSTOM_FIELDS`, migrate `miyano2` tạo (`options = Business Trip`) |
| Custom Field Payroll Settings `tax_brackets`, `grossup_brackets`, `grossup_section` | Table cần DocType con MVL; `grossup_section` có `insert_after` là `tax_brackets` | 13 | 09/12/2026: `fixtures/custom_field.json` + `FIXTURE_CUSTOM_FIELDS`, migrate `miyano2` tạo; `test_fork_standard_fields` |
| `seed_master_data`, `insert_seed`, `seed_records`, `leave_types_without_code` và 6 test của chúng | cần DocType Attendance Code (mã công là mỏ neo). File `seed_data/*.json` đã chép ở Task 5 | 7 | 09/12/2026: nối vào `ensure_defaults`; 6 test ở `miyano_hrm/tests/test_setup_vn_defaults.py`. Migrate đầu trên `miyano2` gieo 7 Loại nghỉ thiếu + 17 mã, không sửa Loại nghỉ có sẵn |
| `warn_shifts_without_working_days` | gọi `work_schedule` (Task 6) | 6 | 09/12/2026: nối vào `ensure_defaults` (khoá `shifts_without_working_days`), test `TestShiftsWithoutWorkingDays` |
| role `COO`, Workflow State, Workflow Action Master trong `ensure_defaults`; 2 test Workflow/role của fork viết lại theo Q4 | phần của Business Trip | 12 | 09/12/2026: `ensure_business_trip_defaults`, 4 test `TestBusinessTripDefaults`; không Workflow. `WF-BT` (RBAC, `miyano_erp` `develop`) khớp tên 6 trạng thái và 5 hành động của `business_trip.py` (đối chiếu từng chuỗi) |
| `test_tax_id_translated_to_mst` | cần `miyano_hrm/translations/vi.csv` | 17 | 10/12/2026: `vi.csv` của `miyano_hrm` có "Tax ID,Mã số thuế"; test chạy xanh |
| giá trị tham số MVL trên Payroll Settings ở site mới | `setup_mvl.ensure_mvl_defaults` ghi; Custom Field chỉ có `default`, Single đã có bản ghi thì không áp | 13 | 09/12/2026: `after_install` (sau `sync_own_fixtures`) và `after_migrate`; migrate `miyano2` gieo tham số + 5 bậc thuế + 5 bậc quy đổi |

### 7.6 Đo trên `miyano2` (09/12/2026)

- `Attendance Request-custom_approver`: `miyano_erp` (`tuy_bien.json`) đã tạo trước với `module = Miyano HR`. `sync_fixtures`
  xoá rồi chèn bản của fixtures fork (`module` trống). Nhãn, mô tả, `insert_after`, `options` hai bản giống nhau. Task 16
  bỏ trường này khỏi `tuy_bien.json`.
- `Employee Checkin-verification_image-in_list_view = 1` (`tuy_bien.json` của `miyano_erp`; trên cloud là bản "code / hệ
  thống") được `miyano_erp` tạo ở `after_migrate` ngay khi trường có. Ngoài `migrate`, `validate_fields` của Frappe báo
  "'In List View' not allowed for type Attach Image" khi lưu Customize Form hay Custom Field của Employee Checkin. Lúc
  `migrate` luật này không chạy (`frappe.flags.in_migrate`), nên go-live không vướng. Production đang có cùng tình trạng
  với trường chuẩn của fork, không do việc tách: ghi ở `docs/cho-nguoi-dung.md` mục N3.
- Salary Slip `so_nguoi_phu_thuoc`, `ma_chinh_sach_bhxh` lấy (`fetch_from`) từ trường cùng tên trên Employee. Trên
  production hai trường này nằm trong JSON Employee của `mvl26/erpnext`; trên bench2 là Custom Field của `miyano_erp`
  (module `Miyano Core`). Site không có hai trường này (CI chỉ cài `miyano_hrm`) sẽ lỗi cột khi lưu Salary Slip có nhân
  viên. Task 16 (Q3: tuỳ biến Employee về `miyano_hrm`) quyết chủ của hai trường Employee.
- Sau `migrate`: 24 trường chuẩn có trong meta, mọi thuộc tính khớp DocField fork; số bản ghi Employee, Attendance,
  Expense Claim, Employee Advance, Employee Checkin, Travel Request, Salary Slip, Leave Type và bản ghi Singles của Payroll
  Settings không đổi so với trước `migrate`.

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
| A | `.claude/settings.json` | 20 | 21 |  |  |  |
| A | `.claude/skills/code_structure/SKILL.md` | 75 | 21 |  |  |  |
| M | `.pre-commit-config.yaml` | 11 | 15 |  |  |  |
| A | `CLAUDE.md` | 94 | 21 |  |  |  |
| D | `CODE_OF_CONDUCT.md` | 28 | 15 |  |  |  |
| M | `README.md` | 56 | 15 |  |  |  |
| M | `commitlint.config.js` | 2 | 15 |  |  |  |
| A | `docs/Bang_Cham_Cong_06-2026_final.xlsx` | nhị phân | 21 |  |  |  |
| A | `docs/Cong_thuc_tinh_luong_MVL.md` | 283 | 21 |  |  |  |
| A | `docs/MVL_05.25_bang_luong.xlsx` | nhị phân | 21 |  |  |  |
| A | `docs/SPEC.md` | 98 | 21 |  |  |  |
| A | `docs/Salary_template_clean.xlsx` | nhị phân | 21 |  |  |  |
| A | `docs/audit-roadmap-2026-07-16.md` | 126 | 21 |  |  |  |
| A | `docs/audit-timekeeping-leave-2026-09-23.md` | 523 | 21 |  |  |  |
| A | `docs/audit-work-schedule-integration-2026-08-30.md` | 137 | 21 |  |  |  |
| A | `docs/bao-cao-data-test-an-trua.md` | 154 | 21 |  |  |  |
| R | `hrms.png` → `docs/hrms.png` | 0 | 17 |  |  |  |
| A | `docs/huong-dan-test-demo-bang-luong.md` | 85 | 21 |  |  |  |
| A | `docs/nghiem-thu-bang-luong-xlsx.md` | 183 | 21 |  |  |  |
| A | `docs/spec/attendance-code-as-anchor.md` | 223 | 21 |  |  |  |
| A | `docs/spec/attendance-code-timekeeping.md` | 176 | 21 |  |  |  |
| A | `docs/spec/attendance-exempt-employees.md` | 268 | 21 |  |  |  |
| A | `docs/spec/attendance-report-employee-selection.md` | 99 | 21 |  |  |  |
| A | `docs/spec/attendance-request-vs-leave.md` | 137 | 21 |  |  |  |
| A | `docs/spec/attendance-sheet-color-coding.md` | 80 | 21 |  |  |  |
| A | `docs/spec/attendance-xlsx-export.md` | 191 | 21 |  |  |  |
| A | `docs/spec/auto-morning-afternoon-attendance.md` | 168 | 21 |  |  |  |
| A | `docs/spec/bang-cong-thang-doctype.md` | 147 | 21 |  |  |  |
| A | `docs/spec/business-trip-workflow.md` | 143 | 21 |  |  |  |
| A | `docs/spec/employee-vn-identity-fields.md` | 41 | 21 |  |  |  |
| A | `docs/spec/employee-working-hours-report.md` | 99 | 21 |  |  |  |
| A | `docs/spec/flex-shift-and-timekeeping-pipeline.md` | 308 | 21 |  |  |  |
| A | `docs/spec/geofence-map-and-default-setup.md` | 122 | 21 |  |  |  |
| A | `docs/spec/leave-entitlement-vn.md` | 120 | 21 |  |  |  |
| A | `docs/spec/leave-single-pool-vn.md` | 104 | 21 |  |  |  |
| A | `docs/spec/leave-type-attendance-code-sync.md` | 53 | 21 |  |  |  |
| A | `docs/spec/lunch-days-attendance.md` | 138 | 21 |  |  |  |
| A | `docs/spec/overtime-registration.md` | 87 | 21 |  |  |  |
| A | `docs/spec/probation-split-payslips.md` | 153 | 21 |  |  |  |
| A | `docs/spec/salary-register-xlsx-export.md` | 142 | 21 |  |  |  |
| A | `docs/spec/vn-holiday-and-symbol-standardization.md` | 198 | 21 |  |  |  |
| A | `docs/spec/vn-payroll-mvl.md` | 147 | 21 |  |  |  |
| A | `docs/spec/work-calendar-single-source.md` | 224 | 21 |  |  |  |
| A | `docs/spec/work-schedule-and-holiday-separation.md` | 402 | 21 |  |  |  |
| A | `docs/spec/work-schedule-integration-hardening.md` | 179 | 21 |  |  |  |
| A | `docs/superpowers/plans/2026-06-30-attendance-working-hours-dashboard.md` | 819 | 21 |  |  |  |
| A | `docs/superpowers/plans/2026-07-31-miyano-rebrand-delicense.md` | 662 | 21 |  |  |  |
| A | `docs/superpowers/specs/2026-06-30-attendance-working-hours-dashboard-design.md` | 99 | 21 |  |  |  |
| A | `docs/superpowers/specs/2026-07-31-miyano-rebrand-delicense-design.md` | 93 | 21 |  |  |  |
| A | `docs/tasks/plan-attendance-code-as-anchor.md` | 1051 | 21 |  |  |  |
| A | `docs/tasks/plan-attendance-code-timekeeping.md` | 93 | 21 |  |  |  |
| A | `docs/tasks/plan-attendance-exempt-preview.md` | 434 | 21 |  |  |  |
| A | `docs/tasks/plan-attendance-exempt.md` | 1207 | 21 |  |  |  |
| A | `docs/tasks/plan-attendance-report-employee-selection.md` | 37 | 21 |  |  |  |
| A | `docs/tasks/plan-attendance-request.md` | 57 | 21 |  |  |  |
| A | `docs/tasks/plan-attendance-sheet-color-coding.md` | 87 | 21 |  |  |  |
| A | `docs/tasks/plan-auto-morning-afternoon.md` | 488 | 21 |  |  |  |
| A | `docs/tasks/plan-bang-cong-thang.md` | 20 | 21 |  |  |  |
| A | `docs/tasks/plan-cong-tac.md` | 20 | 21 |  |  |  |
| A | `docs/tasks/plan-employee-working-hours-report.md` | 79 | 21 |  |  |  |
| A | `docs/tasks/plan-english-naming-standardization.md` | 199 | 21 |  |  |  |
| A | `docs/tasks/plan-flex-shift-and-timekeeping-pipeline.md` | 229 | 21 |  |  |  |
| A | `docs/tasks/plan-geofence-and-defaults.md` | 73 | 21 |  |  |  |
| A | `docs/tasks/plan-leave-entitlement-and-identity.md` | 69 | 21 |  |  |  |
| A | `docs/tasks/plan-leave-single-pool.md` | 216 | 21 |  |  |  |
| A | `docs/tasks/plan-lunch-auto-and-override.md` | 84 | 21 |  |  |  |
| A | `docs/tasks/plan-lunch-days-attendance.md` | 33 | 21 |  |  |  |
| A | `docs/tasks/plan-miyano-payslip-types-todo.md` | 28 | 21 |  |  |  |
| A | `docs/tasks/plan-miyano-payslip-types.md` | 243 | 21 |  |  |  |
| A | `docs/tasks/plan-probation-split-payslips.md` | 140 | 21 |  |  |  |
| A | `docs/tasks/plan-prod-deploy.md` | 102 | 21 |  |  |  |
| A | `docs/tasks/plan-vn-holiday-and-symbol.md` | 508 | 21 |  |  |  |
| A | `docs/tasks/plan-vn-payroll-mvl.md` | 437 | 21 |  |  |  |
| A | `docs/tasks/plan-work-calendar-single-source.md` | 284 | 21 |  |  |  |
| A | `docs/tasks/plan-work-schedule-and-holiday-separation.md` | 899 | 21 |  |  |  |
| A | `docs/tasks/plan-work-schedule-integration-hardening.md` | 318 | 21 |  |  |  |
| A | `docs/tasks/plan.md` | 29 | 21 |  |  |  |
| A | `docs/vi_backup.csv` | 846 | 21 |  |  |  |
| R | `frontend/.eslintrc.js` → `frontend/.eslintrc.cjs` | 0 | 18 |  |  |  |
| M | `frontend/index.html` | 4 | 18 |  |  |  |
| M | `frontend/package.json` | 2 | 18 |  |  |  |
| M | `frontend/public/favicon.png` | nhị phân | 18 |  |  |  |
| A | `frontend/public/logo-miyano.png` | nhị phân | 18 |  |  |  |
| M | `frontend/src/components/AttendanceRequestItem.vue` | 2 | 18 |  |  |  |
| M | `frontend/src/components/BaseLayout.vue` | 2 | 18 |  |  |  |
| M | `frontend/src/components/InstallPrompt.vue` | 4 | 18 |  |  |  |
| D | `frontend/src/components/icons/FrappeHRLogo.vue` | 29 | 18 |  |  |  |
| D | `frontend/src/components/icons/FrappeHRLogoType.vue` | 49 | 18 |  |  |  |
| A | `frontend/src/components/icons/MiyanoLogo.vue` | 8 | 18 |  |  |  |
| M | `frontend/src/router/attendance.js` | 3 | 18 |  |  |  |
| M | `frontend/src/views/Login.vue` | 10 | 18 |  |  |  |
| M | `frontend/src/views/attendance/AttendanceRequestForm.vue` | 62 | 18 |  |  |  |
| M | `frontend/src/views/leave/Form.vue` | 38 | 18 |  |  |  |
| M | `frontend/vite.config.js` | 7 | 18 |  |  |  |
| M | `frontend/yarn.lock` | 20 | 18 |  |  |  |
| M | `hrms/api/__init__.py` | 24 | 6 |  |  |  |
| A | `hrms/attendance_payroll_consistency.py` | 68 | 13 |  |  |  |
| M | `hrms/controllers/employee_boarding_controller.py` | 24 | 15 |  |  |  |
| A | `hrms/db_utils.py` | 15 | 5 |  |  |  |
| A | `hrms/fixtures/custom_field.json` | 1712 | 5 |  |  |  |
| A | `hrms/fixtures/property_setter.json` | 17 | 5 |  |  |  |
| M | `hrms/hooks.py` | 303 | 5-17 |  |  |  |
| A | `hrms/hr/attendance_category.py` | 30 | 7 |  |  |  |
| A | `hrms/hr/attendance_code_sync.py` | 174 | 7 |  |  |  |
| A | `hrms/hr/attendance_exempt.py` | 329 | 8 |  |  |  |
| A | `hrms/hr/attendance_legend.py` | 91 | 7 |  |  |  |
| A | `hrms/hr/attendance_review.py` | 297 | 9 |  |  |  |
| A | `hrms/hr/attendance_xlsx.py` | 273 | 9 |  |  |  |
| A | `hrms/hr/dashboard_chart/working_hours_by_department/working_hours_by_department.json` | 21 | 14 |  |  |  |
| A | `hrms/hr/dashboard_chart/working_hours_by_week/working_hours_by_week.json` | 21 | 14 |  |  |  |
| A | `hrms/hr/dashboard_chart_source/working_hours_by_department/__init__.py` | 0 | 14 |  |  |  |
| A | `hrms/hr/dashboard_chart_source/working_hours_by_department/working_hours_by_department.js` | 39 | 14 |  |  |  |
| A | `hrms/hr/dashboard_chart_source/working_hours_by_department/working_hours_by_department.json` | 13 | 14 |  |  |  |
| A | `hrms/hr/dashboard_chart_source/working_hours_by_department/working_hours_by_department.py` | 24 | 14 |  |  |  |
| A | `hrms/hr/dashboard_chart_source/working_hours_by_week/__init__.py` | 0 | 14 |  |  |  |
| A | `hrms/hr/dashboard_chart_source/working_hours_by_week/working_hours_by_week.js` | 39 | 14 |  |  |  |
| A | `hrms/hr/dashboard_chart_source/working_hours_by_week/working_hours_by_week.json` | 13 | 14 |  |  |  |
| A | `hrms/hr/dashboard_chart_source/working_hours_by_week/working_hours_by_week.py` | 24 | 14 |  |  |  |
| M | `hrms/hr/doctype/attendance/attendance.json` | 11 | 5 |  |  |  |
| M | `hrms/hr/doctype/attendance/attendance.py` | 456 | 6,7 |  |  |  |
| A | `hrms/hr/doctype/attendance/test_attendance_code_bridge.py` | 312 | 7 |  |  |  |
| A | `hrms/hr/doctype/attendance/test_code_resync_on_leave_record.py` | 320 | 7 |  |  |  |
| A | `hrms/hr/doctype/attendance/test_lunch_flag.py` | 570 | 7 |  |  |  |
| A | `hrms/hr/doctype/attendance/test_vn_day_classifier.py` | 104 | 7 |  |  |  |
| A | `hrms/hr/doctype/attendance/test_vn_half_day_classifier.py` | 253 | 7 |  |  |  |
| A | `hrms/hr/doctype/attendance/vn_day_classifier.py` | 131 | 7 |  |  |  |
| A | `hrms/hr/doctype/attendance_code/__init__.py` | 0 | 7 |  |  |  |
| A | `hrms/hr/doctype/attendance_code/attendance_code.js` | 4 | 7 |  |  |  |
| A | `hrms/hr/doctype/attendance_code/attendance_code.json` | 135 | 7 |  |  |  |
| A | `hrms/hr/doctype/attendance_code/attendance_code.py` | 40 | 7 |  |  |  |
| A | `hrms/hr/doctype/attendance_code/test_attendance_code.py` | 91 | 7 |  |  |  |
| A | `hrms/hr/doctype/attendance_code/test_attendance_code_fixtures.py` | 112 | 7 |  |  |  |
| A | `hrms/hr/doctype/attendance_correction_log/__init__.py` | 0 | 7 |  |  |  |
| A | `hrms/hr/doctype/attendance_correction_log/attendance_correction_log.json` | 196 | 7 |  |  |  |
| A | `hrms/hr/doctype/attendance_correction_log/attendance_correction_log.py` | 41 | 7 |  |  |  |
| A | `hrms/hr/doctype/attendance_correction_log/test_attendance_correction_log.py` | 65 | 7 |  |  |  |
| M | `hrms/hr/doctype/attendance_request/attendance_request.js` | 20 | 11 |  |  |  |
| M | `hrms/hr/doctype/attendance_request/attendance_request.json` | 13 | 5 |  |  |  |
| M | `hrms/hr/doctype/attendance_request/attendance_request.py` | 90 | 11 |  |  |  |
| A | `hrms/hr/doctype/attendance_request/attendance_request_miyano.py` | 314 | 11 |  |  |  |
| M | `hrms/hr/doctype/attendance_request/test_attendance_request.py` | 59 | 11 |  |  |  |
| A | `hrms/hr/doctype/attendance_request/test_attendance_request_miyano.py` | 850 | 11 |  |  |  |
| A | `hrms/hr/doctype/business_trip/__init__.py` | 0 | 12 |  |  |  |
| A | `hrms/hr/doctype/business_trip/business_trip.js` | 16 | 12 |  |  |  |
| A | `hrms/hr/doctype/business_trip/business_trip.json` | 235 | 12 |  |  |  |
| A | `hrms/hr/doctype/business_trip/business_trip.py` | 211 | 12 |  |  |  |
| A | `hrms/hr/doctype/business_trip/test_business_trip.py` | 236 | 12 |  |  |  |
| A | `hrms/hr/doctype/business_trip_traveler/__init__.py` | 0 | 12 |  |  |  |
| A | `hrms/hr/doctype/business_trip_traveler/business_trip_traveler.json` | 75 | 12 |  |  |  |
| A | `hrms/hr/doctype/business_trip_traveler/business_trip_traveler.py` | 3 | 12 |  |  |  |
| M | `hrms/hr/doctype/compensatory_leave_request/compensatory_leave_request.py` | 13 | 11 |  |  |  |
| M | `hrms/hr/doctype/employee_advance/employee_advance.json` | 19 | 5 |  |  |  |
| M | `hrms/hr/doctype/employee_advance/test_employee_advance.py` | 12 | 12 |  |  |  |
| M | `hrms/hr/doctype/employee_checkin/employee_checkin.js` | 39 | 8 |  |  |  |
| M | `hrms/hr/doctype/employee_checkin/employee_checkin.json` | 21 | 5 |  |  |  |
| M | `hrms/hr/doctype/employee_checkin/employee_checkin.py` | 115 | 8 |  |  |  |
| M | `hrms/hr/doctype/employee_checkin/test_employee_checkin.py` | 160 | 8 |  |  |  |
| A | `hrms/hr/doctype/employee_checkin/test_outside_schedule.py` | 211 | 8 |  |  |  |
| M | `hrms/hr/doctype/employee_transfer/test_employee_transfer.py` | 16 | 15 |  |  |  |
| M | `hrms/hr/doctype/expense_claim/expense_claim.json` | 42 | 5 |  |  |  |
| M | `hrms/hr/doctype/expense_claim/test_expense_claim.py` | 23 | 12 |  |  |  |
| A | `hrms/hr/doctype/expense_invoice/__init__.py` | 0 | 12 |  |  |  |
| A | `hrms/hr/doctype/expense_invoice/expense_invoice.json` | 162 | 12 |  |  |  |
| A | `hrms/hr/doctype/expense_invoice/expense_invoice.py` | 3 | 12 |  |  |  |
| M | `hrms/hr/doctype/full_and_final_statement/test_full_and_final_statement.py` | 8 | 15 |  |  |  |
| M | `hrms/hr/doctype/leave_allocation/leave_allocation.json` | 18 | 5 |  |  |  |
| M | `hrms/hr/doctype/leave_application/leave_application.py` | 72 | 6,11 |  |  |  |
| A | `hrms/hr/doctype/leave_application/leave_attendance_code.py` | 132 | 11 |  |  |  |
| A | `hrms/hr/doctype/leave_application/test_half_day_leave_payroll.py` | 78 | 11 |  |  |  |
| M | `hrms/hr/doctype/leave_application/test_leave_application.py` | 137 | 11 |  |  |  |
| A | `hrms/hr/doctype/leave_application/test_leave_attendance_code.py` | 193 | 11 |  |  |  |
| A | `hrms/hr/doctype/leave_application/test_leave_code_on_existing_attendance.py` | 164 | 11 |  |  |  |
| A | `hrms/hr/doctype/leave_application/test_leave_type_code_gate.py` | 111 | 11 |  |  |  |
| M | `hrms/hr/doctype/leave_type/leave_type.js` | 7 | 7 |  |  |  |
| A | `hrms/hr/doctype/monthly_attendance_sheet/__init__.py` | 0 | 10 |  |  |  |
| A | `hrms/hr/doctype/monthly_attendance_sheet/monthly_attendance_sheet.js` | 181 | 10 |  |  |  |
| A | `hrms/hr/doctype/monthly_attendance_sheet/monthly_attendance_sheet.json` | 218 | 10 |  |  |  |
| A | `hrms/hr/doctype/monthly_attendance_sheet/monthly_attendance_sheet.py` | 462 | 10 |  |  |  |
| A | `hrms/hr/doctype/monthly_attendance_sheet/test_monthly_attendance_sheet.py` | 682 | 10 |  |  |  |
| A | `hrms/hr/doctype/monthly_attendance_sheet_detail/__init__.py` | 0 | 10 |  |  |  |
| A | `hrms/hr/doctype/monthly_attendance_sheet_detail/monthly_attendance_sheet_detail.json` | 380 | 10 |  |  |  |
| A | `hrms/hr/doctype/monthly_attendance_sheet_detail/monthly_attendance_sheet_detail.py` | 3 | 10 |  |  |  |
| A | `hrms/hr/doctype/mvl_grossup_bracket/__init__.py` | 0 | 13 |  |  |  |
| A | `hrms/hr/doctype/mvl_grossup_bracket/mvl_grossup_bracket.json` | 50 | 13 |  |  |  |
| A | `hrms/hr/doctype/mvl_grossup_bracket/mvl_grossup_bracket.py` | 3 | 13 |  |  |  |
| A | `hrms/hr/doctype/mvl_tax_bracket/__init__.py` | 0 | 13 |  |  |  |
| A | `hrms/hr/doctype/mvl_tax_bracket/mvl_tax_bracket.json` | 50 | 13 |  |  |  |
| A | `hrms/hr/doctype/mvl_tax_bracket/mvl_tax_bracket.py` | 3 | 13 |  |  |  |
| M | `hrms/hr/doctype/shift_assignment_tool/test_shift_assignment_tool.py` | 6 | 8 |  |  |  |
| M | `hrms/hr/doctype/shift_location/shift_location.js` | 45 | 8 |  |  |  |
| M | `hrms/hr/doctype/shift_location/shift_location.json` | 25 | 5 |  |  |  |
| M | `hrms/hr/doctype/shift_type/shift_type.json` | 8 | 5 |  |  |  |
| M | `hrms/hr/doctype/shift_type/shift_type.py` | 85 | 8 |  |  |  |
| M | `hrms/hr/doctype/shift_type/test_shift_type.py` | 316 | 8 |  |  |  |
| M | `hrms/hr/doctype/travel_request/travel_request.json` | 25 | 5 |  |  |  |
| M | `hrms/hr/doctype/upload_attendance/upload_attendance.py` | 23 | 6 |  |  |  |
| A | `hrms/hr/doctype/work_calendar_day/__init__.py` | 0 | 6 |  |  |  |
| A | `hrms/hr/doctype/work_calendar_day/work_calendar_day.json` | 62 | 6 |  |  |  |
| A | `hrms/hr/doctype/work_calendar_day/work_calendar_day.py` | 16 | 6 |  |  |  |
| A | `hrms/hr/doctype/work_calendar_settings/__init__.py` | 0 | 6 |  |  |  |
| A | `hrms/hr/doctype/work_calendar_settings/test_work_calendar_settings.py` | 165 | 6 |  |  |  |
| A | `hrms/hr/doctype/work_calendar_settings/work_calendar_settings.js` | 70 | 6 |  |  |  |
| A | `hrms/hr/doctype/work_calendar_settings/work_calendar_settings.json` | 113 | 6 |  |  |  |
| A | `hrms/hr/doctype/work_calendar_settings/work_calendar_settings.py` | 137 | 6 |  |  |  |
| A | `hrms/hr/employee_picker.js` | 114 | 9 |  |  |  |
| A | `hrms/hr/hr_dashboard/working_hours/working_hours.json` | 35 | 14 |  |  |  |
| A | `hrms/hr/leave_type_code.py` | 91 | 7 |  |  |  |
| A | `hrms/hr/number_card/average_working_hours_per_employee/average_working_hours_per_employee.json` | 26 | 14 |  |  |  |
| A | `hrms/hr/number_card/employees_under_target/employees_under_target.json` | 26 | 14 |  |  |  |
| A | `hrms/hr/number_card/total_working_hours_(this_month)/total_working_hours_(this_month).json` | 26 | 14 |  |  |  |
| A | `hrms/hr/page/attendance_review/__init__.py` | 0 | 9 |  |  |  |
| A | `hrms/hr/page/attendance_review/attendance_review.js` | 410 | 9 |  |  |  |
| A | `hrms/hr/page/attendance_review/attendance_review.json` | 26 | 9 |  |  |  |
| A | `hrms/hr/period_lock.py` | 99 | 8 |  |  |  |
| A | `hrms/hr/print_format/giay_di_duong/__init__.py` | 0 | 12 |  |  |  |
| A | `hrms/hr/print_format/giay_di_duong/giay_di_duong.json` | 27 | 12 |  |  |  |
| A | `hrms/hr/print_format/monthly_attendance_sheet/__init__.py` | 0 | 10 |  |  |  |
| A | `hrms/hr/print_format/monthly_attendance_sheet/monthly_attendance_sheet.json` | 27 | 10 |  |  |  |
| A | `hrms/hr/print_format/phieu_luong_mvl/__init__.py` | 0 | 13 |  |  |  |
| A | `hrms/hr/print_format/phieu_luong_mvl/phieu_luong_mvl.json` | 27 | 13 |  |  |  |
| A | `hrms/hr/print_format/qd_cu_di_cong_tac/__init__.py` | 0 | 12 |  |  |  |
| A | `hrms/hr/print_format/qd_cu_di_cong_tac/qd_cu_di_cong_tac.json` | 27 | 12 |  |  |  |
| A | `hrms/hr/report/employee_working_hours/__init__.py` | 0 | 14 |  |  |  |
| A | `hrms/hr/report/employee_working_hours/employee_working_hours.js` | 69 | 14 |  |  |  |
| A | `hrms/hr/report/employee_working_hours/employee_working_hours.json` | 32 | 14 |  |  |  |
| A | `hrms/hr/report/employee_working_hours/employee_working_hours.py` | 361 | 14 |  |  |  |
| A | `hrms/hr/report/employee_working_hours/test_employee_working_hours.py` | 332 | 14 |  |  |  |
| M | `hrms/hr/report/employees_working_on_a_holiday/employees_working_on_a_holiday.py` | 54 | 6 |  |  |  |
| M | `hrms/hr/report/employees_working_on_a_holiday/test_employees_working_on_a_holiday.py` | 104 | 6 |  |  |  |
| M | `hrms/hr/report/leave_ledger/test_leave_ledger.py` | 17 | 11 |  |  |  |
| A | `hrms/hr/report/monthly_attendance_report/__init__.py` | 0 | 9 |  |  |  |
| A | `hrms/hr/report/monthly_attendance_report/monthly_attendance_report.js` | 422 | 9 |  |  |  |
| A | `hrms/hr/report/monthly_attendance_report/monthly_attendance_report.json` | 26 | 9 |  |  |  |
| A | `hrms/hr/report/monthly_attendance_report/monthly_attendance_report.py` | 624 | 9 |  |  |  |
| A | `hrms/hr/report/monthly_attendance_report/test_attendance_xlsx.py` | 391 | 9 |  |  |  |
| A | `hrms/hr/report/monthly_attendance_report/test_monthly_attendance_report.py` | 820 | 9 |  |  |  |
| M | `hrms/hr/report/monthly_attendance_sheet/monthly_attendance_sheet.js` | 7 | 9 |  |  |  |
| M | `hrms/hr/report/monthly_attendance_sheet/monthly_attendance_sheet.py` | 105 | 9 |  |  |  |
| M | `hrms/hr/report/monthly_attendance_sheet/test_monthly_attendance_sheet.py` | 100 | 9 |  |  |  |
| M | `hrms/hr/report/shift_attendance/test_shift_attendance.py` | 122 | 8 |  |  |  |
| A | `hrms/hr/tests/test_attendance_category.py` | 55 | 7 |  |  |  |
| A | `hrms/hr/tests/test_attendance_code_sync.py` | 279 | 7 |  |  |  |
| A | `hrms/hr/tests/test_attendance_exempt.py` | 875 | 8 |  |  |  |
| A | `hrms/hr/tests/test_attendance_review.py` | 345 | 9 |  |  |  |
| A | `hrms/hr/tests/test_custom_leave_type_end_to_end.py` | 126 | 7 |  |  |  |
| A | `hrms/hr/tests/test_leave_type_code.py` | 148 | 7 |  |  |  |
| A | `hrms/hr/tests/test_period_lock.py` | 299 | 8 |  |  |  |
| A | `hrms/hr/tests/test_standard_hours.py` | 158 | 6 |  |  |  |
| A | `hrms/hr/tests/test_work_schedule.py` | 288 | 6 |  |  |  |
| A | `hrms/hr/tests/test_working_hours.py` | 253 | 14 |  |  |  |
| M | `hrms/hr/utils.py` | 11 | 8 |  |  |  |
| A | `hrms/hr/work_schedule.py` | 406 | 6 |  |  |  |
| A | `hrms/hr/working_hours.py` | 466 | 14 |  |  |  |
| M | `hrms/hr/workspace/employee_lifecycle/employee_lifecycle.json` | 226 | 17 |  |  |  |
| M | `hrms/hr/workspace/expense_claims/expense_claims.json` | 79 | 17 |  |  |  |
| M | `hrms/hr/workspace/hr/hr.json` | 341 | 17 |  |  |  |
| M | `hrms/hr/workspace/leaves/leaves.json` | 10 | 17 |  |  |  |
| M | `hrms/hr/workspace/performance/performance.json` | 150 | 17 |  |  |  |
| M | `hrms/hr/workspace/recruitment/recruitment.json` | 13 | 17 |  |  |  |
| M | `hrms/hr/workspace/shift_&_attendance/shift_&_attendance.json` | 223 | 17 |  |  |  |
| D | `hrms/hrms.png` | nhị phân | 17 |  |  |  |
| M | `hrms/install.py` | 14 | 15 |  |  |  |
| A | `hrms/miyano_xlsx.py` | 187 | 9 |  |  |  |
| M | `hrms/overrides/company.py` | 46 | 15 |  |  |  |
| M | `hrms/patches.txt` | 16 | 19 |  |  |  |
| M | `hrms/patches/post_install/create_country_fixtures.py` | 7 | 15 |  |  |  |
| D | `hrms/patches/v14_0/create_marginal_relief_field_for_india_localisation.py` | 8 | 15 |  |  |  |
| A | `hrms/patches/v15_0/backfill_attendance_codes.py` | 46 | 7 |  |  |  |
| A | `hrms/patches/v15_0/backfill_sheet_total_paid_days.py` | 58 | 10 |  |  |  |
| M | `hrms/patches/v15_0/check_version_compatibility_with_frappe.py` | 9 | 15 |  |  |  |
| D | `hrms/patches/v15_0/create_marginal_relief_field_for_india_localisation.py` | 8 | 15 |  |  |  |
| A | `hrms/patches/v15_0/merge_mvl_payroll_settings.py` | 61 | 13 |  |  |  |
| A | `hrms/patches/v15_0/recompute_work_credit_as_paid_cong.py` | 44 | 7 |  |  |  |
| A | `hrms/patches/v15_0/remove_weekly_off_from_holiday_list.py` | 81 | 6 |  |  |  |
| A | `hrms/patches/v15_0/rename_bang_cham_cong_thang_report.py` | 8 | 9 |  |  |  |
| A | `hrms/patches/v15_0/rename_bang_cong_thang_doctypes.py` | 21 | 10 |  |  |  |
| A | `hrms/patches/v15_0/rename_bang_luong_mvl_report.py` | 12 | 13 |  |  |  |
| A | `hrms/patches/v15_0/rename_cong_tac_doctypes.py` | 21 | 12 |  |  |  |
| A | `hrms/patches/v15_0/rename_custom_cong.py` | 24 | 7 |  |  |  |
| A | `hrms/patches/v15_0/rename_lunar_holiday_doctype.py` | 21 | 6 |  |  |  |
| A | `hrms/patches/v15_0/rename_sheet_detail_fields.py` | 33 | 10 |  |  |  |
| A | `hrms/patches/v15_0/repair_half_day_leave_other_half_absent.py` | 94 | 11 |  |  |  |
| A | `hrms/patches/v15_0/setup_cong_tac_workflow.py` | 68 | 12 |  |  |  |
| M | `hrms/payroll/doctype/bulk_salary_structure_assignment/test_bulk_salary_structure_assignment.py` | 16 | 15 |  |  |  |
| M | `hrms/payroll/doctype/employee_tax_exemption_declaration/test_employee_tax_exemption_declaration.py` | 289 | 15 |  |  |  |
| M | `hrms/payroll/doctype/employee_tax_exemption_proof_submission/test_employee_tax_exemption_proof_submission.py` | 45 | 15 |  |  |  |
| M | `hrms/payroll/doctype/gratuity/test_gratuity.py` | 35 | 15 |  |  |  |
| M | `hrms/payroll/doctype/payroll_entry/payroll_entry.py` | 35 | 13 |  |  |  |
| M | `hrms/payroll/doctype/payroll_settings/payroll_settings.json` | 141 | 5 |  |  |  |
| M | `hrms/payroll/doctype/payroll_settings/payroll_settings.py` | 13 | 13 |  |  |  |
| M | `hrms/payroll/doctype/salary_slip/salary_slip.json` | 25 | 5 |  |  |  |
| M | `hrms/payroll/doctype/salary_slip/salary_slip.py` | 230 | 13 |  |  |  |
| A | `hrms/payroll/doctype/salary_slip/test_attendance_code_payroll_invariance.py` | 147 | 13 |  |  |  |
| A | `hrms/payroll/doctype/salary_slip/test_exempt_payroll.py` | 52 | 13 |  |  |  |
| M | `hrms/payroll/doctype/salary_slip/test_salary_slip.py` | 291 | 13 |  |  |  |
| A | `hrms/payroll/doctype/salary_slip/test_salary_slip_email.py` | 163 | 13 |  |  |  |
| A | `hrms/payroll/doctype/salary_slip/test_working_days_invariance.py` | 155 | 13 |  |  |  |
| M | `hrms/payroll/doctype/salary_structure_assignment/salary_structure_assignment.json` | 5 | 5 |  |  |  |
| M | `hrms/payroll/module_onboarding/payroll/payroll.json` | 4 | 15 |  |  |  |
| M | `hrms/payroll/print_format/salary_slip_standard/salary_slip_standard.json` | 16 | 13 |  |  |  |
| M | `hrms/payroll/report/income_tax_deductions/income_tax_deductions.py` | 8 | 13 |  |  |  |
| M | `hrms/payroll/report/income_tax_deductions/test_income_tax_deductions.py` | 5 | 13 |  |  |  |
| A | `hrms/payroll/report/mvl_salary_register/__init__.py` | 0 | 13 |  |  |  |
| A | `hrms/payroll/report/mvl_salary_register/mvl_salary_register.js` | 169 | 13 |  |  |  |
| A | `hrms/payroll/report/mvl_salary_register/mvl_salary_register.json` | 26 | 13 |  |  |  |
| A | `hrms/payroll/report/mvl_salary_register/mvl_salary_register.py` | 146 | 13 |  |  |  |
| A | `hrms/payroll/report/mvl_salary_register/test_mvl_salary_register.py` | 161 | 13 |  |  |  |
| A | `hrms/payroll/report/mvl_salary_register/test_salary_xlsx.py` | 395 | 13 |  |  |  |
| M | `hrms/payroll/workspace/payroll/payroll.json` | 14 | 17 |  |  |  |
| M | `hrms/payroll/workspace/salary_payout/salary_payout.json` | 222 | 17 |  |  |  |
| M | `hrms/payroll/workspace/tax_&_benefits/tax_&_benefits.json` | 95 | 17 |  |  |  |
| A | `hrms/payroll_gate.py` | 275 | 13 |  |  |  |
| D | `hrms/public/images/frappe-hr-logo.png` | nhị phân | 17 |  |  |  |
| D | `hrms/public/images/frappe-hr-logo.svg` | 12 | 17 |  |  |  |
| A | `hrms/public/images/miyano-hr-logo.png` | nhị phân | 17 |  |  |  |
| M | `hrms/public/manifest/apple-icon-180.png` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-1125-2436.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-1136-640.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-1170-2532.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-1179-2556.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-1242-2208.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-1242-2688.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-1284-2778.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-1290-2796.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-1334-750.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-1536-2048.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-1620-2160.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-1668-2224.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-1668-2388.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-1792-828.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-2048-1536.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-2048-2732.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-2160-1620.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-2208-1242.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-2224-1668.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-2388-1668.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-2436-1125.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-2532-1170.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-2556-1179.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-2688-1242.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-2732-2048.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-2778-1284.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-2796-1290.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-640-1136.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-750-1334.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/apple-splash-828-1792.jpg` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/favicon-196.png` | nhị phân | 18 |  |  |  |
| D | `hrms/public/manifest/frappe-hr-logo.svg` | 12 | 18 |  |  |  |
| M | `hrms/public/manifest/manifest-icon-192.maskable.png` | nhị phân | 18 |  |  |  |
| M | `hrms/public/manifest/manifest-icon-512.maskable.png` | nhị phân | 18 |  |  |  |
| A | `hrms/rebuild_attendance_from_checkin.py` | 231 | 8 |  |  |  |
| D | `hrms/regional/india/data/salary_components.json` | 44 | 15 |  |  |  |
| D | `hrms/regional/india/setup.py` | 266 | 15 |  |  |  |
| D | `hrms/regional/india/utils.py` | 178 | 15 |  |  |  |
| D | `hrms/regional/united_arab_emirates/setup.py` | 48 | 15 |  |  |  |
| A | `hrms/seed_data/attendance_code.json` | 240 | 5 |  |  |  |
| A | `hrms/seed_data/leave_type.json` | 292 | 5 |  |  |  |
| M | `hrms/setup.py` | 2 | 15 |  |  |  |
| A | `hrms/setup_vn_defaults.py` | 153 | 5 |  |  |  |
| A | `hrms/setup_vn_holiday.py` | 103 | 6 |  |  |  |
| A | `hrms/setup_vn_leave.py` | 174 | 11 |  |  |  |
| A | `hrms/skip_attendance_diag.py` | 252 | 8 |  |  |  |
| D | `hrms/subscription_utils.py` | 139 | 15 |  |  |  |
| A | `hrms/tests/isolation.py` | 54 | 2 |  |  |  |
| A | `hrms/tests/test_backfill_attendance_codes.py` | 59 | 7 |  |  |  |
| A | `hrms/tests/test_employee_identity_fields.py` | 48 | 5 |  |  |  |
| A | `hrms/tests/test_flex_shift_payroll_gate.py` | 158 | 8,13 |  |  |  |
| A | `hrms/tests/test_half_day_leave_other_half.py` | 389 | 7,11 |  |  |  |
| A | `hrms/tests/test_half_day_request_with_checkin.py` | 220 | 8 |  |  |  |
| A | `hrms/tests/test_holiday_separation_e2e.py` | 171 | 6 |  |  |  |
| A | `hrms/tests/test_holiday_separation_migration.py` | 134 | 6 |  |  |  |
| A | `hrms/tests/test_isolation.py` | 32 | 2 |  |  |  |
| A | `hrms/tests/test_leave_on_public_holiday.py` | 114 | 6 |  |  |  |
| A | `hrms/tests/test_manual_attendance_on_rest_day.py` | 115 | 6 |  |  |  |
| A | `hrms/tests/test_merge_mvl_payroll_settings.py` | 106 | 13 |  |  |  |
| A | `hrms/tests/test_payroll_gate.py` | 294 | 13 |  |  |  |
| A | `hrms/tests/test_rebuild_attendance_from_checkin.py` | 85 | 8 |  |  |  |
| A | `hrms/tests/test_setup_vn_defaults.py` | 109 | 5 |  |  |  |
| A | `hrms/tests/test_setup_vn_holiday.py` | 133 | 6 |  |  |  |
| A | `hrms/tests/test_setup_vn_leave.py` | 448 | 11 |  |  |  |
| A | `hrms/tests/test_skip_attendance_diag.py` | 133 | 8 |  |  |  |
| A | `hrms/tests/test_timekeeping_api_permissions.py` | 76 | 9 |  |  |  |
| A | `hrms/tests/test_timekeeping_e2e.py` | 261 | 9 |  |  |  |
| M | `hrms/tests/test_utils.py` | 19 | 6 |  |  |  |
| A | `hrms/tests/test_vn_translations.py` | 48 | 17 |  |  |  |
| A | `hrms/tests/test_work_calendar_fixture.py` | 114 | 6 |  |  |  |
| A | `hrms/tests/test_work_calendar_integration.py` | 129 | 6 |  |  |  |
| A | `hrms/tests/test_workspace_links.py` | 62 | 17 |  |  |  |
| A | `hrms/tests/vn_test_utils.py` | 110 | 2 |  |  |  |
| A | `hrms/tests/work_calendar_fixture.py` | 165 | 6 |  |  |  |
| M | `hrms/translations/bs.csv` | 2 | 17 |  |  |  |
| M | `hrms/translations/de.csv` | 2 | 17 |  |  |  |
| M | `hrms/translations/fa.csv` | 1 | 17 |  |  |  |
| M | `hrms/translations/sv.csv` | 2 | 17 |  |  |  |
| M | `hrms/translations/tr.csv` | 1 | 17 |  |  |  |
| M | `hrms/translations/vi.csv` | 1740 | 17 |  |  |  |
| M | `hrms/uninstall.py` | 11 | 15 |  |  |  |
| M | `hrms/utils/holiday_list.py` | 16 | 6 |  |  |  |
| A | `hrms/vn_payroll/__init__.py` | 0 | 13 |  |  |  |
| A | `hrms/vn_payroll/lunch.py` | 431 | 13 |  |  |  |
| A | `hrms/vn_payroll/mvl.py` | 170 | 13 |  |  |  |
| A | `hrms/vn_payroll/probation_split.py` | 216 | 13 |  |  |  |
| A | `hrms/vn_payroll/salary_slip_hook.py` | 229 | 13 |  |  |  |
| A | `hrms/vn_payroll/salary_xlsx.py` | 541 | 13 |  |  |  |
| A | `hrms/vn_payroll/settings.py` | 35 | 13 |  |  |  |
| A | `hrms/vn_payroll/setup_mvl.py` | 481 | 13 |  |  |  |
| A | `hrms/vn_payroll/sheet_gate.py` | 151 | 13 |  |  |  |
| A | `hrms/vn_payroll/tests/test_lunch.py` | 200 | 13 |  |  |  |
| A | `hrms/vn_payroll/tests/test_mvl.py` | 210 | 13 |  |  |  |
| A | `hrms/vn_payroll/tests/test_packaging.py` | 171 | 13 |  |  |  |
| A | `hrms/vn_payroll/tests/test_payroll_roster.py` | 69 | 13 |  |  |  |
| A | `hrms/vn_payroll/tests/test_probation_split.py` | 401 | 13 |  |  |  |
| A | `hrms/vn_payroll/tests/test_salary_slip_mvl.py` | 489 | 13 |  |  |  |
| A | `hrms/vn_payroll/tests/test_settings.py` | 81 | 13 |  |  |  |
| A | `hrms/vn_payroll/tests/test_setup_mvl.py` | 142 | 13 |  |  |  |
| A | `hrms/vn_payroll/tests/test_sheet_gate.py` | 115 | 13 |  |  |  |
| D | `license.txt` | 561 | 15 |  |  |  |
| M | `package.json` | 14 | 15 |  |  |  |
| M | `pyproject.toml` | 8 | 15 |  |  |  |
| M | `roster/public/favicon.png` | nhị phân | 18 |  |  |  |
| M | `roster/src/components/NavBar.vue` | 6 | 18 |  |  |  |
| D | `roster/src/icons/FrappeHRLogo.vue` | 29 | 18 |  |  |  |
| A | `roster/src/icons/MiyanoLogo.vue` | 8 | 18 |  |  |  |
| A | `scripts/check_file_placement.py` | 209 | 21 |  |  |  |
| A | `scripts/tests/test_check_file_placement.py` | 181 | 21 |  |  |  |
| M | `yarn.lock` | 2618 | 15 |  |  |  |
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
| `hrms/api/__init__.py` | `get_holidays_for_calendar` | trực tiếp; `get_holiday_list_for_employee` | fork đã vá | 6 |  |  |  |
| `hrms/api/__init__.py` | `get_holidays_for_employee` | trực tiếp; `get_holiday_list_for_employee` | fork đã vá | 6 |  |  |  |
| `hrms/api/roster.py` | `get_events` | `get_holidays` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/api/roster.py` | `get_holidays` | trực tiếp; `get_holiday_list_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/controllers/employee_boarding_controller.py` | `EmployeeBoardingController.create_task_and_notify_user` | `get_holiday_list` | chưa vá | — | giữ hành vi production, ngoài phạm vi | fork chỉ sửa mô tả task (`activity_name`), không sửa phần ngày nghỉ | không cần |
| `hrms/controllers/employee_boarding_controller.py` | `EmployeeBoardingController.get_holiday_list` | `get_holiday_list_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/controllers/employee_boarding_controller.py` | `EmployeeBoardingController.get_task_dates` | `update_if_holiday` | chưa vá | — | giữ hành vi production, ngoài phạm vi | đi theo `EmployeeBoardingController.update_if_holiday` (đã vá) | không cần |
| `hrms/controllers/employee_boarding_controller.py` | `EmployeeBoardingController.update_if_holiday` | `is_holiday` | fork đã vá | 15 |  |  |  |
| `hrms/controllers/employee_reminders.py` | `send_advance_holiday_reminders` | `get_holidays_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/controllers/employee_reminders.py` | `send_reminders_in_advance_monthly` | `send_advance_holiday_reminders` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/controllers/employee_reminders.py` | `send_reminders_in_advance_weekly` | `send_advance_holiday_reminders` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/hr/doctype/attendance/attendance.py` | `add_holidays` | `get_holidays_for_employee` | fork đã vá | 6 |  |  |  |
| `hrms/hr/doctype/attendance/attendance.py` | `get_events` | `add_holidays` | chưa vá | — | giữ hành vi production, ngoài phạm vi | đi theo `add_holidays` (đã vá) | không cần |
| `hrms/hr/doctype/attendance/attendance.py` | `get_unmarked_days` | `get_holiday_dates_for_employee` | fork đã vá | 6 |  |  |  |
| `hrms/hr/doctype/attendance_request/attendance_request.py` | `AttendanceRequest.get_attendance_warnings` | `is_holiday` | fork đã vá | 11 |  |  |  |
| `hrms/hr/doctype/attendance_request/attendance_request.py` | `AttendanceRequest.get_shifts_by_date` | `is_holiday` | mới ở 15.64 | 11 |  |  |  |
| `hrms/hr/doctype/attendance_request/attendance_request.py` | `AttendanceRequest.should_mark_attendance` | `is_holiday` | fork đã vá | 11 |  |  |  |
| `hrms/hr/doctype/compensatory_leave_request/compensatory_leave_request.py` | `CompensatoryLeaveRequest.validate` | `validate_holidays` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/hr/doctype/compensatory_leave_request/compensatory_leave_request.py` | `CompensatoryLeaveRequest.validate_holidays` | `get_holiday_dates_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/hr/doctype/daily_work_summary_group/daily_work_summary_group.py` | `trigger_emails` | `is_holiday` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/hr/doctype/leave_application/leave_application.py` | `LeaveApplication.create_leave_ledger_entry` | `get_holiday_list_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/hr/doctype/leave_application/leave_application.py` | `LeaveApplication.create_ledger_entry_for_intermediate_allocation_expiry` | `get_holiday_list_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/hr/doctype/leave_application/leave_application.py` | `LeaveApplication.create_separate_ledger_entries` | `get_holiday_list_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/hr/doctype/leave_application/leave_application.py` | `LeaveApplication.update_attendance` | `get_holiday_dates_for_employee` | fork đã vá | 11 |  |  |  |
| `hrms/hr/doctype/leave_application/leave_application.py` | `LeaveApplication.validate_applicable_after` | `get_holidays` | chưa vá | — | giữ hành vi production, ngoài phạm vi | đi theo `get_holidays` (đã vá) | không cần |
| `hrms/hr/doctype/leave_application/leave_application.py` | `add_holidays` | trực tiếp; `get_holiday_list_for_employee` | fork đã vá | 6 |  |  |  |
| `hrms/hr/doctype/leave_application/leave_application.py` | `get_events` | `add_holidays` | chưa vá | — | giữ hành vi production, ngoài phạm vi | đi theo `add_holidays` (đã vá) | không cần |
| `hrms/hr/doctype/leave_application/leave_application.py` | `get_holidays` | trực tiếp; `get_holiday_list_for_employee` | fork đã vá | 6 |  |  |  |
| `hrms/hr/doctype/leave_application/leave_application.py` | `get_number_of_leave_days` | `get_holidays` | chưa vá | — | giữ hành vi production, ngoài phạm vi | đi theo `get_holidays` (đã vá) | không cần |
| `hrms/hr/doctype/shift_type/shift_type.py` | `ShiftType.get_dates_for_attendance` | `get_holiday_dates_between`; `get_holiday_list` | fork đã vá | 8 |  |  |  |
| `hrms/hr/doctype/shift_type/shift_type.py` | `ShiftType.get_holiday_list` | `get_holiday_list_for_employee` | fork đã vá | 8 |  |  |  |
| `hrms/hr/doctype/shift_type/shift_type.py` | `ShiftType.should_mark_attendance` | `get_holiday_list`; `is_holiday` | fork đã vá | 8 |  |  |  |
| `hrms/hr/doctype/upload_attendance/upload_attendance.py` | `get_data` | `get_holiday_list_for_employee`; `get_holidays_for_employees` | fork đã vá | 6 |  |  |  |
| `hrms/hr/doctype/upload_attendance/upload_attendance.py` | `get_holidays_for_employees` | `get_holiday_dates_for_employee`; `get_holiday_list_for_employee` | fork đã vá | 6 |  |  |  |
| `hrms/hr/report/employees_working_on_a_holiday/employees_working_on_a_holiday.py` | `get_data` | trực tiếp; `get_holiday_list_for_employee` | fork đã vá | 6 |  |  |  |
| `hrms/hr/report/monthly_attendance_sheet/monthly_attendance_sheet.py` | `get_data` | `get_holiday_map` | chưa vá | — | giữ hành vi production, ngoài phạm vi | fork chỉ thêm `net_hours_map`, không sửa phần ngày nghỉ | không cần |
| `hrms/hr/report/monthly_attendance_sheet/monthly_attendance_sheet.py` | `get_holiday_map` | trực tiếp | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/hr/utils.py` | `get_holiday_dates_for_employee` | `get_holidays_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/hr/utils.py` | `get_holidays_for_employee` | trực tiếp; `get_holiday_list_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/payroll/doctype/employee_benefit_application/employee_benefit_application.py` | `get_max_benefits_remaining` | `get_holiday_dates_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/payroll/doctype/payroll_entry/payroll_entry.py` | `PayrollEntry.get_employees_with_unmarked_attendance` | `get_holidays_count` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/payroll/doctype/payroll_entry/payroll_entry.py` | `PayrollEntry.get_holidays_count` | trực tiếp | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/payroll/doctype/payroll_period/payroll_period.py` | `get_payroll_period_days` | `get_holiday_dates_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | không vá | không cần |
| `hrms/payroll/doctype/salary_slip/salary_slip.py` | `SalarySlip.get_holidays_for_employee` | `get_holiday_dates_between`; `get_holiday_list_for_employee` | fork đã vá | 13 |  |  |  |
| `hrms/payroll/doctype/salary_slip/salary_slip.py` | `SalarySlip.get_payment_days` | `get_holidays_for_employee` | chưa vá | — | giữ hành vi production, ngoài phạm vi | đi theo `SalarySlip.get_holidays_for_employee` (đã vá) | không cần |
| `hrms/payroll/doctype/salary_slip/salary_slip.py` | `SalarySlip.get_working_days_details` | `get_holidays_for_employee` | fork đã vá | 13 |  |  |  |
| `hrms/utils/holiday_list.py` | `get_holiday_dates_between` | trực tiếp | fork đã vá | 6 |  |  |  |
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
| Attendance | `custom_afternoon_code`, `custom_attendance_code`, `custom_auto_filled`, `custom_lunch`, `custom_lunch_kept`, `custom_lunch_override`, `custom_morning_code`, `custom_work_credit` | 8 | code | fixtures fork | 5 |  |
| Attendance Request | `custom_half_day_session` | 1 | code | fixtures fork | 5 |  |
| Attendance Request | `custom_approver` | 1 | code | fixtures fork; cũng có trong `tuy_bien.json` của `miyano_erp` | 5 |  |
| Employee | `custom_auto_lunch_when_exempt`, `custom_citizen_id`, `custom_exempt_from_checkin`, `custom_exempt_from_checkin_from`, `custom_social_insurance_no` | 5 | code | fixtures fork | 5 |  |
| Employee Checkin | `custom_outside_reason`, `custom_outside_schedule` | 2 | code | fixtures fork | 5 |  |
| Expense Claim | `custom_business_trip` | 1 | code | fixtures fork | 5 |  |
| Leave Application | `custom_attendance_code`, `custom_half_day_period`, `custom_leave_reason` | 3 | code | fixtures fork | 5 |  |
| Leave Type | `custom_attendance_code` | 1 | code | fixtures fork | 5 |  |
| Shift Type | `custom_flex_band_minutes`, `custom_flexible_shift`, `custom_lunch_end`, `custom_lunch_start`, `custom_min_work_hours`, `custom_split_half_day`, `custom_working_days` | 7 | code | fixtures fork | 5 |  |
| Salary Slip | `custom_coefficient`, `custom_dependents_slip`, `custom_lunch_days`, `custom_mvl_section`, `custom_salary_type` | 5 | code | code fork (`setup_mvl.ensure_custom_fields`) | 13 |  |
| Salary Structure Assignment | `custom_bhxh_salary`, `custom_dependents`, `custom_is_resident`, `custom_lunch_days_override`, `custom_mvl_section`, `custom_register_personal_deduction`, `custom_salary_type` | 7 | code | code fork (`setup_mvl.ensure_custom_fields`) | 13 |  |
| Department | `custom_truong_bo_phan` | 1 | tạo tay | `custom/*.json` luồng 04/12; cũng có trong `tuy_bien.json` của `miyano_erp` | 16 |  |
| Employee | `custom_employee_code`, `custom_exclude_from_attendance_sheet` | 2 | tạo tay | `custom/*.json` luồng 04/12; cũng có trong `tuy_bien.json` của `miyano_erp` | 16 |  |
| Expense Claim | `custom_bank`, `custom_nguoi_yeu_cau`, `custom_ten_nguoi_yeu_cau` | 3 | tạo tay | `custom/*.json` luồng 04/12; cũng có trong `tuy_bien.json` của `miyano_erp` | 16 |  |
| Travel Request | `custom_công_tác_tại_`, `custom_department`, `custom_designation`, `custom_fromdate_`, `custom_todate` | 5 | tạo tay | `custom/*.json` luồng 04/12; cũng có trong `tuy_bien.json` của `miyano_erp` | 16 |  |
| 11 DocType | `workflow_state` trên Attendance Request, Compensatory Leave Request, Employee Advance, Employee Promotion, Employee Transfer, Expense Claim, Job Offer, Leave Application, Payroll Entry, Salary Structure Assignment, Shift Request | 11 | code | RBAC (Workflow `WF-*` tạo) | 16 |  |
| Department | `approvers`, `column_break_9`, `expense_approvers`, `leave_approvers`, `leave_block_list`, `payroll_cost_center`, `section_break_4`, `shift_request_approver` | 8 | code | hrms gốc (`setup.py`) | — | không cần |
| Designation | `appraisal_template`, `required_skills_section`, `skills` | 3 | code | hrms gốc (`setup.py`) | — | không cần |
| Employee | `approvers_section`, `column_break_45`, `default_shift`, `employment_type`, `expense_approver`, `grade`, `health_insurance_no`, `health_insurance_provider`, `health_insurance_section`, `job_applicant`, `leave_approver`, `payroll_cost_center`, `salary_cb`, `shift_request_approver` | 14 | code | hrms gốc (`setup.py`) | — | không cần |
| Clinical Procedure Template | 20 trường `custom_*` tạo tay | 20 | tạo tay | bỏ (luồng 04/12 bỏ DocType này) | 16 |  |
| Shift Type | `custom_half_day_grace_minutes`, `custom_half_day_min_fraction` | 2 | tạo tay | bỏ (trường mồ côi, fork đã bỏ ở `4bc2c60`) | 16 |  |
| Attendance Request | `custom_had_lunch` | 0 | chưa có (thuộc 31 commit chưa deploy) | fixtures fork | 5 |  |

### 5.3 Property Setter

| DocType | Property Setter (`trường-thuộc tính`) | số | trên cloud | chủ dự kiến | task | xong |
|---|---|---|---|---|---|---|
| Attendance Request | `reason-options` | 1 | tạo tay | fixtures fork | 5 |  |
| Salary Slip | `main-default_print_format` | 1 | code / hệ thống | code fork (`setup_mvl`) | 13 |  |
| Expense Claim | `employee_name-in_list_view`, `main-field_order`, `posting_date-in_list_view`, `total_amount_reimbursed-in_list_view`, `total_claimed_amount-in_list_view` | 5 | tạo tay | `custom/*.json` luồng 04/12; cũng có trong `tuy_bien.json` của `miyano_erp` | 16 |  |
| Leave Allocation | `total_leaves_allocated-read_only` | 1 | tạo tay | `custom/*.json` luồng 04/12 | 16 |  |
| Shift Location | `fetch_geolocation-hidden` | 1 | tạo tay | `custom/*.json` luồng 04/12; cũng có trong `tuy_bien.json` của `miyano_erp` | 16 |  |
| Travel Request | `main-field_order` | 1 | tạo tay | `custom/*.json` luồng 04/12; cũng có trong `tuy_bien.json` của `miyano_erp` | 16 |  |
| Additional Salary | `amount-permlevel` | 1 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 |  |
| Business Trip | `approver_coo-reqd` | 1 | code / hệ thống | RBAC (`config.json`) | 16 |  |
| Employee | `bank_ac_no-permlevel`, `bank_name-permlevel`, `ctc-permlevel`, `iban-permlevel`, `salary_currency-permlevel`, `salary_mode-permlevel` | 6 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 |  |
| Employee | `create_user_permission-default`, `expense_approver-reqd`, `leave_approver-reqd` | 3 | code / hệ thống | RBAC (`config.json`) | 16 |  |
| Employee Incentive | `incentive_amount-permlevel` | 1 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 |  |
| Employee Promotion | `current_ctc-permlevel`, `revised_ctc-permlevel` | 2 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 |  |
| Full and Final Statement | `payables-permlevel`, `receivables-permlevel`, `total_asset_recovery_cost-permlevel`, `total_payable_amount-permlevel`, `total_receivable_amount-permlevel` | 5 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 |  |
| Gratuity | `amount-permlevel`, `paid_amount-permlevel` | 2 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 |  |
| Retention Bonus | `bonus_amount-permlevel` | 1 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 |  |
| Salary Component | `amount-permlevel`, `max_benefit_amount-permlevel` | 2 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 |  |
| Salary Slip | 30 PS `*-permlevel` | 30 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 |  |
| Salary Structure | `deductions-permlevel`, `earnings-permlevel`, `hour_rate-permlevel`, `leave_encashment_amount_per_day-permlevel`, `max_benefits-permlevel`, `net_pay-permlevel`, `total_deduction-permlevel`, `total_earning-permlevel` | 8 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 |  |
| Salary Structure Assignment | `base-permlevel`, `tax_deducted_till_date-permlevel`, `taxable_earnings_till_date-permlevel`, `variable-permlevel` | 4 | code / hệ thống | RBAC (ma trận `permlevel`) | 16 |  |
| Employee | `employee_number-reqd`, `naming_series-hidden` | 2 | code / hệ thống | hrms gốc (HR Settings, `set_by_naming_series`) | — | không cần |
| Employee | `employee_number-hidden`, `naming_series-reqd` | 2 | code / hệ thống | hrms gốc (HR Settings, `set_by_naming_series`); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 |  |
| Salary Slip | `rounded_total-hidden`, `rounded_total-print_hide` | 2 | code / hệ thống | hrms gốc (Payroll Settings) | — | không cần |
| Attendance | `attendance_date-in_list_view` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings) | — | không cần |
| Attendance | `employee_name-in_list_view`, `working_hours-in_list_view` | 2 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 |  |
| Attendance | `naming_series-options` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo, Document Naming Settings) | — | không cần |
| Department | `department_name-in_list_view`, `is_group-in_list_view`, `parent_department-in_list_view` | 3 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings) | — | không cần |
| Department | `leave_block_list-in_list_view` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 |  |
| Employee | `date_of_birth-in_list_view`, `employee_name-in_list_view`, `reason_for_leaving-in_list_view` | 3 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings) | — | không cần |
| Employee | `date_of_joining-in_list_view`, `department-in_list_view`, `designation-in_list_view`, `luong_dong_bhxh-in_list_view`, `ma_chinh_sach_bhxh-in_list_view`, `permanent_address-in_list_view` | 6 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 |  |
| Employee | `naming_series-options` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo, Document Naming Settings) | — | không cần |
| Employee Advance | `main-default_print_format` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo khi đặt mẫu in mặc định); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 |  |
| Employee Advance | `naming_series-options` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo, Document Naming Settings) | — | không cần |
| Employee Checkin | `employee_name-in_list_view`, `log_type-in_list_view`, `shift_actual_end-in_list_view`, `shift_actual_start-in_list_view`, `time-in_list_view` | 5 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings) | — | không cần |
| Employee Checkin | `verification_image-in_list_view` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 |  |
| Expense Claim | `main-default_print_format` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo khi đặt mẫu in mặc định); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 |  |
| Expense Claim | `naming_series-options` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo, Document Naming Settings) | — | không cần |
| Leave Allocation | `employee-in_list_view`, `employee_name-in_list_view`, `expired-in_list_view`, `leave_type-in_list_view` | 4 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings) | — | không cần |
| Leave Allocation | `from_date-in_list_view`, `to_date-in_list_view`, `total_leaves_allocated-in_list_view` | 3 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 |  |
| Leave Allocation | `naming_series-options` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo, Document Naming Settings) | — | không cần |
| Monthly Attendance Sheet | `naming_series-default`, `naming_series-options` | 2 | code / hệ thống | giữ trong DB (hệ thống tạo, Document Naming Settings) | — | không cần |
| Salary Slip | `company-in_list_view`, `employee-in_list_view`, `employee_name-in_list_view`, `posting_date-in_list_view`, `salary_structure-in_list_view` | 5 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings) | — | không cần |
| Salary Slip | `end_date-in_list_view`, `start_date-in_list_view`, `total_working_days-in_list_view` | 3 | code / hệ thống | giữ trong DB (hệ thống tạo, List View Settings); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 |  |
| Travel Request | `main-default_print_format` | 1 | code / hệ thống | giữ trong DB (hệ thống tạo khi đặt mẫu in mặc định); cũng có trong `tuy_bien.json` của `miyano_erp` | 16 |  |
| Clinical Procedure Template | `consume_stock-default`, `consume_stock-hidden`, `items-label`, `main-field_order` | 4 | tạo tay | bỏ (luồng 04/12 bỏ DocType này) | 16 |  |

### 5.4 Custom DocPerm

| loại | số | chủ dự kiến | task | xong |
|---|---|---|---|---|
| Custom DocPerm trên DocType nhân sự | 587 dòng, 107 DocType | RBAC (583 dòng ghi ngày 26/10/2026 theo ma trận) | 16 |  |

Số dòng theo DocType: Additional Salary 9, Appointment Letter 4, Appointment Letter Template 4, Appraisal 6, Appraisal Cycle 5, Appraisal Template 5, Attendance 6, Attendance Code 5, Attendance Correction Log 4, Attendance Request 6, Bulk Salary Structure Assignment 3, Business Trip 6, Compensatory Leave Request 6, Daily Work Summary 2, Daily Work Summary Group 2, Department 5, Designation 5, Employee 10, Employee Advance 7, Employee Attendance Tool 4, Employee Benefit Application 5, Employee Benefit Claim 5, Employee Checkin 10, Employee Feedback Criteria 5, Employee Grade 5, Employee Grievance 2, Employee Health Insurance 4, Employee Incentive 9, Employee Onboarding 6, Employee Onboarding Template 4, Employee Other Income 5, Employee Performance Feedback 7, Employee Promotion 10, Employee Referral 8, Employee Separation 6, Employee Separation Template 4, Employee Skill Map 6, Employee Tax Exemption Category 5, Employee Tax Exemption Declaration 6, Employee Tax Exemption Proof Submission 6, Employee Tax Exemption Sub Category 5, Employee Transfer 7, Employment Type 5, Exit Interview 5, Expense Claim 14, Expense Claim Type 6, Expense Invoice 6, Full and Final Statement 8, Goal 6, Gratuity 9, Gratuity Rule 4, Grievance Type 4, HR Settings 3, Identification Document Type 5, Income Tax Slab 4, Interest 4, Interview 5, Interview Feedback 6, Interview Round 4, Interview Type 4, Job Applicant 5, Job Applicant Source 5, Job Offer 5, Job Offer Term Template 4, Job Opening 5, Job Requisition 6, KRA 5, Leave Allocation 6, Leave Application 10, Leave Block List 5, Leave Control Panel 4, Leave Encashment 5, Leave Ledger Entry 6, Leave Period 5, Leave Policy 5, Leave Policy Assignment 5, Leave Type 5, Monthly Attendance Sheet 5, Offer Term 4, Payroll Entry 6, Payroll Period 5, Payroll Settings 4, Purpose of Travel 4, Retention Bonus 9, Salary Component 7, Salary Slip 11, Salary Structure 7, Salary Structure Assignment 9, Salary Withholding 4, Shift Assignment 6, Shift Assignment Tool 4, Shift Location 5, Shift Request 6, Shift Schedule 5, Shift Schedule Assignment 6, Shift Type 5, Skill 5, Staffing Plan 6, Training Event 6, Training Feedback 5, Training Program 6, Training Result 5, Travel Request 3, Upload Attendance 4, Vehicle Log 2, Vehicle Service Item 2, Work Calendar Settings 4.

Leave Allocation (6 dòng) và Payroll Settings (4 dòng) có Custom DocPerm, nên quyền fork sửa trong JSON của hai
DocType này không có hiệu lực trên production (spec mục 3.3). Task 5 ghi so sánh từng dòng.

### 5.5 Workflow

| workflow | DocType | trên cloud | chủ dự kiến | task | xong |
|---|---|---|---|---|---|
| Cong Tac Approval | Business Trip | tắt | giữ trong DB; `miyano_hrm` không tạo, RBAC dùng `WF-BT` (Q4) | 12 |  |
| WF-AR Attendance Request | Attendance Request | tắt | RBAC | 16 |  |
| WF-AR Compensatory Leave Request | Compensatory Leave Request | tắt | RBAC | 16 |  |
| WF-EC Employee Advance | Employee Advance | tắt | RBAC | 16 |  |
| WF-EC Expense Claim | Expense Claim | tắt | RBAC | 16 |  |
| WF-HR Employee Promotion | Employee Promotion | tắt | RBAC | 16 |  |
| WF-HR Employee Transfer | Employee Transfer | tắt | RBAC | 16 |  |
| WF-HR Job Offer | Job Offer | tắt | RBAC | 16 |  |
| WF-HR Salary Structure Assignment | Salary Structure Assignment | tắt | RBAC | 16 |  |
| WF-LA Leave Application | Leave Application | tắt | RBAC | 16 |  |
| WF-LA Shift Request | Shift Request | tắt | RBAC | 16 |  |
| WF-PAY Payroll Entry | Payroll Entry | tắt | RBAC | 16 |  |

### 5.6 Server Script

| Server Script | loại | gắn với | trên cloud | chủ dự kiến | task | xong |
|---|---|---|---|---|---|---|
| Bếp ăn - API dữ liệu ngày (trang /bep-an) | API | API `bep_an_ngay` | bật | fixtures 04/12 | 16 |  |
| Employee - Cấp Mã nhân viên MVL-HR | DocType Event | Employee, Before Save | tắt | fixtures 04/12 | 16 |  |
| HĐLĐ - Cập nhật hồ sơ nhân viên | DocType Event | Employment Contract, After Save | bật | fixtures 04/12, rồi code `miyano_hrm`: gỡ khỏi fixtures, tắt bằng patch (spec 5.1) | 16 |  |
| HĐLĐ - Kiểm tra và trạng thái | DocType Event | Employment Contract, Before Save | bật | fixtures 04/12, rồi code `miyano_hrm`: gỡ khỏi fixtures, tắt bằng patch (spec 5.1) | 16 |  |
| HĐLĐ - Trạng thái và nhắc hết hạn hằng ngày | Scheduler Event | lịch `5 7 * * *` | bật | fixtures 04/12, rồi code `miyano_hrm`: gỡ khỏi fixtures, tắt bằng patch (spec 5.1) | 16 |  |
| In words expense invoice | DocType Event | Expense Claim, Before Save | tắt | fixtures 04/12 | 16 |  |
| Kiểm tra đồng phục & 5S - Chỉ xem của mình | Permission Query | Daily Uniform 5S Check | bật | fixtures 04/12 | 16 |  |
| Lịch tháng - dữ liệu theo người | API | API `mg_lich_thang` | bật | fixtures 04/12, rồi code `miyano_hrm`: gỡ khỏi fixtures, tắt bằng patch (spec 5.1) | 16 |  |
| Nhắc check in và check out | Scheduler Event | lịch `All` | tắt | fixtures 04/12 (công cụ 04/12 xếp theo DocType mã dùng: Employee) | 16 |  |
| Quỹ bếp ăn - Cập nhật chi thực tế (After Cancel) | DocType Event | Lunch Fund Entry, After Cancel | bật | fixtures 04/12 | 16 |  |
| Quỹ bếp ăn - Cập nhật chi thực tế (After Submit) | DocType Event | Lunch Fund Entry, After Submit | bật | fixtures 04/12 | 16 |  |
| Quỹ bếp ăn - Chặn chi vượt tồn (Before Submit) | DocType Event | Lunch Fund Entry, Before Submit | bật | fixtures 04/12 | 16 |  |
| Quỹ bếp ăn - Kiểm tra & tính thu tháng (Before Save) | DocType Event | Lunch Fund Entry, Before Save | bật | fixtures 04/12 | 16 |  |
| Quỹ bếp ăn - Lập phiếu thu đầu tháng | Scheduler Event | lịch `5 8 1 * *` | tắt | fixtures 04/12 | 16 |  |
| Suất ăn trưa - Chốt 9h30 hằng ngày | Scheduler Event | lịch `30 9 * * *` | bật | fixtures 04/12 | 16 |  |
| Suất ăn trưa - Gửi thông báo bếp (After Save) | DocType Event | Daily Lunch Count, After Save | bật | fixtures 04/12 | 16 |  |
| Suất ăn trưa - Kiểm tra điều chỉnh | DocType Event | Lunch Adjustment, Before Save | bật | fixtures 04/12 | 16 |  |
| Suất ăn trưa - Tính suất & chi phí (Before Save) | DocType Event | Daily Lunch Count, Before Save | tắt | fixtures 04/12 | 16 |  |
| Xóa nhắc_check_in_và_check_out_all log theo tuần | Scheduler Event | lịch `Weekly` | tắt | fixtures 04/12 (công cụ 04/12 xếp theo DocType mã dùng: Employee) | 16 |  |
| Yêu cầu chấm công - Người duyệt mặc định ‹tên người› | DocType Event | Attendance Request, Before Save | bật | fixtures 04/12, rồi code `miyano_hrm`: gỡ khỏi fixtures, tắt bằng patch (spec 5.1) | 16 |  |

### 5.7 Client Script

| Client Script | DocType | view | trên cloud | chủ dự kiến | task | xong |
|---|---|---|---|---|---|---|
| Action travel request | Travel Request | Form | bật | fixtures 04/12, rồi code `miyano_hrm`: gỡ khỏi fixtures, tắt bằng patch (spec 5.1) | 16 |  |
| Check IP device - Employee checkin | Employee Checkin | Form | tắt | fixtures 04/12 | 16 |  |
| Expense Claim List - Do rong cot | Expense Claim | List | bật | fixtures 04/12, rồi code `miyano_hrm`: gỡ khỏi fixtures, tắt bằng patch (spec 5.1) | 16 |  |
| In words expense invoice | Expense Claim | Form | tắt | fixtures 04/12 | 16 |  |

### 5.8 Workspace

| workspace | module | chủ dự kiến | task | xong |
|---|---|---|---|---|
| Nhân sự Miyano | không có | fixtures 04/12 (Q5) | 17 |  |
| Bếp ăn | HR | fixtures 04/12 (Q5) | 17 |  |
| Employee Lifecycle | HR | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 |  |
| Expense Claims | HR | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 |  |
| HR | HR | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 |  |
| Leaves | HR | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 |  |
| Performance | HR | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 |  |
| Recruitment | HR | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 |  |
| Shift & Attendance | HR | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 |  |
| Tổng quan | HR | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 |  |
| Payroll | Payroll | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 |  |
| Salary Payout | Payroll | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 |  |
| Tax & Benefits | Payroll | fixtures 04/12 (Q5); còn trong `miyano_workspace` của `miyano_erp`, phải bỏ | 17 |  |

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
| Người duyệt mặc định Attendance Request | `miyano_hr/cham_cong.py`, `doc_events` Attendance Request `validate` | code | 16 |  |  |  |
| Lịch tháng dạng lưới | `miyano_hr/lich_thang.py`, `override_whitelisted_methods` `mg_lich_thang` | code | 16 |  |  |  |
| HĐLĐ: kiểm tra, cập nhật hồ sơ, nhắc hết hạn | `miyano_hr/hop_dong_lao_dong.py`, `doc_events` Employment Contract (`validate`, `on_update`), cron `5 7 * * *` | code | 16 |  |  |  |
| DocType Employment Contract | `miyano_hr/doctype/employment_contract/` (`.json`, `.py`, `__init__.py`), module `Miyano HR` | DocType | 16 |  |  |  |
| Nút tạo tạm ứng, thanh toán trên Travel Request | `public/js/miyano_hr/travel_request.js`, `doctype_js` | JS | 16 |  |  |  |
| Độ rộng cột danh sách Expense Claim | `public/js/miyano_hr/expense_claim_list.js`, `doctype_list_js` | JS | 16 |  |  |  |
| Test người duyệt mặc định | `miyano_hr/tests/test_cham_cong_va_noi_day.py` | test | 16 |  |  |  |
| Test lịch tháng | `miyano_hr/tests/test_lich_thang.py` | test | 16 |  |  |  |
| Test HĐLĐ | `miyano_hr/tests/test_hop_dong_lao_dong.py` | test | 16 |  |  |  |
| Test mẫu in | `miyano_hr/tests/test_mau_in.py` | test | 16 |  |  |  |
| Test tuỳ biến còn lại | `miyano_hr/tests/test_tuy_bien_con_lai.py` | test | 16 |  |  |  |
| Tiện ích test | `miyano_hr/tests/chung.py`, `miyano_hr/tests/goc/server_scripts.json` | test | 16 |  |  |  |
| 12 Custom Field | `tuy_bien.json` `custom_fields`: Attendance Request 1, Department 1, Employee 2, Expense Claim 3, Travel Request 5 | cấu hình | 16 |  |  |  |
| 25 Property Setter | `tuy_bien.json` `property_setters` (18 là "code / hệ thống" trên cloud, mục 5.9) | cấu hình | 16 |  |  |  |
| 3 mẫu in mặc định | `tuy_bien.json` `default_print_formats`: Employee Advance, Expense Claim, Travel Request | cấu hình | 16 |  |  |  |
| 7 List View Settings | `tuy_bien.json` `list_view_settings`: Attendance, Department, Employee, Employee Checkin, Expense Claim, Leave Allocation, Salary Slip | cấu hình | 16 |  |  |  |
| 7 mẫu in | `tuy_bien.json` `print_formats`: Employee Advance 1, Expense Claim 1, Salary Slip 1, Travel Request 4 | cấu hình | 16 |  |  |  |
| Mẫu in "HĐLĐ Miyano" | `tuy_bien.json` `print_format` (Employment Contract) | cấu hình | 16 |  |  |  |
| Custom HTML Block "Lịch tháng dạng lưới" | `tuy_bien.json` `custom_html_block` | cấu hình | 16 |  |  |  |
| Role "HĐLĐ - Xem lương" | `miyano_hr/setup.py::dam_bao_vai_tro` | cấu hình | 16 |  |  |  |
| Gieo cấu hình | `miyano_hr/setup.py`, hook `before_install`, `after_install`, `before_migrate` (`dam_bao_vai_tro`), `after_migrate` | code | 16 |  |  |  |
| Patch `chuyen_doctype_tuy_bien` | `miyano_hr/patches/v1_0/`, dòng trong `patches.txt` | patch | 16 |  |  |  |
| Patch `tat_script_cu` (5 Server Script, 2 Client Script) | `miyano_hr/patches/v1_0/`, dòng trong `patches.txt` | patch | 16 |  |  |  |
| Patch `gieo_lan_dau` (spec mục 3.2 chưa ghi) | `miyano_hr/patches/v1_0/`, dòng trong `patches.txt` | patch | 16 |  |  |  |
| Module `Miyano HR` | dòng trong `modules.txt`; Module Def trên site đã cài `miyano_erp` | module | 16 |  |  |  |
| Ma trận quyền DocType nhân sự | `access/permissions/matrix/doctypes_hrms.json` (114 DocType, có Leave Allocation, Payroll Settings) | RBAC | 16 | ở lại `miyano_erp` |  |  |
| Workflow nhân sự | `access/permissions/matrix/workflows.json`: `WF-AR`, `WF-EC`, `WF-HR`, `WF-LA`, `WF-PAY`, `WF-BT` | RBAC | 16 | ở lại `miyano_erp` |  |  |
| Role của report Miyano | `access/permissions/matrix/reports_ui.json`: MVL Salary Register, Monthly Attendance Report, Employee Working Hours, Monthly Attendance Sheet | RBAC | 16 | ở lại `miyano_erp` |  |  |
| Property Setter và Settings của RBAC | `access/permissions/matrix/config.json`: 3 Property Setter trên Employee, 1 trên Business Trip, giá trị HR Settings, Payroll Settings | RBAC | 16 | ở lại `miyano_erp` |  |  |
| Lọc quyền theo phạm vi | `hooks.py` `permission_query_conditions` (35 DocType nhân sự), `has_permission` (34) trỏ `access.scope` | RBAC | 16 | ở lại `miyano_erp` |  |  |
| Báo cáo quyết toán thuế TNCN | `vietnam_accounting/report/quyet_toan_tncn` (chỉ đọc Salary Slip) | report | 16 | ở lại `miyano_erp` |  |  |
| Workspace "HR" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 |  |  |  |
| Workspace "Employee Lifecycle" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 |  |  |  |
| Workspace "Expense Claims" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 |  |  |  |
| Workspace "Leaves" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 |  |  |  |
| Workspace "Performance" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 |  |  |  |
| Workspace "Recruitment" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 |  |  |  |
| Workspace "Shift & Attendance" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 |  |  |  |
| Workspace "Tổng quan" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 |  |  |  |
| Workspace "Payroll" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 |  |  |  |
| Workspace "Salary Payout" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 |  |  |  |
| Workspace "Tax & Benefits" | `miyano_workspace/du_lieu/workspaces.json` | workspace | 17 |  |  |  |
| Dashboard Chart "Department Wise Openings" (chỉ Recruitment dùng) | `miyano_workspace/du_lieu/dashboard_charts.json` | workspace | 17 |  |  |  |
| Dashboard Chart "Expense Claims" (chỉ Expense Claims dùng) | `miyano_workspace/du_lieu/dashboard_charts.json` | workspace | 17 |  |  |  |
| Dashboard Chart "Hiring vs Attrition Count" (chỉ HR dùng) | `miyano_workspace/du_lieu/dashboard_charts.json` | workspace | 17 |  |  |  |
| Dashboard Chart "Outgoing Salary" (Payroll, Salary Payout dùng) | `miyano_workspace/du_lieu/dashboard_charts.json` | workspace | 17 |  |  |  |
| Custom HTML Block "Chi phí (Tạm ứng + hoàn ứng)" (chỉ Expense Claims dùng) | `miyano_workspace/du_lieu/custom_html_blocks.json` | workspace | 17 |  |  |  |
| Custom HTML Block "Phần dưới module chi phí" (chỉ Expense Claims dùng) | `miyano_workspace/du_lieu/custom_html_blocks.json` | workspace | 17 |  |  |  |
| 4 Custom HTML Block HR dùng chung với "Home": "Attendance", "Biểu đồ chấm công của tôi", "Chưa chấm công hôm nay + …", "Phần dưới module nhân sự" | `miyano_workspace/du_lieu/custom_html_blocks.json` | workspace | 17 | ở lại `miyano_erp` ("Home" còn dùng) |  |  |

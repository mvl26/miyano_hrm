### Miyano HRM

Custom app tách riêng các tùy biến HRMS của Miyano

### Installation

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch develop
bench install-app miyano_hrm
```

### Chạy test

Chỉ chạy test trên site `miyano2` (bench2), từ thư mục bench:

```bash
cd /home/miyano/frappe-bench2
bench --site miyano2 run-tests --app miyano_hrm
bench --site miyano2 run-tests --module miyano_hrm.tests.test_core_patches --skip-before-tests
```

Lệnh `--module` không kèm `--app` chạy `before_tests` của mọi app. Hook của `miyano_erp` dựng công ty
mẫu "Miyano" và vỡ trên `miyano2` (viết tắt "M" đã thuộc công ty khác), nên thêm `--skip-before-tests`
hoặc dùng `--app miyano_hrm`.

### Lệnh chạy tay

Bản vá hàm lõi (`miyano_hrm/core_patches.py`) chỉ tự áp trong request, job nền và test. Lệnh chạy tay
(`bench execute`, `bench console`) phải gọi `miyano_hrm.core_patches.apply()` trước.

Mọi chỗ sửa hàm của `hrms` ngoài cơ chế này được ghi ở `CORE_DEVIATIONS.md` (đích là rỗng).

Sau mỗi lần `migrate`, hook `after_migrate` của app:

- `miyano_hrm.core_patches.check_after_migrate`: kiểm lại mọi bản vá trên `hrms` đang cài. Bản vá nào không áp được thì
  ghi Error Log tiêu đề "miyano_hrm: bản vá lõi không áp được trên hrms đang cài" và in cảnh báo vào log migrate; không
  chặn migrate.
- `miyano_hrm.miyano_hrm.upstream_jobs.stop_upstream_jobs`: dừng job `mark_expired_shift_assignments_as_inactive` của
  `hrms` 15.64 (Q-FINAL-1 trong `docs/cho-nguoi-dung.md`). Bật lại trên giao diện thì lần `migrate` sau dừng lại.

Sinh Holiday List (chỉ ngày lễ) của một năm, theo chính sách ở **Work Calendar Settings**. Ở fork, đường dẫn là
`hrms.hr.doctype.work_calendar_settings...` và `hrms.setup_vn_holiday...`:

```bash
bench --site <site> execute \
  miyano_hrm.miyano_timekeeping.doctype.work_calendar_settings.work_calendar_settings.generate_holiday_list \
  --kwargs "{'year': 2027}"
bench --site <site> execute miyano_hrm.miyano_timekeeping.setup_vn_holiday.create_vn_holiday_list \
  --kwargs "{'year': 2027, 'company': '<Công ty>'}"
```

Hai lệnh trên tạo dữ liệu công ty: trên site thật phải hỏi trước. Nút "Sinh / Cập nhật Holiday List" trên form Work
Calendar Settings gọi đúng hàm thứ nhất.

Chấm công tự động (Task 8). Ở fork, đường dẫn là `hrms.skip_attendance_diag...` và
`hrms.rebuild_attendance_from_checkin...`:

```bash
# Vì sao lượt chấm bị `skip_auto_attendance` (chỉ đọc), rồi xem trước / bật lại các lượt chấm chưa gắn ngày công
bench --site <site> execute miyano_hrm.miyano_timekeeping.skip_attendance_diag.diagnose
bench --site <site> execute miyano_hrm.miyano_timekeeping.skip_attendance_diag.reset_wrongly_skipped
bench --site <site> execute miyano_hrm.miyano_timekeeping.skip_attendance_diag.reset_wrongly_skipped \
  --kwargs "{'apply': True}"
bench --site <site> execute miyano_hrm.miyano_timekeeping.skip_attendance_diag.export_csv \
  --kwargs "{'path': '/tmp/skipped_checkins.csv'}"

# Dựng lại Attendance một tháng từ lượt chấm: chạy thử trước, làm thật thêm 'apply': True
bench --site <site> execute miyano_hrm.miyano_timekeeping.rebuild_attendance_from_checkin.rebuild \
  --kwargs "{'year': 2026, 'month': 6}"
```

`skip_attendance_diag` không gọi hàm `hrms` nào đã vá. `rebuild` chạy job chấm công (dùng bản vá của
`employee_checkin.py`) nên tự gọi `miyano_hrm.core_patches.apply()` trước. `reset_wrongly_skipped` có
`'apply': True` và `rebuild` có `'apply': True` ghi dữ liệu chấm công: trên site thật phải hỏi trước.

Cờ ăn trưa trên ngày công (Task 9 chuyển sớm `lunch.py`). Ở fork, đường dẫn là `hrms.vn_payroll.lunch...`:

```bash
# Đặt cờ `custom_lunch` cho mọi ngày công đã submit từ lượt chấm: mặc định chỉ đếm, ghi thật thêm 'dry_run': 0
bench --site <site> execute miyano_hrm.miyano_payroll.lunch.backfill_lunch_flags
```

Hàm không gọi hàm `hrms` nào đã vá. `'dry_run': 0` ghi dữ liệu ngày công: trên site thật phải hỏi trước.

Quyền phép năm theo Điều 113/114 BLLĐ 2019: 12 ngày + 1 ngày mỗi đủ 5 năm thâm niên, cộng dồn hằng tháng (Task 11).
Ở fork, đường dẫn là `hrms.setup_vn_leave...`:

```bash
# Kỳ nghỉ (Leave Period) cả năm của công ty, rồi cấp phép năm cho mọi nhân viên Active (chạy thử: 'dry_run': True)
bench --site <site> execute miyano_hrm.miyano_timekeeping.setup_vn_leave.create_leave_period \
  --kwargs "{'year': 2027, 'company': '<Công ty>'}"
bench --site <site> execute miyano_hrm.miyano_timekeeping.setup_vn_leave.assign_annual_leave \
  --kwargs "{'year': 2027, 'company': '<Công ty>'}"
```

Hai hàm không gọi hàm `hrms` nào đã vá. Cả hai tạo dữ liệu nhân sự (Leave Period, Leave Policy, Leave Policy
Assignment, Leave Allocation), mỗi năm chạy một lần: trên site thật phải hỏi trước.

Lương MVL (Task 13). Ở fork, đường dẫn là `hrms.vn_payroll...`, `hrms.payroll_gate...` và
`hrms.attendance_payroll_consistency...`:

```bash
# Dựng lại cấu hình lương MVL (component, 5 cấu trúc, Custom Field, tham số, mẫu in mặc định). Tự chạy ở mỗi
# `migrate`; chỉ chèn cái còn thiếu, trừ vài thứ luôn đặt lại như fork: cờ `remove_if_zero_valued`,
# `do_not_include_in_accounts` của component MVL (cả trên dòng của 5 cấu trúc), mô tả Custom Field MVL và mẫu in
# mặc định `Phiếu lương MVL` của Salary Slip
bench --site <site> execute miyano_hrm.miyano_payroll.setup_mvl.ensure_mvl_defaults

# Cổng ký duyệt lương (chỉ đọc): chụp số ngày của mọi phiếu đã submit trước khi migrate, so lại sau khi migrate
bench --site <site> execute miyano_hrm.miyano_payroll.payroll_gate.capture_payroll_baseline \
  --kwargs "{'path': '/tmp/payroll-baseline.json'}"
bench --site <site> execute miyano_hrm.miyano_payroll.payroll_gate.compare_payroll_baseline \
  --kwargs "{'path': '/tmp/payroll-baseline.json'}"
# bộ phân loại buổi so với luật ngưỡng giờ của ca; đổi `payroll_based_on` sang Attendance sẽ dời số ngày của ai
bench --site <site> execute miyano_hrm.miyano_payroll.payroll_gate.classifier_delta \
  --kwargs "{'year': 2026, 'month': 9, 'shift': '<Ca>'}"
bench --site <site> execute miyano_hrm.miyano_payroll.payroll_gate.simulate_payroll_mode_delta \
  --kwargs "{'year': 2026, 'month': 7, 'company': '<Công ty>'}"

# Ngày công mà ô Công (bảng công) khác số ngày phiếu lương trả (chỉ đọc)
bench --site <site> execute miyano_hrm.miyano_payroll.attendance_payroll_consistency.scan \
  --kwargs "{'from_date': '2026-10-01', 'to_date': '2026-10-31'}"
```

Các hàm trên không gọi hàm `hrms` nào đã vá (phiếu lương dùng lớp `MiyanoSalarySlip` qua `override_doctype_class`,
có hiệu lực cả trong `bench execute`). `ensure_mvl_defaults` tạo cấu hình công ty (Salary Component, Salary Structure,
Custom Field, Payroll Settings): trên site thật nó chạy theo `migrate`; chạy tay thì phải hỏi trước. Bốn hàm của
`payroll_gate` và `scan` chỉ đọc; `capture_payroll_baseline` ghi đúng file được truyền vào.

Hợp đồng lao động (Task 16). Trước Task 16, đường dẫn là `miyano_erp.miyano_hr.hop_dong_lao_dong...`:

```bash
# Cập nhật trạng thái hợp đồng lao động và gửi email nhắc hết hạn (job tự chạy 07:05 hằng ngày)
bench --site <site> execute miyano_hrm.miyano_hrm.hop_dong_lao_dong.trang_thai_va_nhac_het_han
```

Hàm không gọi hàm `hrms` nào đã vá. Nó ghi trạng thái hợp đồng, gửi email cho người có vai trò "HĐLĐ - Xem lương" và
ghi nhật ký nhắc (một lần cho mỗi mốc): trên site thật phải hỏi trước.

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/miyano_hrm
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### CI

This app can use GitHub Actions for CI. The following workflows are configured:

- CI: Installs this app and runs unit tests on every push to `develop` branch.
- Linters: Runs [Frappe Semgrep Rules](https://github.com/frappe/semgrep-rules) and [pip-audit](https://pypi.org/project/pip-audit/) on every pull request.


### License

mit

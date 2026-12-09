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

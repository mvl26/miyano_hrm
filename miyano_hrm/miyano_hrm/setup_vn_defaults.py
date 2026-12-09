# Copyright (c) 2026, Miyano Việt Nam.
"""Cấu hình mặc định của lớp nhân sự Miyano, chạy lại an toàn ở mọi lần cài và migrate.

Chuyển từ `hrms/setup_vn_defaults.py` của fork `0c2e5de` (Task 5). Điểm vào duy nhất là `ensure_defaults()`,
gắn vào `after_install` và `after_migrate` trong `hooks.py`.

- Kiểm cấu trúc do fixtures giữ (Custom Field, Property Setter) có đủ trên site, thiếu thì ghi cảnh báo.
  Hàm này **không** tạo lại bản ghi fixtures: cơ chế `fixtures` là chủ của chúng.
- Không tạo Workflow, Custom DocPerm hay Custom Role: RBAC của `miyano_erp` là chủ (spec mục 5.1, Q4).
- Không sửa HR Settings, không sửa bản ghi master đã có, không đụng dữ liệu chấm công hay lương.

Phần còn lại của `ensure_defaults` ở fork đi cùng task sở hữu DocType của nó:
- role `COO`, Workflow State, Workflow Action Master cho Business Trip: Task 12;
- gieo Loại nghỉ + Mã công từ `seed_data/` (mã công là mỏ neo) và cảnh báo loại nghỉ chưa gắn mã: Task 7.

Cảnh báo ca bật chấm công tự động mà chưa khai lịch tuần (`warn_shifts_without_working_days`) đến ở
Task 6, cùng `miyano_hrm/miyano_timekeeping/work_schedule.py`.
"""

import json

import frappe

# Tên Custom Field "<DocType>-<fieldname>" do fixtures của app giữ. Dùng chung cho bộ lọc `fixtures`
# trong hooks.py và cho test: bộ lọc phải khớp đúng file `fixtures/custom_field.json`.
FIXTURE_CUSTOM_FIELDS = [
	# Custom Field trong fixtures của fork
	"Leave Application-custom_leave_reason",
	"Leave Application-custom_half_day_period",
	"Attendance Request-custom_approver",
	"Attendance Request-custom_half_day_session",
	"Attendance Request-custom_had_lunch",
	"Shift Type-custom_split_half_day",
	"Shift Type-custom_lunch_start",
	"Shift Type-custom_lunch_end",
	"Shift Type-custom_flexible_shift",
	"Shift Type-custom_flex_band_minutes",
	"Shift Type-custom_min_work_hours",
	"Shift Type-custom_working_days",
	"Employee Checkin-custom_outside_schedule",
	"Employee Checkin-custom_outside_reason",
	"Employee-custom_citizen_id",
	"Employee-custom_social_insurance_no",
	"Employee-custom_exempt_from_checkin",
	"Employee-custom_auto_lunch_when_exempt",
	"Employee-custom_exempt_from_checkin_from",
	# Trường fork thêm thẳng vào JSON DocType chuẩn: Custom Field cùng fieldname để dùng lại cột cũ
	"Employee Advance-designation",
	"Employee Advance-travel_request",
	"Employee Checkin-verification_image",
	"Employee Checkin-device_ip",
	"Expense Claim-travel_request",
	"Expense Claim-to_employee",
	"Expense Claim-recipients_name",
	"Travel Request-designation",
	"Salary Slip-so_nguoi_phu_thuoc",
	"Salary Slip-ma_chinh_sach_bhxh",
	"Payroll Settings-mvl_tab",
	"Payroll Settings-mvl_intro_html",
	"Payroll Settings-deductions_section",
	"Payroll Settings-personal_deduction",
	"Payroll Settings-dependent_deduction",
	"Payroll Settings-column_break_ded",
	"Payroll Settings-lunch_rate_per_day",
	"Payroll Settings-probation_coefficient",
	"Payroll Settings-insurance_section",
	"Payroll Settings-insurance_company_rate",
	"Payroll Settings-column_break_ins",
	"Payroll Settings-insurance_employee_rate",
	"Payroll Settings-union_fee_rate",
	"Payroll Settings-tax_section",
]

# Tên Property Setter do fixtures của app giữ: thuộc tính fork đổi trong JSON DocType chuẩn.
FIXTURE_PROPERTY_SETTERS = [
	# Property Setter trong fixtures của fork
	"Attendance Request-reason-options",
	# thuộc tính fork đổi thẳng trong JSON DocType chuẩn
	"Attendance Request-half_day-depends_on",
	"Attendance Request-half_day-description",
	"Attendance Request-half_day_date-description",
	"Attendance Request-half_day_date-hidden",
	"Attendance Request-half_day_date-mandatory_depends_on",
	"Attendance Request-half_day_date-read_only",
	"Attendance Request-include_holidays-description",
	"Attendance Request-include_holidays-label",
	"Employee Checkin-time-read_only_depends_on",
	"Expense Claim-main-track_changes",
	"Expense Claim-expense_details-label",
	"Leave Allocation-expired-hidden",
	"Leave Allocation-expired-read_only",
	"Shift Location-latitude-precision",
	"Shift Location-longitude-precision",
	"Shift Type-main-documentation",
	"Shift Type-mark_auto_attendance_on_holidays-description",
	"Shift Type-mark_auto_attendance_on_holidays-label",
	"Salary Slip-payment_days-precision",
	"Salary Slip-absent_days-precision",
	"Salary Slip-total_working_days-precision",
	"Salary Slip-leave_without_pay-precision",
]

# doctype -> tên file fixtures (trong `miyano_hrm/fixtures/`), cả hai khoá theo "name"
FIXTURE_DOCTYPES = {
	"Custom Field": "custom_field",
	"Property Setter": "property_setter",
}


def ensure_defaults() -> dict:
	"""Chạy sau khi cài và sau mỗi lần migrate. Trả về bản tóm tắt nhỏ để test kiểm."""
	missing = check_fixture_master_data()
	if missing:
		frappe.logger("miyano_hrm").warning(
			f"miyano_hrm.setup_vn_defaults.ensure_defaults: thiếu cấu trúc do fixtures giữ "
			f"(fixtures có thể chưa đồng bộ): {missing}"
		)
	shifts_without_schedule = warn_shifts_without_working_days()
	return {"missing": missing, "shifts_without_working_days": shifts_without_schedule}


def warn_shifts_without_working_days() -> list[str]:
	"""Ca đang bật chấm công tự động mà chưa khai ngày làm việc trong tuần.

	CẢNH BÁO, không tự vá: lịch tuần là MẪU SỐ của phiếu lương, đoán hộ một giá trị "hợp lý" là
	đúng kiểu thay đổi im lặng mà repo này cấm. Có lịch mặc định của công ty thì chưa nguy hiểm —
	ca sẽ rơi về đó — nên chỉ cảnh báo khi cả hai đều trống.
	"""
	from miyano_hrm.miyano_timekeeping.work_schedule import company_default_weekdays, shift_weekdays

	if company_default_weekdays():
		return []
	shifts = frappe.get_all("Shift Type", filters={"enable_auto_attendance": 1}, pluck="name")
	missing = [s for s in shifts if shift_weekdays(s) is None]
	if missing:
		frappe.logger("miyano_hrm").warning(
			f"miyano_hrm.setup_vn_defaults.ensure_defaults: ca chưa khai ngày làm việc trong tuần và "
			f"công ty cũng chưa có lịch mặc định (chấm công sẽ nổ lỗi cấu hình): {missing}"
		)
	return missing


def check_fixture_master_data() -> dict:
	"""{doctype: [tên còn thiếu]} của các bản ghi fixtures chưa có trên site."""
	missing = {}
	for doctype, fixture in FIXTURE_DOCTYPES.items():
		absent = [name for name in fixture_names(fixture) if not frappe.db.exists(doctype, name)]
		if absent:
			missing[doctype] = absent
	return missing


def fixture_names(fixture: str) -> list[str]:
	"""Tên các bản ghi trong file `fixtures/<fixture>.json` của app."""
	path = frappe.get_app_path("miyano_hrm", "fixtures", f"{fixture}.json")
	# đường dẫn nội bộ của app (frappe.get_app_path), không đến từ request
	with open(path, encoding="utf-8") as f:  # nosemgrep
		return [record["name"] for record in json.load(f) if record.get("name")]

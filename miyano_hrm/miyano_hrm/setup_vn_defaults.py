# Copyright (c) 2026, Miyano Việt Nam.
"""Cấu hình mặc định của lớp nhân sự Miyano, chạy lại an toàn ở mọi lần cài và migrate.

Chuyển từ `hrms/setup_vn_defaults.py` của fork `0c2e5de` (Task 5). Điểm vào duy nhất là `ensure_defaults()`,
gắn vào `after_install` và `after_migrate` trong `hooks.py`.

- Gieo Loại nghỉ + Mã công từ `seed_data/` MỘT LẦN (`seed_master_data`): chỉ chèn bản ghi còn thiếu,
  không bao giờ sửa bản ghi đã có, mã công là mỏ neo. Chúng từng là fixtures, và `sync_fixtures` xoá rồi
  chèn lại mọi bản ghi mỗi lần migrate — HR chuyển `P` sang loại nghỉ phép năm có lương của họ, lần migrate
  sau lại trả nó về "Nghỉ phép năm" (sự cố 2026-10-29 của fork).
- Kiểm cấu trúc do fixtures giữ (Custom Field, Property Setter) có đủ trên site, thiếu thì ghi cảnh báo.
  Hàm này **không** tạo lại bản ghi fixtures: cơ chế `fixtures` là chủ của chúng.
- Cảnh báo Loại nghỉ chưa có mã công cả ngày nào trỏ tới (`leave_types_without_code`): mã công là mỏ neo
  của tuyến chấm công, loại nghỉ không có mã sẽ ra 0 công trong im lặng. Chỉ CẢNH BÁO, không đoán mã.
- Không tạo Workflow, Custom DocPerm hay Custom Role: RBAC của `miyano_erp` là chủ (spec mục 5.1, Q4).
- Không sửa HR Settings, không sửa bản ghi master đã có, không đụng dữ liệu chấm công hay lương.

- Công tác (Task 12, Q4): chỉ tạo role `COO`, Workflow State, Workflow Action Master mà `business_trip.py` cần,
  và chỉ khi còn thiếu (`ensure_business_trip_defaults`). Fork còn dựng Workflow "Cong Tac Approval" ở đây
  (`setup_cong_tac_workflow.ensure_workflow`); phần đó bỏ. Trên production workflow đó đang tắt và không có
  `WF-BT`; workflow của RBAC (`miyano_erp`) là chủ, tên trạng thái của nó khớp `business_trip.py`. Bản ghi
  workflow có sẵn không bị đọc, sửa hay bật lại.

Cảnh báo ca bật chấm công tự động mà chưa khai lịch tuần (`warn_shifts_without_working_days`) đến ở
Task 6, cùng `miyano_hrm/miyano_timekeeping/work_schedule.py`. Gieo mã công và cảnh báo loại nghỉ chưa
gắn mã đến ở Task 7, cùng DocType Attendance Code.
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
	# Mã công (Task 7): ba trường Link tới Attendance Code, năm trường còn lại nối `insert_after` từ chúng
	"Attendance-custom_attendance_code",
	"Attendance-custom_morning_code",
	"Attendance-custom_afternoon_code",
	"Attendance-custom_work_credit",
	"Attendance-custom_lunch",
	"Attendance-custom_lunch_override",
	"Attendance-custom_lunch_kept",
	"Attendance-custom_auto_filled",
	"Leave Type-custom_attendance_code",
	"Leave Application-custom_attendance_code",
	# Trường fork thêm thẳng vào JSON DocType chuẩn: Custom Field cùng fieldname để dùng lại cột cũ
	"Employee Advance-designation",
	"Employee Advance-travel_request",
	"Employee Checkin-verification_image",
	"Employee Checkin-device_ip",
	"Expense Claim-travel_request",
	"Expense Claim-to_employee",
	"Expense Claim-recipients_name",
	# Công tác (Task 12): Link tới Business Trip
	"Expense Claim-custom_business_trip",
	# Mẫu in "Giấy đề nghị thanh toán": số hóa đơn và ghi chú của từng dòng chi
	"Expense Claim Detail-custom_invoice_number",
	"Expense Claim Detail-custom_note",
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
	# Lương MVL (Task 13): hai bảng bậc cần DocType con `Mvl Tax Bracket` / `Mvl Grossup Bracket` của app
	"Payroll Settings-tax_brackets",
	"Payroll Settings-grossup_section",
	"Payroll Settings-grossup_brackets",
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

# Dữ liệu gieo một lần (`miyano_hrm/miyano_hrm/seed_data/`) — sau đó thuộc về HR. Loại nghỉ trước, mã
# công sau: mã công trỏ link tới loại nghỉ.
SEED_LEAVE_TYPES = "leave_type"
SEED_ATTENDANCE_CODES = "attendance_code"
# Cột hệ thống trong file xuất — để Frappe tự đặt khi chèn.
SEED_SKIP_KEYS = ("modified", "creation", "owner", "modified_by", "docstatus")


def sync_own_fixtures():
	"""Đồng bộ fixtures của app ngay trong `after_install` (Task 13).

	`install-app` của Frappe chạy `after_install` TRƯỚC `sync_fixtures`. Fork để các trường MVL của Payroll
	Settings trong JSON chuẩn nên `ensure_mvl_defaults` gieo được tham số ngay lúc cài; ở `miyano_hrm` chúng là
	Custom Field của fixtures, chưa đồng bộ thì `ensure_settings` bỏ qua và site mới không có tham số lương tới
	lần `migrate` đầu. `sync_fixtures` xoá rồi chèn lại theo file nên chạy hai lần không sao."""
	from frappe.utils.fixtures import sync_fixtures

	sync_fixtures("miyano_hrm")


def ensure_defaults() -> dict:
	"""Chạy sau khi cài và sau mỗi lần migrate. Trả về bản tóm tắt nhỏ để test kiểm."""
	seeded = seed_master_data()

	missing = check_fixture_master_data()
	if missing:
		frappe.logger("miyano_hrm").warning(
			f"miyano_hrm.setup_vn_defaults.ensure_defaults: thiếu cấu trúc do fixtures giữ "
			f"(fixtures có thể chưa đồng bộ): {missing}"
		)

	shifts_without_schedule = warn_shifts_without_working_days()

	unmapped = leave_types_without_code()
	if unmapped:
		frappe.logger("miyano_hrm").warning(
			f"miyano_hrm.setup_vn_defaults.ensure_defaults: loại nghỉ chưa có mã công cả ngày "
			f"(ngày nghỉ theo chúng sẽ ra 0 công): {unmapped}"
		)

	business_trip = ensure_business_trip_defaults()

	return {
		"seeded": seeded,
		"business_trip": business_trip,
		"missing": missing,
		"leave_types_without_code": unmapped,
		"shifts_without_working_days": shifts_without_schedule,
	}


# Trạng thái và hành động mà `business_trip.py` và workflow Công tác (`WF-BT` của RBAC) dùng; kiểu hiển thị
# chép từ `setup_cong_tac_workflow.py` của fork.
BUSINESS_TRIP_STATES = {
	"Nháp": "Warning",
	"Chờ COO duyệt": "Warning",
	"COO đã duyệt": "Success",
	"Đã ra QĐ": "Success",
	"Hoàn tất": "Success",
	"Từ chối": "Danger",
}
BUSINESS_TRIP_ACTIONS = ["Gửi duyệt", "Duyệt", "Từ chối", "Ra QĐ", "Hoàn tất"]
BUSINESS_TRIP_ROLE = "COO"


def ensure_business_trip_defaults() -> dict:
	"""Role `COO`, Workflow State, Workflow Action Master cho Công tác: chỉ tạo cái CÒN THIẾU.

	KHÔNG tạo, sửa hay bật Workflow (Q4, spec mục 5.1): workflow Công tác thuộc RBAC. Bản ghi đã có không bị
	sửa. Trả về {"Role": [...], "Workflow State": [...], "Workflow Action Master": [...]} vừa tạo."""
	created = {"Role": [], "Workflow State": [], "Workflow Action Master": []}

	if not frappe.db.exists("Role", BUSINESS_TRIP_ROLE):
		frappe.get_doc({"doctype": "Role", "role_name": BUSINESS_TRIP_ROLE, "desk_access": 1}).insert(
			ignore_permissions=True
		)
		created["Role"].append(BUSINESS_TRIP_ROLE)

	for name, style in BUSINESS_TRIP_STATES.items():
		if not frappe.db.exists("Workflow State", name):
			frappe.get_doc({"doctype": "Workflow State", "workflow_state_name": name, "style": style}).insert(
				ignore_permissions=True
			)
			created["Workflow State"].append(name)

	for name in BUSINESS_TRIP_ACTIONS:
		if not frappe.db.exists("Workflow Action Master", name):
			frappe.get_doc({"doctype": "Workflow Action Master", "workflow_action_name": name}).insert(
				ignore_permissions=True
			)
			created["Workflow Action Master"].append(name)

	return created


def seed_master_data() -> dict:
	"""Chèn loại nghỉ + mã công mặc định CÒN THIẾU; không bao giờ sửa bản ghi đã có.

	Công xoay quanh mã công, nên mã công quyết loại nghỉ chứ không ngược lại:
	  - Mã đã có trên site → để nguyên, kể cả khi HR đã chuyển nó sang loại nghỉ khác.
	  - Loại nghỉ mặc định chỉ được dựng khi CHƯA mã nào của nó có mặt trên site (site mới). Mã đã
	    có mà loại nghỉ thì không, nghĩa là HR đã chọn chỗ khác cho mã đó — dựng lại chỉ đẻ ra một
	    loại nghỉ mồ côi, chính là cái HR vừa xoá.
	  - Mã mới chèn chỉ gắn loại nghỉ mặc định nếu loại đó có mặt và chưa có mã khác giữ cùng cặp
	    (trạng thái, loại nghỉ) — nếu không `AttendanceCode.validate` sẽ chặn cả lượt migrate.

	Trả về {"Leave Type": [...], "Attendance Code": [...]} những gì vừa chèn."""
	leave_types = seed_records(SEED_LEAVE_TYPES)
	codes = seed_records(SEED_ATTENDANCE_CODES)
	seeded = {"Leave Type": [], "Attendance Code": []}

	for record in leave_types:
		name = record["name"]
		if frappe.db.exists("Leave Type", name):
			continue
		own_codes = [c["name"] for c in codes if c.get("leave_type") == name]
		if any(frappe.db.exists("Attendance Code", code) for code in own_codes):
			continue
		insert_seed(record)
		seeded["Leave Type"].append(name)

	for record in codes:
		if frappe.db.exists("Attendance Code", record["name"]):
			continue
		record = dict(record)
		leave_type = record.get("leave_type")
		if leave_type and (
			not frappe.db.exists("Leave Type", leave_type)
			or frappe.db.exists(
				"Attendance Code",
				{"leave_type": leave_type, "maps_to_status": record.get("maps_to_status")},
			)
		):
			record["leave_type"] = None
		insert_seed(record)
		seeded["Attendance Code"].append(record["name"])

	return seeded


def insert_seed(record: dict):
	doc = frappe.get_doc({k: v for k, v in record.items() if k not in SEED_SKIP_KEYS})
	# Loại nghỉ được chèn TRƯỚC mã của nó, nên hook `warn_if_unmapped` sẽ báo "chưa gắn mã" cho
	# một tình trạng chỉ kéo dài vài dòng — tắt tiếng để log migrate không đầy cảnh báo giả.
	muted = frappe.flags.mute_messages
	frappe.flags.mute_messages = True
	try:
		doc.insert(ignore_permissions=True)
	finally:
		frappe.flags.mute_messages = muted


def seed_records(seed: str) -> list[dict]:
	"""Bản ghi trong `miyano_hrm/miyano_hrm/seed_data/<seed>.json` (bỏ dòng không có `name`)."""
	path = frappe.get_app_path("miyano_hrm", "miyano_hrm", "seed_data", f"{seed}.json")
	# đường dẫn nội bộ của app (frappe.get_app_path), không đến từ request
	with open(path, encoding="utf-8") as f:  # nosemgrep
		return [record for record in json.load(f) if record.get("name")]


def leave_types_without_code() -> list[str]:
	"""Loại nghỉ chưa có mã công CẢ NGÀY nào trỏ tới — ngày nghỉ theo chúng sẽ ra 0 công.

	Không tự sửa: mã công là master data do HR quyết, đoán một ký hiệu thay họ chỉ tạo rác. Chốt
	chặn thật nằm ở Đơn xin nghỉ (`leave_attendance_code.validate_leave_type_has_code`, Task 11); hàm
	này chỉ để lỗi lộ ra lúc deploy chứ không phải lúc in bảng công."""
	linked = set(
		frappe.get_all(
			"Attendance Code",
			filters={"maps_to_status": "On Leave", "leave_type": ("is", "set")},
			pluck="leave_type",
		)
	)
	return sorted(name for name in frappe.get_all("Leave Type", pluck="name") if name not in linked)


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

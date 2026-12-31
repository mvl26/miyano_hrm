from miyano_hrm.miyano_hrm.setup_vn_defaults import FIXTURE_CUSTOM_FIELDS as _FIXTURE_CUSTOM_FIELDS
from miyano_hrm.miyano_hrm.setup_vn_defaults import FIXTURE_PROPERTY_SETTERS as _FIXTURE_PROPERTY_SETTERS

app_name = "miyano_hrm"
app_title = "Miyano HRM"
app_publisher = "miyano"
app_description = "Custom app tách riêng các tùy biến HRMS của Miyano"
app_email = "info@miyano.com.vn"
app_license = "mit"

# Apps
# ------------------

required_apps = ["hrms"]

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "miyano_hrm",
# 		"logo": "/assets/miyano_hrm/logo.png",
# 		"title": "Miyano HRM",
# 		"route": "/miyano_hrm",
# 		"has_permission": "miyano_hrm.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/miyano_hrm/css/miyano_hrm.css"
# app_include_js = "/assets/miyano_hrm/js/miyano_hrm.js"
app_include_js = [
	# bộ lọc "Working Hours By" của report chuẩn Monthly Attendance Sheet (Task 9): report không có hook
	# `doctype_js`, file này gài bộ lọc lúc script của report được nạp; cột giờ làm ở `core_patches`
	"/assets/miyano_hrm/js/monthly_attendance_sheet.js",
]

# include js, css files in header of web template
# web_include_css = "/assets/miyano_hrm/css/miyano_hrm.css"
# web_include_js = "/assets/miyano_hrm/js/miyano_hrm.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "miyano_hrm/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
doctype_js = {
	# fork bỏ đường dẫn tài liệu Frappe ở bước tour "Is Compensatory Leave" của `leave_type.js` (Task 7)
	"Leave Type": "public/js/leave_type.js",
	# bản đồ geofence (Task 8): vòng tròn vùng được phép quanh lượt chấm; Shift Location bấm bản đồ để đặt
	# toạ độ, đổi bán kính/toạ độ thì vẽ lại vòng tròn
	"Employee Checkin": "public/js/employee_checkin.js",
	"Shift Location": "public/js/shift_location.js",
	# nửa ngày chỉ cho yêu cầu MỘT ngày, ngày nửa buổi tự lấy theo Từ ngày (Task 11)
	"Attendance Request": "public/js/attendance_request.js",
	# nút tạo Tạm ứng / Thanh toán từ Đề nghị công tác đã gửi: Client Script "Action travel request" của production,
	# chuyển từ `miyano_erp` (Task 16)
	"Travel Request": "public/js/travel_request.js",
	# khối "Chữ ký" và nút "+ Thêm chữ ký" trong tab Hồ sơ
	"Employee": "public/js/employee.js",
}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
doctype_list_js = {
	# độ rộng cột danh sách Thanh toán: Client Script "Expense Claim List - Do rong cot" của production, chuyển từ
	# `miyano_erp` (Task 16)
	"Expense Claim": "public/js/expense_claim_list.js",
}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "miyano_hrm/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "miyano_hrm.utils.jinja_methods",
# 	"filters": "miyano_hrm.utils.jinja_filters"
# }
jinja = {
	# màu ô mã công trên bản in Bảng Công Tháng (Task 10): cùng nguồn màu với báo cáo chấm công tháng (Task 9)
	"methods": [
		"miyano_hrm.miyano_timekeeping.report.monthly_attendance_report.monthly_attendance_report.attendance_cell_style",
		"miyano_hrm.miyano_timekeeping.report.monthly_attendance_report.monthly_attendance_report.attendance_state_styles",
		# mẫu in "Giấy đề nghị thanh toán" của Expense Claim: mã QR mở chứng từ, số tiền bằng chữ
		"miyano_hrm.miyano_hrm.payment_request_print.payment_request_qr",
		"miyano_hrm.miyano_hrm.payment_request_print.vnd_in_words",
		# chữ ký theo tài khoản, chỉ của lần ký còn hiệu lực trên phiếu đã duyệt
		"miyano_hrm.miyano_hrm.approval_signing.payment_request_signatures",
	],
}

# Installation
# ------------

# Không dùng patch cho việc chuyển Employment Contract và module `Miyano HR` (spec mục 5.9): `install-app` đánh dấu
# mọi patch là đã chạy, và việc đổi module phải xong trước khi `migrate` đồng bộ JSON. Hàm chạy lại an toàn
before_install = ["miyano_hrm.miyano_hrm.hr_module_move.before_install"]
before_migrate = ["miyano_hrm.miyano_hrm.hr_module_move.before_migrate"]
# Cấu hình nền chạy lại an toàn: kiểm fixtures; các task sau nối thêm phần của mình (spec mục 5.3)
after_install = [
	# `install-app` chạy `after_install` TRƯỚC `sync_fixtures`; tham số lương MVL nằm trên Custom Field của
	# fixtures (fork để trong JSON chuẩn nên có sẵn lúc cài). Đồng bộ fixtures của app trước để cấu hình có đủ
	# ngay khi cài, như fork (Task 13)
	"miyano_hrm.miyano_hrm.setup_vn_defaults.sync_own_fixtures",
	"miyano_hrm.miyano_hrm.setup_vn_defaults.ensure_defaults",
	# Lương MVL (Task 13): component, cấu trúc theo loại lương, Custom Field tạo bằng code, tham số và biểu
	# thuế, mẫu in mặc định. Chạy lại an toàn, chỉ chèn cái còn thiếu, trừ vài cờ của component MVL
	# (`remove_if_zero_valued`, `do_not_include_in_accounts`), mô tả Custom Field và mẫu in mặc định của
	# Salary Slip luôn đặt lại như fork
	"miyano_hrm.miyano_payroll.setup_mvl.ensure_mvl_defaults",
	# Dừng job `daily` mới của `hrms` 15.64 đặt Inactive cho phân ca hết hạn: lịch tuần của Miyano chỉ đọc phân ca
	# Active nên ca của tháng trước sẽ rơi khỏi mẫu số lương (Q-FINAL-1). Job đã có hay chưa đều dừng được
	"miyano_hrm.miyano_hrm.upstream_jobs.stop_upstream_jobs",
	# Cấu hình nhân sự và tuỳ biến Employee chuyển từ `miyano_erp` (spec mục 5.9); chạy sau fixtures
	"miyano_hrm.miyano_hrm.hr_customizations.after_install",
	# Report "khoản tạm ứng" rồi workspace HR và khối HTML (Task 3, spec mục 5.9): báo cáo trước workspace
	"miyano_hrm.miyano_hrm.hr_reports.after_install",
	"miyano_hrm.miyano_hrm.hr_workspaces.after_install",
	# Tiếng Nhật của chuỗi `hrms` gốc thành bản ghi Translation, gieo một lần; site có sẵn nhận từ patch
	# `seed_core_ja_translations`
	"miyano_hrm.miyano_hrm.core_translations.seed_core_translations",
	# Bản dịch của app thắng ở chuỗi chỉ HR dùng (bảng thuật ngữ `docs/thuat-ngu-hr.csv`); site có sẵn nhận từ
	# patch `own_hr_translations`. Chạy sau khi gieo tiếng Nhật của `hrms`
	"miyano_hrm.miyano_hrm.hr_translations.own_hr_translations",
]
after_migrate = [
	"miyano_hrm.miyano_hrm.setup_vn_defaults.ensure_defaults",
	"miyano_hrm.miyano_payroll.setup_mvl.ensure_mvl_defaults",
	# `sync_jobs` đã chạy trước `after_migrate`; cờ dừng được `sync_jobs` giữ ở các lần sau (Q-FINAL-1)
	"miyano_hrm.miyano_hrm.upstream_jobs.stop_upstream_jobs",
	# Cấu hình nhân sự: tạo cái còn thiếu, gieo mẫu in và danh sách, đổi module của bản ghi từ `miyano_core`
	"miyano_hrm.miyano_hrm.hr_customizations.after_migrate",
	# Report "khoản tạm ứng", workspace HR, khối HTML: chỉ tạo cái còn thiếu, thay bản còn nguyên gốc của hrms
	"miyano_hrm.miyano_hrm.hr_reports.after_migrate",
	"miyano_hrm.miyano_hrm.hr_workspaces.after_migrate",
	# Bản vá lõi không áp được trên `hrms` đang cài thì ghi Error Log và in cảnh báo; không chặn migrate
	"miyano_hrm.core_patches.check_after_migrate",
]

# Uninstallation
# ------------

# before_uninstall = "miyano_hrm.uninstall.before_uninstall"
# after_uninstall = "miyano_hrm.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "miyano_hrm.utils.before_app_install"
# after_app_install = "miyano_hrm.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "miyano_hrm.utils.before_app_uninstall"
# after_app_uninstall = "miyano_hrm.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "miyano_hrm.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "miyano_hrm.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "miyano_hrm.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["miyano_hrm.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }
# Kho chữ ký: mỗi người chỉ thấy bản ghi của mình, System Manager thấy hết
permission_query_conditions = {
	"User Signature": "miyano_hrm.miyano_hrm.doctype.user_signature.user_signature.get_permission_query_conditions",
}
has_permission = {
	"User Signature": "miyano_hrm.miyano_hrm.doctype.user_signature.user_signature.has_permission",
}

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }
override_doctype_class = {
	# cầu nối mã công ↔ status/leave_type/half_day_status, `custom_work_credit`, bộ phân loại ca tách
	# buổi: phần fork sửa trong lớp `Attendance` (Task 7)
	"Attendance": "miyano_hrm.overrides.attendance.MiyanoAttendance",
	# chấm công tự động theo lịch tuần của ca, người miễn chấm công, chỉ chấm người đang làm việc (Task 8)
	"Shift Type": "miyano_hrm.overrides.shift_type.MiyanoShiftType",
	# cờ "ngoài lịch làm việc" trên lượt chấm (Task 8)
	"Employee Checkin": "miyano_hrm.overrides.employee_checkin.MiyanoEmployeeCheckin",
	# điểm có bán kính chấm công vẽ thành vòng tròn geofence (Task 8)
	"Shift Location": "miyano_hrm.overrides.shift_location.MiyanoShiftLocation",
	# nửa ngày một ngày, ngày không phải đi làm theo lịch tuần (cả `get_shifts_by_date` mới ở 15.64), nửa còn lại
	# theo lượt chấm, buổi còn lại của ngày nghỉ nửa ngày, luôn gắn ngày công về đơn (Task 11)
	"Attendance Request": "miyano_hrm.overrides.attendance_request.MiyanoAttendanceRequest",
	# đơn nghỉ không sinh ngày công cho ngày nghỉ tuần; ngày tự sinh của người miễn chấm công không chặn đơn (Task 11)
	"Leave Application": "miyano_hrm.overrides.leave_application.MiyanoLeaveApplication",
	# lương MVL (Task 13): ngày nghỉ theo lịch tuần + ngày lễ, nghỉ/vắng trên ngày lễ vẫn trừ, phiếu đoạn thử việc
	# không nhận khoản định kỳ, email phiếu lương trong thân thư và gửi ở job nền
	"Salary Slip": "miyano_hrm.overrides.salary_slip.MiyanoSalarySlip",
	# phiếu đã có = mọi phiếu nằm trong kỳ (2 phiếu đoạn của tháng tách thử việc / chính thức) (Task 13)
	"Payroll Entry": "miyano_hrm.overrides.payroll_entry.MiyanoPayrollEntry",
	# tỷ lệ BHXH / KPCĐ của tab "Lương Miyano (VN)" phải là tỷ lệ, không phải phần trăm (Task 13)
	"Payroll Settings": "miyano_hrm.overrides.payroll_settings.MiyanoPayrollSettings",
	# onboarding / separation (Task 15): ngày của task theo lịch tuần (không rơi vào thứ Bảy), hoạt động không mô tả
	# vẫn tạo được task (`Task.description` bắt buộc ở Miyano)
	"Employee Onboarding": "miyano_hrm.overrides.employee_boarding.MiyanoEmployeeOnboarding",
	"Employee Separation": "miyano_hrm.overrides.employee_boarding.MiyanoEmployeeSeparation",
}

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }
# Mỗi DocType chỉ một khoá; task sau gộp sự kiện của mình vào khoá đã có.
doc_events = {
	# Khoá kỳ (Task 10): Bảng Công Tháng đã chốt thì ngày công trong kỳ không được thêm/sửa/huỷ nữa, nếu không
	# thì bảng đã ký và phiếu lương lệch nhau trong im lặng.
	"Attendance": {
		"before_insert": "miyano_hrm.miyano_timekeeping.period_lock.guard_period_not_locked",
		"on_update_after_submit": "miyano_hrm.miyano_timekeeping.period_lock.guard_period_not_locked",
		"before_cancel": "miyano_hrm.miyano_timekeeping.period_lock.guard_period_not_locked",
	},
	# Yêu cầu chấm công (khác Đơn xin nghỉ, Task 11): ngày vẫn làm việc / tính có mặt (WFH, quên chấm công,
	# on-duty, đi muộn/về sớm). Duyệt bởi quản lý trực tiếp + ghi mã công riêng (payroll-neutral), ăn trưa theo
	# câu trả lời của người nộp. Xem `miyano_timekeeping/attendance_request_miyano.py`. Thứ tự như fork.
	# `set_default_approver` là MỘT hàm gộp luật quản lý trực tiếp của fork với Server Script người duyệt cố định
	# của production (Task 16, spec mục 5.1; bản chép ở `miyano_erp` đã gỡ): chạy đầu `validate` như fork, kết quả như
	# Server Script (chạy sau `doc_events` trên production).
	"Attendance Request": {
		"before_insert": "miyano_hrm.miyano_timekeeping.attendance_request_miyano.set_default_approver",
		"validate": [
			"miyano_hrm.miyano_timekeeping.attendance_request_miyano.set_default_approver",
			"miyano_hrm.miyano_timekeeping.attendance_request_miyano.require_lunch_answer",
		],
		"after_insert": "miyano_hrm.miyano_timekeeping.attendance_request_miyano.assign_to_approver",
		# Quyền duyệt TRƯỚC, rồi khoá kỳ (Task 10): ngày đã có bản ghi thì upstream sửa status bằng `db_set`, hook
		# của Attendance không thấy.
		"before_submit": [
			"miyano_hrm.miyano_timekeeping.attendance_request_miyano.guard_submit",
			"miyano_hrm.miyano_timekeeping.period_lock.guard_attendance_request",
		],
		"on_submit": "miyano_hrm.miyano_timekeeping.attendance_request_miyano.set_attendance_request_code",
		"before_cancel": "miyano_hrm.miyano_timekeeping.attendance_request_miyano.release_lunch_answer",
	},
	# Hợp đồng lao động (Task 16): ba Server Script HĐLĐ của production, chuyển từ `miyano_erp` (bản chép đã gỡ ở
	# đó). Kiểm tra và tính trạng thái khi lưu; ngày hết hạn hợp đồng trên hồ sơ nhân viên theo hợp đồng đang hiệu
	# lực. DocType còn ở module `Miyano HR` của `miyano_erp` tới bản xuất 04/12; controller của nó không có logic.
	"Employment Contract": {
		"validate": "miyano_hrm.miyano_hrm.hop_dong_lao_dong.kiem_tra_va_trang_thai",
		"on_update": "miyano_hrm.miyano_hrm.hop_dong_lao_dong.cap_nhat_ho_so_nhan_vien",
	},
	# Công tác (Task 12): Expense Claim tạo từ chuyến thì ghi ngược số chứng từ lên dòng người đi
	"Expense Claim": {
		"after_insert": "miyano_hrm.miyano_business_trip.doctype.business_trip.business_trip.link_claim_to_trip",
		# Nhật ký ký cho mẫu in "Giấy đề nghị thanh toán"
		"on_update": "miyano_hrm.miyano_hrm.approval_signing.sign_as_requester",
		"on_submit": "miyano_hrm.miyano_hrm.approval_signing.sign_as_approver",
		"on_cancel": "miyano_hrm.miyano_hrm.approval_signing.revoke_on_cancel",
		"on_trash": "miyano_hrm.miyano_hrm.approval_signing.revoke_on_trash",
	},
	# Gắn mã công cho Loại nghỉ ngay tại form Loại nghỉ (Task 7). Nguồn sự thật vẫn là
	# `Attendance Code.leave_type` (một loại nghỉ ứng nhiều mã: P và 1/2P); ô trên Leave Type chỉ là
	# mặt bàn để nhập, lưu thì ghi ngược. Chỉ chạm master data, không đụng ngày công đã ghi.
	"Leave Type": {
		"on_update": [
			"miyano_hrm.miyano_timekeeping.leave_type_code.sync_code_to_leave_type",
			"miyano_hrm.miyano_timekeeping.leave_type_code.warn_if_unmapped",
		],
	},
	# Mã công là neo (Task 11): chặn loại nghỉ chưa có mã, bắt chọn buổi khi nghỉ nửa ngày. Cả hai ở
	# `before_validate` để nổ TRƯỚC chốt số dư phép của upstream (xem docstring của module). Sau duyệt thì ghi mã
	# lên Attendance (thuần hiển thị).
	"Leave Application": {
		"before_validate": [
			"miyano_hrm.miyano_timekeeping.leave_attendance_code.validate_leave_type_has_code",
			"miyano_hrm.miyano_timekeeping.leave_attendance_code.validate_half_day_period",
		],
		# Khoá kỳ (Task 10): đơn nghỉ ghi lên ngày công có sẵn bằng `db_set`, hook của Attendance không thấy.
		"before_submit": "miyano_hrm.miyano_timekeeping.period_lock.guard_leave_application",
		"before_cancel": "miyano_hrm.miyano_timekeeping.period_lock.guard_leave_application",
		"on_submit": "miyano_hrm.miyano_timekeeping.leave_attendance_code.set_leave_attendance_code",
	},
	# Lương MVL (Task 13): lương NET gross-up theo công thức MVL, chạy sau `validate` của lớp Salary Slip.
	# THỨ TỰ CÁC BƯỚC LÀ BẮT BUỘC, như fork, đừng đổi:
	# 0. `probation_split`: tháng chuyển thử việc → chính thức giữa kỳ là 2 phiếu thật. Chặn phiếu phủ qua ngày
	#    chính thức ở `before_validate` (trước lỗi gốc của hrms), chặn phiếu Chính thức của kỳ trước ngày chính
	#    thức ở đầu `validate`.
	# 1. `set_working_days`: ĐẶT `total_working_days`/`payment_days` từ lịch tuần. Phải chạy TRƯỚC cổng, vì cổng
	#    so `payment_days` với "Tổng công" của bảng đã chốt mà bảng đã đếm lễ.
	# 2. `sheet_gate.gate`: chặn phiếu khi kỳ chưa chốt công và đối soát với bảng đã chốt. Mặc định TẮT, bật
	#    bằng site config `hrms_enforce_sheet_gate`.
	# 3. `apply_mvl`: engine lương, đọc số ngày đã chuẩn hoá ở bước 1.
	"Salary Slip": {
		"before_validate": "miyano_hrm.miyano_payroll.probation_split.before_validate",
		"validate": [
			"miyano_hrm.miyano_payroll.probation_split.check_official_before_confirmation",
			"miyano_hrm.miyano_payroll.salary_slip_hook.set_working_days",
			"miyano_hrm.miyano_payroll.sheet_gate.gate",
			"miyano_hrm.miyano_payroll.salary_slip_hook.apply_mvl",
		],
	},
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"miyano_hrm.tasks.all"
# 	],
# 	"daily": [
# 		"miyano_hrm.tasks.daily"
# 	],
# 	"hourly": [
# 		"miyano_hrm.tasks.hourly"
# 	],
# 	"weekly": [
# 		"miyano_hrm.tasks.weekly"
# 	],
# 	"monthly": [
# 		"miyano_hrm.tasks.monthly"
# 	],
# }
scheduler_events = {
	"hourly_long": [
		# Người miễn chấm công (Task 8): lấp đủ công mọi ngày làm việc, kể cả người không được phân ca.
		# Fork khai job này SAU `process_auto_attendance_for_all_shifts` của hrms, nhưng Frappe không chạy
		# job theo thứ tự khai (`enqueue_events` xáo ngẫu nhiên rồi đẩy từng Scheduled Job Type thành một job
		# riêng ở hàng đợi `long`); hai job được thiết kế để thứ tự không đổi kết quả
		# (`test_attendance_exempt.TestJobOrder`).
		"miyano_hrm.miyano_timekeeping.attendance_exempt.process_exempt_employees",
	],
	"cron": {
		# Hợp đồng lao động (Task 16): cập nhật trạng thái và nhắc hết hạn, 07:05 hằng ngày (giờ máy chủ), đúng lịch
		# của Server Script "HĐLĐ - Trạng thái và nhắc hết hạn hằng ngày" trên production.
		"5 7 * * *": ["miyano_hrm.miyano_hrm.hop_dong_lao_dong.trang_thai_va_nhac_het_han"],
	},
}

# Testing
# -------

before_tests = ["miyano_hrm.core_patches.apply"]

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "miyano_hrm.event.get_events"
# }
#
override_whitelisted_methods = {
	# Chặn endpoint `allow_guest` lộ số nhân viên (Task 15, Q-T15-1): production không có endpoint này.
	"hrms.subscription_utils.get_add_on_details": "miyano_hrm.miyano_hrm.blocked_endpoints.get_add_on_details",
	# Lịch tuần tách khỏi Holiday List (Task 6, spec mục 5.8). Hai endpoint chỉ được gọi qua HTTP nên
	# thay bằng hook; hàm đọc Holiday List còn được gọi trong Python thì vá ở `core_patches.py`.
	"hrms.api.get_holidays_for_employee": (
		"miyano_hrm.miyano_timekeeping.work_calendar_api.get_holidays_for_employee"
	),
	"hrms.hr.doctype.attendance.attendance.get_unmarked_days": (
		"miyano_hrm.miyano_timekeeping.work_calendar_api.get_unmarked_days"
	),
	# Gửi email phiếu lương từ danh sách (Task 13): chỉ `salary_slip_list.js` gọi qua HTTP. Kiểm người nhận ngay
	# lúc bấm, xếp hàng `miyano_hrm.overrides.salary_slip.email_salary_slips`
	"hrms.payroll.doctype.salary_slip.salary_slip.enqueue_email_salary_slips": (
		"miyano_hrm.overrides.salary_slip.enqueue_email_salary_slips"
	),
	# Lịch tháng dạng lưới (Task 16): khối HTML gọi `/api/method/mg_lich_thang` bằng tên trần của Server Script API
	# trên production. Giữ đúng tên đó; chuyển từ `miyano_erp`.
	"mg_lich_thang": "miyano_hrm.miyano_hrm.lich_thang.mg_lich_thang",
}

# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "miyano_hrm.task.get_dashboard_data"
# }
override_doctype_dashboards = {
	# fork thêm `links` Expense Claim / Employee Advance vào JSON chuẩn của Travel Request (Task 5)
	"Travel Request": "miyano_hrm.miyano_business_trip.dashboards.travel_request",
}

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]
# nhật ký ký giữ lại khi phiếu nháp bị xoá (đã thu hồi), không chặn việc xoá
ignore_links_on_delete = ["Approval Signature"]

# Request Events
# ----------------
before_request = ["miyano_hrm.core_patches.apply"]
# after_request = ["miyano_hrm.utils.after_request"]

# Job Events
# ----------
before_job = ["miyano_hrm.core_patches.apply"]
# after_job = ["miyano_hrm.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"miyano_hrm.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

# Fixtures
# --------
# Fixtures của fork `hrms` (Task 5). Danh sách này là chủ của các bản ghi trong nó: công cụ của luồng
# 04/12 phải loại chúng khỏi `custom/*.json`. Tên bản ghi nằm ở `setup_vn_defaults`, dùng chung với test.
# Khi luồng 04/12 có danh sách fixtures sinh ra, ghép: `fixtures = <danh sách sinh ra> + _FORK_FIXTURES`.
_FORK_FIXTURES = [
	{"dt": "Custom Field", "filters": {"name": ["in", _FIXTURE_CUSTOM_FIELDS]}},
	{"dt": "Property Setter", "filters": {"name": ["in", _FIXTURE_PROPERTY_SETTERS]}},
]
fixtures = _FORK_FIXTURES

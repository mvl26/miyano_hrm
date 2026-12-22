# Copyright (c) 2026, Miyano Việt Nam.
"""Phần fork sửa thẳng trong JSON DocType chuẩn của `hrms` (spec mục 3.1, 5.3), chuyển ở Task 5.

- Trường fork thêm thẳng vào JSON chuẩn thành Custom Field **cùng fieldname, fieldtype, options**, để
  cột cũ trong DB và dữ liệu của nó được dùng lại khi `hrms` về bản gốc.
- Thuộc tính trường hoặc DocType fork đổi thành Property Setter, giá trị lấy từ JSON của `0c2e5de`.
- Liên kết (Connections) fork thêm vào Travel Request thành hook `override_doctype_dashboards`.

Bảng dưới chép từ JSON DocType của fork `0c2e5de`. Payroll Settings `tax_brackets`, `grossup_section`,
`grossup_brackets` thêm ở Task 13, cùng DocType con MVL của chúng.
"""

from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import cstr
from frappe.utils.fixtures import sync_fixtures

from miyano_hrm.miyano_hrm.setup_vn_defaults import FIXTURE_PROPERTY_SETTERS

MVL_INTRO_HTML = (
	"<p>Tham số tính lương Miyano (engine MVL) (theo <code>docs/Cong_thuc_tinh_luong_MVL.md</code>). "
	"Đóng gói sẵn khi cài app, sửa được tại đây khi luật thay đổi. Số liệu riêng từng nhân viên nằm ở "
	"<b>Salary Structure Assignment</b>.</p>"
)

# (doctype, fieldname, fieldtype, options) — từ JSON DocType chuẩn của fork
FORK_STANDARD_FIELDS = [
	("Employee Advance", "designation", "Data", None),
	("Employee Advance", "travel_request", "Link", "Travel Request"),
	("Employee Checkin", "device_ip", "Data", None),
	("Employee Checkin", "verification_image", "Attach Image", None),
	("Expense Claim", "to_employee", "Link", "Employee"),
	("Expense Claim", "recipients_name", "Data", None),
	("Expense Claim", "travel_request", "Link", "Travel Request"),
	("Travel Request", "designation", "Data", None),
	("Salary Slip", "so_nguoi_phu_thuoc", "Int", None),
	("Salary Slip", "ma_chinh_sach_bhxh", "Data", None),
	("Payroll Settings", "mvl_tab", "Tab Break", None),
	("Payroll Settings", "mvl_intro_html", "HTML", MVL_INTRO_HTML),
	("Payroll Settings", "deductions_section", "Section Break", None),
	("Payroll Settings", "personal_deduction", "Currency", None),
	("Payroll Settings", "dependent_deduction", "Currency", None),
	("Payroll Settings", "column_break_ded", "Column Break", None),
	("Payroll Settings", "lunch_rate_per_day", "Currency", None),
	("Payroll Settings", "probation_coefficient", "Float", None),
	("Payroll Settings", "insurance_section", "Section Break", None),
	("Payroll Settings", "insurance_company_rate", "Float", None),
	("Payroll Settings", "column_break_ins", "Column Break", None),
	("Payroll Settings", "insurance_employee_rate", "Float", None),
	("Payroll Settings", "union_fee_rate", "Float", None),
	("Payroll Settings", "tax_section", "Section Break", None),
	("Payroll Settings", "tax_brackets", "Table", "Mvl Tax Bracket"),
	("Payroll Settings", "grossup_section", "Section Break", None),
	("Payroll Settings", "grossup_brackets", "Table", "Mvl Grossup Bracket"),
]

# Mô tả trong Property Setter là chuỗi gốc tiếng Anh; bản tiếng Việt của fork nằm ở translations/vi.csv.
SHIFT_TYPE_HOLIDAY_DESCRIPTION = (
	"Whether a day off (Sat/Sun/holiday) on which the employee punched counts as a workday.\n\n"
	"• OFF (default): a day off does NOT create an attendance record even if there are punches. The punches "
	"are still stored and show the flag “Day off but checked in” on the Monthly Attendance Review page for HR "
	"to handle separately (compensatory leave, overtime…).\n"
	"• ON: a day off is processed like a normal day: lunch break excluded, the minimum hours give a full "
	"workday (X), fewer hours give 1/2X."
)

# (doctype, fieldname hoặc None nếu là thuộc tính DocType, thuộc tính, giá trị trong JSON fork).
# None = fork bỏ thuộc tính đó khỏi JSON.
FORK_PROPERTIES = [
	(
		"Attendance Request",
		"half_day",
		"depends_on",
		"eval:doc.from_date && doc.to_date && doc.from_date == doc.to_date",
	),
	(
		"Attendance Request",
		"half_day",
		"description",
		"Only available when From Date and To Date are the same day; choose Morning / Afternoon in the Session "
		"field.",
	),
	("Attendance Request", "half_day_date", "description", "Taken from From Date when half day is selected."),
	("Attendance Request", "half_day_date", "hidden", 1),
	("Attendance Request", "half_day_date", "mandatory_depends_on", None),
	("Attendance Request", "half_day_date", "read_only", 1),
	(
		"Attendance Request",
		"include_holidays",
		"description",
		"Includes days that are NOT working days: weekends and public holidays. When ticked, the slip "
		"generates workdays for those days too; ticking it by mistake creates extra workdays.",
	),
	("Attendance Request", "include_holidays", "label", "Include Non-Working Days"),
	(
		"Attendance Request",
		"reason",
		"options",
		"Work From Home\nOn Duty\nRemote Work\nMissed Punch\nLate Or Early Leave",
	),
	("Employee Checkin", "time", "read_only_depends_on", None),
	("Expense Claim", None, "track_changes", 1),
	("Expense Claim", "expense_details", "label", "Expense"),
	("Leave Allocation", "expired", "hidden", 0),
	("Leave Allocation", "expired", "read_only", 0),
	("Shift Location", "latitude", "precision", "5"),
	("Shift Location", "longitude", "precision", "5"),
	("Shift Type", None, "documentation", None),
	("Shift Type", "mark_auto_attendance_on_holidays", "description", SHIFT_TYPE_HOLIDAY_DESCRIPTION),
	("Shift Type", "mark_auto_attendance_on_holidays", "label", "Mark Auto Attendance on Non-Working Days"),
]

# precision fork đặt cho bốn trường ngày công của phiếu lương (payment_days đi thẳng vào số tiền)
SALARY_SLIP_DAY_PRECISIONS = {
	"payment_days": "2",
	"absent_days": "2",
	"total_working_days": "2",
	"leave_without_pay": "2",
}

# Bốn thuộc tính fork đổi mà trên cloud đã có Property Setter cùng tên do chủ khác giữ, giá trị khác
# JSON fork và đang có hiệu lực (inventory mục 5.9 ghi chú 3): không được sinh fixtures cho chúng.
CLOUD_OWNED_PROPERTY_SETTERS = (
	"Leave Allocation-total_leaves_allocated-read_only",
	"Expense Claim-main-field_order",
	"Travel Request-main-field_order",
	"Employee Checkin-time-in_list_view",
)


def norm(value):
	"""So giá trị thuộc tính bất kể kiểu: 0 / None / "" là cùng một nghĩa "không đặt"."""
	return "" if value in (None, 0, "0", "") else cstr(value)


class TestForkStandardFields(FrappeTestCase):
	def test_fields_exist_with_fork_types(self):
		for doctype, fieldname, fieldtype, options in FORK_STANDARD_FIELDS:
			with self.subTest(doctype=doctype, fieldname=fieldname):
				df = frappe.get_meta(doctype).get_field(fieldname)
				self.assertIsNotNone(df, f"{doctype} thiếu trường {fieldname}")
				self.assertEqual(df.fieldtype, fieldtype)
				self.assertEqual(df.options or None, options)

	def test_salary_slip_day_precisions(self):
		meta = frappe.get_meta("Salary Slip")
		for fieldname, precision in SALARY_SLIP_DAY_PRECISIONS.items():
			with self.subTest(fieldname=fieldname):
				self.assertEqual(cstr(meta.get_field(fieldname).precision), precision)

	def test_changed_properties_match_fork(self):
		for doctype, fieldname, prop, value in FORK_PROPERTIES:
			with self.subTest(doctype=doctype, fieldname=fieldname, prop=prop):
				meta = frappe.get_meta(doctype)
				actual = meta.get(prop) if fieldname is None else meta.get_field(fieldname).get(prop)
				self.assertEqual(norm(actual), norm(value))

	def test_cloud_owned_property_setters_are_not_fixtures(self):
		for name in CLOUD_OWNED_PROPERTY_SETTERS:
			self.assertNotIn(name, FIXTURE_PROPERTY_SETTERS)

	def test_travel_request_connections(self):
		"""Fork thêm `links` vào Travel Request: tab Connections có Expense Claim và Employee Advance."""
		data = frappe.get_meta("Travel Request").get_dashboard_data()
		groups = {group["label"]: group["items"] for group in data.transactions}
		self.assertIn("Expense Claim", groups.get("Expense", []))
		self.assertIn("Employee Advance", groups.get("Advance", []))
		for doctype in ("Expense Claim", "Employee Advance"):
			fieldname = (data.non_standard_fieldnames or {}).get(doctype, data.fieldname)
			self.assertEqual(fieldname, "travel_request")


class TestExistingColumnIsReused(FrappeTestCase):
	"""Review Focus 2: cột của trường fork thêm thẳng vào JSON chuẩn vẫn còn trong DB production khi
	`hrms` về bản gốc. Custom Field cùng fieldname phải dùng lại cột đó, giữ dữ liệu, và không báo
	"A field with the name … already exists".

	DDL trong MariaDB tự commit, `sync_fixtures` cũng commit, nên rollback theo test không dọn được:
	test tự trả site về đúng trạng thái nó gặp (cột, Custom Field), và xoá dòng test của nó.

	`sync_fixtures` chạy với cờ `in_migrate` như trong `bench migrate`. Ngoài migrate, `validate_fields`
	của Frappe kiểm thêm vài luật (ví dụ `in_list_view` trên trường Attach Image do một Property Setter
	có sẵn bật), các luật này không chạy lúc migrate nên không thuộc điều cần chứng minh ở đây."""

	DOCTYPE = "Expense Claim"
	FIELDNAME = "travel_request"
	CUSTOM_FIELD = "Expense Claim-travel_request"
	ROW = "_Test Miyano cot cu travel_request"
	VALUE = "_Test Miyano TR cot cu"

	@property
	def table(self):
		return f"tab{self.DOCTYPE}"

	def column_exists(self):
		return bool(frappe.db.sql(f"show columns from `{self.table}` like %s", self.FIELDNAME))

	def sync_fixtures(self):
		"""Bước `sync_fixtures` của `bench migrate`. `patch.dict` trả lại mọi cờ, kể cả `in_fixtures`
		mà `sync_fixtures` để bật nếu giữa chừng có lỗi."""
		with patch.dict(frappe.flags, {"in_migrate": True}):
			sync_fixtures("miyano_hrm")

	def restore(self, had_custom_field, had_column):
		frappe.db.rollback()
		frappe.db.delete(self.DOCTYPE, {"name": self.ROW})
		frappe.db.commit()  # nosemgrep
		has_custom_field = bool(frappe.db.exists("Custom Field", self.CUSTOM_FIELD))
		if had_custom_field and not has_custom_field:
			self.sync_fixtures()
		if not had_custom_field and has_custom_field:
			frappe.db.delete("Custom Field", {"name": self.CUSTOM_FIELD})
		frappe.db.commit()  # nosemgrep
		if not had_column and self.column_exists():
			frappe.db.sql_ddl(f"alter table `{self.table}` drop column `{self.FIELDNAME}`")
		frappe.cache.hdel("table_columns", self.table)
		frappe.clear_cache(doctype=self.DOCTYPE)

	def test_existing_column_is_reused(self):
		had_custom_field = bool(frappe.db.exists("Custom Field", self.CUSTOM_FIELD))
		had_column = self.column_exists()
		self.addCleanup(self.restore, had_custom_field, had_column)

		# 1. cột có sẵn như trên DB production (fork tạo từ JSON chuẩn), có dữ liệu
		if not had_column:
			frappe.db.sql_ddl(f"alter table `{self.table}` add column `{self.FIELDNAME}` varchar(140)")
			frappe.cache.hdel("table_columns", self.table)
		frappe.db.sql(
			f"insert into `{self.table}` (name, `{self.FIELDNAME}`) values (%s, %s)", (self.ROW, self.VALUE)
		)

		# 2. meta không còn trường: hrms gốc không có nó, Custom Field chưa có
		frappe.db.delete("Custom Field", {"name": self.CUSTOM_FIELD})
		frappe.clear_cache(doctype=self.DOCTYPE)
		self.assertFalse(frappe.get_meta(self.DOCTYPE).has_field(self.FIELDNAME))

		# 3. migrate nạp fixtures: không được báo "already exists"
		self.sync_fixtures()

		# 4. Custom Field có lại, cột cũ và giá trị cũ còn nguyên
		frappe.clear_cache(doctype=self.DOCTYPE)
		self.assertTrue(frappe.db.exists("Custom Field", self.CUSTOM_FIELD))
		self.assertEqual(frappe.get_meta(self.DOCTYPE).get_field(self.FIELDNAME).fieldtype, "Link")
		self.assertEqual(frappe.db.get_value(self.DOCTYPE, self.ROW, self.FIELDNAME), self.VALUE)

# Copyright (c) 2026, Miyano Việt Nam.
"""Lớp `MiyanoSalarySlip`, `MiyanoPayrollEntry`, `MiyanoPayrollSettings` và bản vá báo cáo Income Tax Deductions
thay phần fork `0c2e5de` sửa trong lõi lương của `hrms` (Task 13).

- Hook `override_doctype_class` trỏ đúng lớp, và bản ghi dựng ra là lớp của Miyano.
- Những phương thức gốc mà lớp con chép thân hoặc dựa vào được ghim mã băm trên `hrms` 16.60.3 (nhánh fix/loi-v16). Upstream 15.51
  (gốc của fork) → 15.64 KHÔNG đổi các phương thức đếm ngày của phiếu, nên `payment_days`, `absent_days`,
  `leave_without_pay` của lớp con ra đúng số của fork. Nâng `hrms` làm đổi chúng thì test đỏ: đọc lại phương thức
  gốc và lớp con, đừng chỉ cập nhật mã băm.
- Hành vi Miyano mà fork khẳng định trong `test_salary_slip.py` của upstream (test upstream bị sửa, không chuyển
  nguyên file): vắng trên ngày NGHỈ TUẦN chỉ trừ khi bật "consider marked attendance on holidays", vắng trên ngày LỄ
  luôn trừ (`get_rest_days_for_employee`, fork 2026-12-03); nghỉ không lương phủ qua cuối tuần chỉ trừ ngày làm
  việc (`test_payment_days_calculation_for_lwp_on_month_boundaries`). Mẫu số và số ngày theo lịch tuần còn được
  kiểm ở `test_working_days_invariance`, ngày lễ ở `tests/test_leave_on_public_holiday`.
- Báo cáo Income Tax Deductions (`test_income_tax_deductions.py` của fork): cột PAN chỉ có khi Employee có trường
  `pan_number`.
"""

from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase, change_settings
from frappe.utils import flt, getdate
from hrms.payroll.doctype.payroll_entry.payroll_entry import PayrollEntry
from hrms.payroll.doctype.payroll_settings.payroll_settings import PayrollSettings
from hrms.payroll.doctype.salary_slip.salary_slip import SalarySlip

from miyano_hrm import core_patches
from miyano_hrm.overrides.payroll_entry import MiyanoPayrollEntry
from miyano_hrm.overrides.payroll_settings import MiyanoPayrollSettings
from miyano_hrm.overrides.salary_slip import MiyanoSalarySlip
from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.work_calendar_fixture import COMPANY_HOLIDAY, build_scenario

OVERRIDES = {
	"Salary Slip": ("miyano_hrm.overrides.salary_slip.MiyanoSalarySlip", MiyanoSalarySlip, SalarySlip),
	"Payroll Entry": (
		"miyano_hrm.overrides.payroll_entry.MiyanoPayrollEntry",
		MiyanoPayrollEntry,
		PayrollEntry,
	),
	"Payroll Settings": (
		"miyano_hrm.overrides.payroll_settings.MiyanoPayrollSettings",
		MiyanoPayrollSettings,
		PayrollSettings,
	),
}

# Phương thức của `SalarySlip` (`hrms` 16.60.3) mà `MiyanoSalarySlip` chép thân hoặc dựa vào, kèm sha256. v16 đổi so với
# 15.64: ngày lễ nửa buổi (`half_day_holidays`) trong các phương thức đếm ngày, `lwp_days_corrected`, PPL đọc hệ số là
# phần được trả, Employee Benefit Ledger trong `add_additional_salary_components`, `get_holidays_for_employee` đọc
# Holiday List theo khoảng ngày (lớp con thay hẳn bằng lịch tuần). Hai thân chép đã theo v16 (xem docstring lớp con).
# - chép thân 15.64 rồi sửa đúng chỗ fork sửa: `get_working_days_details` (hai chỗ `holidays` → `rest_days`),
#   `set_salary_structure_assignment` (lỗi thiếu bản phân bổ), `add_additional_salary_components` (bỏ khoản định
#   kỳ trên phiếu đoạn thử việc; giữ phần 15.64 thêm), `email_salary_slip` (thay hẳn);
# - viết lại theo fork: `get_holidays_for_employee`;
# - không sửa nhưng là đường đếm ngày mà số trên phiếu phụ thuộc (giống hệt 15.51, gốc của fork).
UPSTREAM_SALARY_SLIP_METHODS = {
	"get_working_days_details": "e4db2781399c1074f11b3925379a70c02f877c48bcd8ce82e7a54e5d7113bb39",
	"get_holidays_for_employee": "1914c96fca877a88d7789eab79def1a8d491deb8ffb880acebf34d8bb5a11b12",
	"set_salary_structure_assignment": "1ca5c730066bf5bda116212221f3d9607e41cb17f04476514df826138fb52180",
	"add_additional_salary_components": "39e5112b8e64e6547ef53794409fa2527c1cdb7349101a3a4613285ec19378b8",
	"email_salary_slip": "45d854c5bd6511f5c225e23bde9479eb6d785a5a2ac9ae435b28b29f142adc64",
	"calculate_lwp_ppl_and_absent_days_based_on_attendance": (
		"adc767c4e29b2871d704c20745bc89b4bbf2a5890060ce3c08a28aa7ed0e8b4b"
	),
	"calculate_lwp_or_ppl_based_on_leave_application": (
		"204277eb0b68f342c6dbf87b66598afe642ecc1dc6d45c5cf8c5e520a1c86fca"
	),
	"get_half_absent_days": "f488f208e51d44ae1aef45ab2bbc178da480eb44f810b227639e5dde9780a655",
	"get_unmarked_days": "43d54fd4660dd780239bf2bf5ca30b20ebbd89c7dc3fc94914512e0c1aa39de4",
	"get_payment_days": "a01e6c91407659b2a8c841a3a224cdfa30dfdb92cfc18e1275509ed3abd4f0d3",
	"_get_days_outside_period": "5b0257fa4377e78bff9426c2ca46ec03d796a4317f929953ed0022e2d87bd090",
	"_get_marked_attendance_days": "20f3c0a007a074899767db261f0832d782c47887b0612e653d5fd1c938fecec2",
	"_get_number_of_holidays": "dc040dd243676aa2fd033e95089374eade9171e322787fad65ba3906b3300f60",
}
# Gốc chưa có; lớp con định nghĩa mới. Gốc thêm vào thì phải đọc lại lớp con.
UPSTREAM_SALARY_SLIP_ABSENT = (
	"get_rest_days_for_employee",
	"deliver_email",
	"slip_html_for_email",
	"slip_print_language",
)

# `PayrollEntry.validate_existing_salary_slips`: chép thân 15.64, đổi điều kiện ngày (phiếu NẰM TRONG kỳ).
UPSTREAM_PAYROLL_ENTRY_METHODS = {
	"validate_existing_salary_slips": "2193e6d8826f1da414dfa920ce25a939077edd339be36090df173ae6d27ad412",
}
# `PayrollSettings.validate`: lớp con gọi `super()` rồi kiểm tỷ lệ MVL.
UPSTREAM_PAYROLL_SETTINGS_METHODS = {
	"validate": "a3ec29b418cba5a53fb4cb6d487cf87a51ed51856b5df234f788a687308ebb66",
}


class TestPayrollOverrides(FrappeTestCase):
	def test_hooks_point_at_the_miyano_classes(self):
		for doctype, (path, own, base) in OVERRIDES.items():
			with self.subTest(doctype=doctype):
				self.assertEqual(
					frappe.get_hooks("override_doctype_class", app_name="miyano_hrm").get(doctype), [path]
				)
				self.assertEqual(frappe.get_hooks("override_doctype_class").get(doctype), [path])
				self.assertTrue(issubclass(own, base))
				self.assertIsInstance(frappe.get_doc({"doctype": doctype}), own)

	def test_upstream_methods_the_overrides_build_on_are_unchanged(self):
		for base, pins in (
			(SalarySlip, UPSTREAM_SALARY_SLIP_METHODS),
			(PayrollEntry, UPSTREAM_PAYROLL_ENTRY_METHODS),
			(PayrollSettings, UPSTREAM_PAYROLL_SETTINGS_METHODS),
		):
			for name, sha in pins.items():
				self.assertEqual(core_patches.source_hash(vars(base)[name]), sha, f"{base.__name__}.{name}")
		for name in UPSTREAM_SALARY_SLIP_ABSENT:
			self.assertFalse(hasattr(SalarySlip, name), name)

	def test_no_helper_name_starts_with_an_underscore(self):
		"""CLAUDE.md: phương thức Document bắt đầu bằng `_` là bẫy; lớp con không thêm tên như vậy."""
		for _path, own, _base in OVERRIDES.values():
			# chỉ xét phương thức: frappe v16 tự gắn cờ `_computed_ct_props_updated` lên lớp Document
			own_names = [
				n
				for n, v in vars(own).items()
				if n.startswith("_") and not n.startswith("__") and (callable(v) or isinstance(v, property))
			]
			self.assertEqual(own_names, [], own.__name__)


class TestPayrollEntryPatches(FrappeTestCase):
	"""Ba hàm cấp module của `payroll_entry.py` được vá (gọi theo tên trong chính module đó, không ai import)."""

	def test_module_functions_are_patched(self):
		import hrms.payroll.doctype.payroll_entry.payroll_entry as module

		for key, name in (
			("payroll_entry_get_filtered_employees", "get_filtered_employees"),
			("payroll_entry_remove_payrolled_employees", "remove_payrolled_employees"),
			("payroll_entry_create_salary_slips_for_employees", "create_salary_slips_for_employees"),
		):
			self.assertEqual(getattr(getattr(module, name), "_miyano_core_patch", None), key, name)


class RestDayBase(PerTestRollback, FrappeTestCase):
	"""Nhân viên A của cảnh lịch 2027 (`work_calendar_fixture`): ca T2-T6, Holiday List 2027 có lễ công ty
	16/06/2027 (thứ Tư). 06/2027 có 22 ngày T2-T6 (gồm ngày lễ)."""

	START, END = getdate("2027-06-01"), getdate("2027-06-30")
	SCHEDULED = 22

	def setUp(self):
		self.scenario = build_scenario()
		self.employee = self.scenario.employees["A"]

	def numbers(self) -> frappe._dict:
		"""Bốn con số lương, đi qua ĐÚNG đường thật: controller tính rồi hook đặt lại mẫu số."""
		from miyano_hrm.miyano_payroll.salary_slip_hook import set_working_days

		slip = frappe.new_doc("Salary Slip")
		slip.employee = self.employee
		slip.company = self.scenario.company
		slip.start_date, slip.end_date = self.START, self.END
		slip.get_working_days_details()
		set_working_days(slip)
		return frappe._dict(
			{
				f: flt(slip.get(f))
				for f in ("total_working_days", "payment_days", "absent_days", "leave_without_pay")
			}
		)


class TestAbsenceOnRestDayVersusPublicHoliday(RestDayBase):
	"""Fork `test_consider_marked_attendance_on_holidays`: cờ chỉ còn quyết định NGÀY NGHỈ TUẦN; vắng trên NGÀY
	LỄ luôn trừ, vì ngày lễ nằm trong công chuẩn."""

	def mark_absent(self, day):
		att = frappe.get_doc(
			{
				"doctype": "Attendance",
				"employee": self.employee,
				"attendance_date": getdate(day),
				"company": self.scenario.company,
				"status": "Absent",
			}
		)
		att.flags.ignore_validate = True  # kỳ 2027 là ngày tương lai
		att.insert(ignore_permissions=True)
		att.submit()

	@change_settings(
		"Payroll Settings",
		{
			"payroll_based_on": "Attendance",
			"include_holidays_in_total_working_days": 1,
			"consider_marked_attendance_on_holidays": 1,
			"consider_unmarked_attendance_as": "Present",
		},
	)
	def test_both_are_deducted_when_the_flag_is_on_and_only_the_holiday_when_off(self):
		self.assertEqual(getdate(COMPANY_HOLIDAY).weekday(), 2, "tiền đề: lễ công ty rơi thứ Tư")
		self.mark_absent("2027-06-13")  # Chủ nhật: ngày nghỉ tuần
		self.mark_absent(COMPANY_HOLIDAY)

		on = self.numbers()
		self.assertEqual(on.total_working_days, self.SCHEDULED)
		self.assertEqual(on.absent_days, 2)
		self.assertEqual(on.payment_days, self.SCHEDULED - 2)

		frappe.db.set_single_value("Payroll Settings", "consider_marked_attendance_on_holidays", 0)
		off = self.numbers()
		self.assertEqual(off.total_working_days, self.SCHEDULED)
		self.assertEqual(off.absent_days, 1, "vắng Chủ nhật bỏ qua, vắng ngày lễ vẫn trừ")
		self.assertEqual(off.payment_days, self.SCHEDULED - 1)


class TestUnpaidLeaveAcrossWeekends(RestDayBase):
	"""Fork `test_payment_days_calculation_for_lwp_on_month_boundaries` (lịch T2-T6): ngày nghỉ không lương rơi
	vào T7/CN không bị trừ, đơn vắt qua đầu/cuối tháng chỉ trừ phần trong kỳ."""

	def unpaid_leave(self, from_date, to_date):
		leave = frappe.get_doc(
			{
				"doctype": "Leave Application",
				"employee": self.employee,
				"leave_type": "Nghỉ không lương",
				"from_date": from_date,
				"to_date": to_date,
				"company": self.scenario.company,
				"status": "Approved",
			}
		)
		leave.insert(ignore_permissions=True)
		leave.submit()

	@change_settings(
		"Payroll Settings", {"payroll_based_on": "Leave", "include_holidays_in_total_working_days": 0}
	)
	def test_only_working_days_of_the_period_are_docked(self):
		self.assertEqual(frappe.db.get_value("Leave Type", "Nghỉ không lương", "is_lwp"), 1)
		self.unpaid_leave("2027-05-28", "2027-06-02")  # trong kỳ: 01, 02/06 (T3, T4) = 2
		self.unpaid_leave("2027-06-09", "2027-06-12")  # 09-11/06 (T4-T6) = 3; 12/06 là thứ Bảy
		self.unpaid_leave("2027-06-27", "2027-07-02")  # 27/06 Chủ nhật; 28-30/06 = 3

		got = self.numbers()
		self.assertEqual(got.leave_without_pay, 8)
		self.assertEqual(got.total_working_days, self.SCHEDULED)
		self.assertEqual(got.payment_days, self.SCHEDULED - 8)

	@change_settings(
		"Payroll Settings", {"payroll_based_on": "Leave", "include_holidays_in_total_working_days": 0}
	)
	def test_corrected_unpaid_days_are_paid_back_only_when_payroll_correction_agrees(self):
		"""hrms v16: `get_working_days_details(lwp_days_corrected=...)` cộng lại số ngày không lương đã chỉnh bằng
		Payroll Correction. Thân chép phải nhận tham số này và giữ đúng cách gốc kiểm."""
		self.unpaid_leave("2027-06-09", "2027-06-11")  # 3 ngày T4-T6

		def payment_days(corrected, verified):
			slip = frappe.new_doc("Salary Slip")
			slip.employee = self.employee
			slip.company = self.scenario.company
			slip.start_date, slip.end_date = self.START, self.END
			with patch(
				"miyano_hrm.overrides.salary_slip.verify_lwp_days_corrected", return_value=verified
			) as verify:
				slip.get_working_days_details(lwp_days_corrected=corrected)
			if corrected:
				verify.assert_called_once_with(self.employee, self.START, self.END, corrected)
			return flt(slip.payment_days)

		base = payment_days(None, True)  # trước hook đặt lại mẫu số, chỉ so chênh lệch
		self.assertGreater(base, 0)
		self.assertEqual(payment_days(2, True), base + 2)
		self.assertEqual(payment_days(2, False), base)


class TestIncomeTaxDeductionsPanColumn(PerTestRollback, FrappeTestCase):
	"""Fork: cột PAN của báo cáo Income Tax Deductions chỉ dựng khi Employee THỰC SỰ có trường `pan_number`;
	công ty khai country India mà Employee không có trường đó thì truy vấn từng vỡ (Unknown column)."""

	def run_report(self, region="India", has_pan=True):
		from hrms.payroll.report.income_tax_deductions import income_tax_deductions as report

		real_get_meta = frappe.get_meta

		def get_meta(doctype, *args, **kwargs):
			meta = real_get_meta(doctype, *args, **kwargs)
			if doctype == "Employee" and not has_pan:
				fake = frappe._dict(
					has_field=lambda fieldname: fieldname != "pan_number" and meta.has_field(fieldname)
				)
				return fake
			return meta

		with (
			patch("erpnext.get_region", return_value=region),
			patch.object(frappe, "get_meta", get_meta),
		):
			columns, data = report.execute(frappe._dict(company=frappe.db.get_value("Company", {}, "name")))
		return [c["fieldname"] for c in columns]

	def test_india_company_without_the_pan_field_drops_the_column(self):
		self.assertNotIn("pan_number", self.run_report(has_pan=False))

	def test_india_company_with_the_pan_field_keeps_the_column(self):
		if not frappe.get_meta("Employee").has_field("pan_number"):
			self.skipTest("Employee trên site không có trường pan_number")
		self.assertIn("pan_number", self.run_report(has_pan=True))

	def test_other_countries_never_get_the_column(self):
		self.assertNotIn("pan_number", self.run_report(region="Vietnam"))

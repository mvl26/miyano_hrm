# Copyright (c) 2026, Miyano Việt Nam.
"""Lớp `SalarySlip` của Miyano và hai hàm gửi email phiếu lương (Task 13).

Chuyển phần fork `0c2e5de` sửa trong `hrms/payroll/doctype/salary_slip/salary_slip.py` sang lớp con, gắn bằng
`override_doctype_class`. Upstream 15.51 → 15.64 KHÔNG đổi các phương thức đếm ngày của phiếu
(`get_working_days_details`, `calculate_lwp_ppl_and_absent_days_based_on_attendance`, `get_half_absent_days`,
`get_unmarked_days`, `get_payment_days`, ...): `payment_days`, `absent_days`, `leave_without_pay` tính đúng như fork.
Mã băm các phương thức gốc mà lớp con chép thân hoặc dựa vào được ghim ở
`miyano_payroll/tests/test_salary_slip_override.UPSTREAM_METHODS`.

hrms v16 (nhánh `fix/loi-v16`, 16.60.3) đổi các phương thức đếm ngày: thêm ngày lễ nửa buổi (`half_day_holidays`,
tính nửa ngày), `lwp_days_corrected`, và nghỉ hưởng một phần lương (PPL) đọc hệ số là PHẦN ĐƯỢC TRẢ. Ba Leave Type
PPL của Miyano có hệ số 0 nên số ngày không lương như v15. Hai phương thức chép thân đã theo bản v16.

- `get_holidays_for_employee`: ngày KHÔNG phải đi làm = ngoài lịch tuần CỘNG ngày lễ (lịch tuần tách khỏi Holiday
  List, spec mục 5.8), nhớ theo phiếu thay vì cache redis;
- `get_rest_days_for_employee` (mới) và `get_working_days_details` (thân 16.60.3 chép, hai chỗ ngày nghỉ →
  `rest_days`): bản ghi nghỉ/vắng chỉ được bỏ qua trên ngày NGHỈ TUẦN, ngày lễ vẫn trừ;
- `set_salary_structure_assignment` (thân 15.64 chép): lỗi thiếu bản phân bổ nêu tên nhân viên và cách lập
  phiếu tháng tách thử việc / chính thức;
- `add_additional_salary_components` (thân 16.60.3 chép, gồm phần 15.64 thêm: bỏ khoản bằng 0 của component
  `remove_if_zero_valued`, và phần v16 thêm: ghi Employee Benefit Ledger): phiếu đoạn thử việc không nhận khoản định kỳ;
- email: chọn người nhận trong request, render và gửi trong job nền sau commit, phiếu nằm trong thân email
  (không PDF, trừ khi bật mã hoá). Gộp phần 15.64 thêm: `send_after` theo ngày hạch toán.

Mẫu số lương (`total_working_days`, `payment_days`) được ĐẶT lại theo lịch tuần ở
`miyano_payroll/salary_slip_hook.set_working_days` (`doc_events`), rồi engine MVL (`apply_mvl`) ghi số tiền.

`enqueue_email_salary_slips` chỉ được gọi qua HTTP (`salary_slip_list.js`) nên thay bằng
`override_whitelisted_methods`; nó xếp hàng `email_salary_slips` của module này.
"""

import frappe
from frappe import _, msgprint
from frappe.utils import add_days, cint, date_diff, flt, formatdate, getdate
from frappe.utils.background_jobs import enqueue
from hrms.payroll.doctype.additional_salary.additional_salary import get_additional_salaries
from hrms.payroll.doctype.salary_slip.salary_slip import (
	HALF_DAY_HOLIDAY_FRACTION,
	SalarySlip,
	generate_password_for_pdf,
	get_salary_component_data,
	verify_lwp_days_corrected,
)
from hrms.utils import get_employee_email

from miyano_hrm.miyano_payroll.probation_split import missing_assignment_hint, slip_segment


class MiyanoSalarySlip(SalarySlip):
	def get_working_days_details(self, lwp=None, for_preview=0, lwp_days_corrected=None):
		"""Thân hrms 16.60.3 chép, hai chỗ Miyano dùng `rest_days` (ngày nghỉ TUẦN) thay cho ngày nghỉ của gốc.

		v16 thêm ngày lễ nửa buổi (`half_day_holidays`, chỉ tính nửa ngày) và `lwp_days_corrected` (ngày không lương
		đã chỉnh, cộng lại vào ngày công). Giữ nguyên hai phần đó như gốc: dữ liệu production chưa có ngày lễ nửa buổi
		nên số trên phiếu không đổi so với v15."""
		payroll_settings = frappe.get_cached_value(
			"Payroll Settings",
			None,
			(
				"payroll_based_on",
				"include_holidays_in_total_working_days",
				"consider_marked_attendance_on_holidays",
				"daily_wages_fraction_for_half_day",
				"consider_unmarked_attendance_as",
			),
			as_dict=1,
		)

		consider_marked_attendance_on_holidays = (
			payroll_settings.include_holidays_in_total_working_days
			and payroll_settings.consider_marked_attendance_on_holidays
		)

		daily_wages_fraction_for_half_day = flt(payroll_settings.daily_wages_fraction_for_half_day) or 0.5

		working_days = date_diff(self.end_date, self.start_date) + 1
		if for_preview:
			self.total_working_days = working_days
			self.payment_days = working_days
			return

		holidays = self.get_holidays_for_employee(self.start_date, self.end_date)
		# holidays marked as half day are half a working day, so they are only excluded by half
		# when holidays are included in total working days, they are counted in full like any other holiday
		half_day_holidays = (
			[]
			if cint(payroll_settings.include_holidays_in_total_working_days)
			else self.get_half_day_holidays_for_employee(self.start_date, self.end_date)
		)
		full_day_holidays = [date for date in holidays if date not in half_day_holidays]
		working_days_list = [add_days(getdate(self.start_date), days=day) for day in range(0, working_days)]

		if not cint(payroll_settings.include_holidays_in_total_working_days):
			working_days_list = [i for i in working_days_list if i not in full_day_holidays]

			working_days -= len(full_day_holidays) + HALF_DAY_HOLIDAY_FRACTION * len(half_day_holidays)
			if working_days < 0:
				frappe.throw(_("There are more holidays than working days this month."))

		if not payroll_settings.payroll_based_on:
			frappe.throw(_("Please set Payroll based on in Payroll settings"))

		# Bản ghi nghỉ/vắng chỉ được bỏ qua trên ngày NGHỈ TUẦN, không phải trên ngày lễ — xem
		# `get_rest_days_for_employee`.
		rest_days = self.get_rest_days_for_employee(self.start_date, self.end_date)

		if payroll_settings.payroll_based_on == "Attendance":
			actual_lwp, absent = self.calculate_lwp_ppl_and_absent_days_based_on_attendance(
				rest_days,
				half_day_holidays,
				daily_wages_fraction_for_half_day,
				consider_marked_attendance_on_holidays,
			)
			self.absent_days = absent
		else:
			actual_lwp = self.calculate_lwp_or_ppl_based_on_leave_application(
				full_day_holidays, half_day_holidays, working_days_list, daily_wages_fraction_for_half_day
			)

		if not lwp:
			lwp = actual_lwp
		elif lwp != actual_lwp:
			frappe.msgprint(
				_("Leave Without Pay does not match with approved {} records").format(
					_(payroll_settings.payroll_based_on)
				)
			)

		self.leave_without_pay = lwp
		self.total_working_days = working_days

		payment_days = self.get_payment_days(payroll_settings.include_holidays_in_total_working_days)

		if flt(payment_days) > flt(lwp):
			self.payment_days = flt(payment_days) - flt(lwp)

			if payroll_settings.payroll_based_on == "Attendance":
				self.payment_days -= flt(absent)

			consider_unmarked_attendance_as = payroll_settings.consider_unmarked_attendance_as or "Present"

			if payroll_settings.payroll_based_on == "Attendance":
				if consider_unmarked_attendance_as == "Absent":
					unmarked_days = self.get_unmarked_days(
						payroll_settings.include_holidays_in_total_working_days,
						full_day_holidays,
						half_day_holidays,
					)
					self.absent_days += unmarked_days  # will be treated as absent
					self.payment_days -= unmarked_days
				half_absent_days = self.get_half_absent_days(
					consider_marked_attendance_on_holidays,
					rest_days,
				)
				self.absent_days += half_absent_days * daily_wages_fraction_for_half_day
				self.payment_days -= half_absent_days * daily_wages_fraction_for_half_day
		else:
			self.payment_days = 0

		if lwp_days_corrected and lwp_days_corrected > 0:
			if verify_lwp_days_corrected(self.employee, self.start_date, self.end_date, lwp_days_corrected):
				self.payment_days += lwp_days_corrected

	def get_holidays_for_employee(self, start_date, end_date):
		"""Ngày KHÔNG phải đi làm trong khoảng — ngoài lịch tuần CỘNG ngày lễ.

		Trước khi tách lịch, các dòng trong Holiday List đúng bằng tập này (ngày nghỉ cuối tuần nằm
		chung trong đó). Sau khi tách, đọc Holiday List là chỉ còn ngày lễ — mà con số này còn nuôi
		ba nhánh khác của payroll: `get_unmarked_days`, `get_half_absent_days`, và nhánh đếm vắng
		theo Attendance. Giữ nguyên ngữ nghĩa cũ ngay tại đây thì cả ba không đổi hành vi; sửa từng
		nhánh một là chắc chắn sót.

		Nhớ theo INSTANCE chứ không dùng cache redis như trước: tập này nay phụ thuộc cả lịch tuần
		của ca, mà `invalidate_cache` chỉ được gắn vào Holiday List — đổi ca sẽ để lại cache cũ và
		payroll tính theo lịch đã lỗi thời.
		"""
		from miyano_hrm.miyano_timekeeping.work_schedule import non_working_days_between

		key = (self.employee, str(start_date), str(end_date))
		memo = self.__dict__.setdefault("non_working_days_memo", {})
		if key not in memo:
			memo[key] = non_working_days_between(self.employee, start_date, end_date)
		return memo[key]

	def get_rest_days_for_employee(self, start_date, end_date):
		"""Ngày nghỉ TUẦN trong khoảng — `get_holidays_for_employee` BỎ ngày lễ.

		Đây là tập ngày mà bản ghi nghỉ/vắng được bỏ qua khi đếm ngày không lương. Ngày nghỉ tuần nằm
		ngoài công chuẩn và bảng công cũng không cộng bản ghi ở đó, nên bỏ qua là đúng. Ngày lễ thì
		KHÁC: nó nằm TRONG công chuẩn (`salary_slip_hook.set_working_days`, HR chốt 2026-08-04) và bảng
		công đọc ngày lễ có bản ghi theo mã của bản ghi đó, nên nghỉ/vắng ghi trên ngày lễ phải trừ như
		mọi ngày công khác. Bỏ qua thì thai sản cả tháng, ngày lễ mang mã TS ra bảng 0 công nhưng phiếu
		1 công (2026-12-03).
		"""
		from miyano_hrm.miyano_timekeeping.work_schedule import public_holidays_between

		public = public_holidays_between(self.employee, start_date, end_date)
		return {d for d in self.get_holidays_for_employee(start_date, end_date) if d not in public}

	def set_salary_structure_assignment(self):
		self._salary_structure_assignment = frappe.db.get_value(
			"Salary Structure Assignment",
			{
				"employee": self.employee,
				"salary_structure": self.salary_structure,
				"from_date": ("<=", self.actual_start_date),
				"docstatus": 1,
			},
			"*",
			order_by="from_date desc",
			as_dict=True,
		)

		if not self._salary_structure_assignment:
			# Miyano: tên rỗng (phiếu Payroll Entry chưa kịp fetch) từng in ra "Employee None"; và khi
			# nguyên nhân là bản phân bổ bắt đầu GIỮA kỳ thì nói luôn cách xử lý (probation_split).
			message = _(
				"Please assign a Salary Structure for Employee {0} applicable from or before {1} first"
			).format(
				frappe.bold(self.employee_name or self.employee),
				frappe.bold(formatdate(self.actual_start_date)),
			)
			hint = missing_assignment_hint(self.employee, self.actual_start_date, self.end_date)
			frappe.throw(f"{message}<br><br>{hint}" if hint else message)

	def add_additional_salary_components(self, component_type):
		additional_salaries = get_additional_salaries(
			self.employee, self.start_date, self.end_date, component_type
		)
		if slip_segment(self) == 0:
			# Miyano: tháng tách 2 phiếu (thử việc / chính thức) — khoản định kỳ là mức THÁNG, chỉ trả
			# một lần ở phiếu chính thức. ERPNext lấy khoản định kỳ theo `to_date >= end_date` nên để
			# nguyên thì cả hai phiếu đều nhận.
			additional_salaries = [d for d in additional_salaries if not d.is_recurring]

		for additional_salary in additional_salaries:
			component_data = get_salary_component_data(additional_salary.component)
			# keep a zero tax overwrite so tax is not recalculated from the slabs
			remove_if_zero_valued = (
				frappe.get_cached_value(
					"Salary Component", additional_salary.component, "remove_if_zero_valued"
				)
				and not component_data.variable_based_on_taxable_salary
			)
			# apply a zero overwrite so the structure amount is removed
			if (
				flt(additional_salary.amount) == 0
				and remove_if_zero_valued
				and not additional_salary.overwrite
			):
				continue
			self.update_component_row(
				component_data,
				additional_salary.amount,
				component_type,
				additional_salary,
				is_recurring=additional_salary.is_recurring,
				remove_if_zero_valued=remove_if_zero_valued,
			)

			# hrms v16: khoản trả theo Employee Benefit Claim hoặc component tích luỹ ghi vào Employee Benefit Ledger
			if (
				component_type == "earnings"
				and hasattr(self, "benefit_ledger_components")
				and flt(additional_salary.amount)
			):
				if (
					additional_salary.ref_doctype == "Employee Benefit Claim"
					and component_data.is_flexible_benefit
				) or component_data.accrual_component:
					# track benefit claim or accrual component payout to record in Employee Benefit Ledger
					if additional_salary.ref_doctype == "Employee Benefit Claim":
						remarks = f"Payout against Employee Benefit Claim {additional_salary.ref_docname}"
						flexible_benefit = 1
					else:
						remarks = "Accrual Component payout via Additional Salary"
						flexible_benefit = 0

					self.benefit_ledger_components.append(
						{
							"salary_component": additional_salary.component,
							"amount": additional_salary.amount,
							"is_accrual": 0,
							"transaction_type": "Payout",
							"flexible_benefit": flexible_benefit,
							"remarks": remarks,
						}
					)

	def email_salary_slip(self):
		# Miyano 2026-12-04: request chỉ chọn người nhận rồi xếp hàng — PDF render trong job nền, và
		# job chỉ được đẩy SAU commit. Trước đây PDF chiếm 80-90% thời gian Submit (0,5-2 s/phiếu, đo
		# trên miyano), còn job đẩy trước commit nên Submit lỗi/rollback vẫn có thể gửi phiếu đi.
		# Người nhận: Email ưu tiên → user → email công ty → email cá nhân (`get_employee_email`);
		# trước chỉ đọc Email ưu tiên, ô này trống khi chưa chọn "Preferred Contact Email" → không
		# tạo Email Queue nào cho cả 6/6 nhân viên thật.
		receiver = get_employee_email(self.employee)
		if not receiver:
			msgprint(_("{0}: Employee email not found, hence email not sent").format(self.employee_name))
			return

		enqueue(
			deliver_salary_slip_email,
			queue="short",
			timeout=300,
			now=frappe.in_test,
			enqueue_after_commit=True,
			salary_slip=self.name,
			receiver=receiver,
		)

	def deliver_email(self, receiver):
		"""Tạo Email Queue cho `receiver` — chạy trong job nền.

		Miyano 2026-12-04 (HR quyết): nội dung phiếu nằm NGAY trong thân email, render từ mẫu in mặc
		định — không sinh PDF, không wkhtmltopdf. Ngoại lệ: bật "Encrypt salary slips in emails" thì
		vẫn là PDF có mật khẩu và thân email KHÔNG chứa phiếu — thân email không khoá được, đưa số
		lương vào đó là phá đúng thứ HR muốn bảo vệ."""
		payroll_settings = frappe.get_single("Payroll Settings")

		subject = f"Salary Slip - from {self.start_date} to {self.end_date}"
		message = ""
		if payroll_settings.email_template:
			email_template = frappe.get_doc("Email Template", payroll_settings.email_template)
			context = self.as_dict()
			subject = frappe.render_template(email_template.subject, context)
			message = frappe.render_template(email_template.response, context)

		attachments = []
		if payroll_settings.encrypt_salary_slips_in_emails:
			password = generate_password_for_pdf(payroll_settings.password_policy, self.employee)
			if not payroll_settings.email_template:
				message = (
					_("Please see attachment")
					+ "<br>"
					+ _(
						"Note: Your salary slip is password protected, the password to unlock the PDF is of the format {0}."
					).format(payroll_settings.password_policy)
				)
			attachments = [
				frappe.attach_print(
					self.doctype,
					self.name,
					file_name=self.name,
					password=password,
					lang=self.slip_print_language(),
				)
			]
		else:
			message = (message + "<br>" if message else "") + self.slip_html_for_email()

		# 15.64: phiếu có ngày hạch toán ở tương lai thì email giữ tới ngày đó (`send_after`); huỷ / xoá phiếu
		# thì `delete_unsent_emails` của 15.64 bỏ email chưa gửi. Fork tách từ 15.51 nên chưa có.
		posting_date = getdate(self.posting_date)
		frappe.sendmail(
			sender=payroll_settings.sender_email,
			recipients=[receiver],
			message=message,
			subject=subject,
			attachments=attachments,
			reference_doctype=self.doctype,
			reference_name=self.name,
			send_after=posting_date if posting_date > getdate() else None,
		)

	def slip_html_for_email(self) -> str:
		"""Mẫu in mặc định của Salary Slip (thân + CSS riêng của mẫu), không khung trang in.

		CSS để trong `<style>`: lúc gửi Frappe chạy Premailer, chuyển thành style inline nên Gmail /
		Outlook vẫn hiện đúng bảng."""
		from frappe.translate import print_language
		from frappe.www.printview import get_rendered_template

		print_format = frappe.get_meta(self.doctype).default_print_format
		print_format = frappe.get_cached_doc("Print Format", print_format) if print_format else None

		ignore = frappe.flags.ignore_print_permissions
		frappe.flags.ignore_print_permissions = True  # như `attach_print`: job gửi thay HR
		try:
			with print_language(self.slip_print_language()):
				html = get_rendered_template(self, print_format=print_format, no_letterhead=1)
		finally:
			frappe.flags.ignore_print_permissions = ignore

		css = print_format.css if print_format else None
		return f"<style>{css}</style>{html}" if css else html

	def slip_print_language(self) -> str | None:
		"""Ngôn ngữ in của mẫu in mặc định (`default_print_language`), như màn in và email thông báo của Frappe.

		Job gửi chạy theo ngôn ngữ người bấm gửi. Chữ của mẫu in đi qua `_()`, nên không đặt ngôn ngữ thì phiếu ra
		theo ngôn ngữ của HR (đa số đặt `en`) chứ không phải tiếng Việt như màn in."""
		print_format = frappe.get_meta(self.doctype).default_print_format
		if not print_format:
			return None
		return frappe.db.get_value("Print Format", print_format, "default_print_language")


@frappe.whitelist(methods=["POST"])
def enqueue_email_salary_slips(names) -> None:
	"""enqueue bulk emailing salary slips"""
	import json

	if isinstance(names, str):
		names = json.loads(names)

	# Miyano: kiểm người nhận NGAY lúc bấm. Thiếu email thì `email_salary_slip` chỉ msgprint
	# bên trong job nền — không ai thấy, phiếu rơi im lặng (HR báo 2026-11-04: tích 10, tạo 6).
	sendable, missing = split_slips_by_receiver(names)
	if sendable:
		frappe.enqueue("miyano_hrm.overrides.salary_slip.email_salary_slips", names=sendable)
		frappe.msgprint(
			_("Queued {0} salary slip emails. See the status in {1}.").format(
				len(sendable),
				f"""<a href='{frappe.utils.get_url_to_list("Email Queue")}' target='blank'>{_("Email Queue")}</a>""",
			)
		)
	if missing:
		frappe.msgprint(
			_(
				"NOT sent: {0} slips because the employees have no email (preferred email / user / company email / personal email): {1}"
			).format(len(missing), ", ".join(missing)),
			indicator="orange",
		)


def split_slips_by_receiver(names) -> tuple[list[str], list[str]]:
	"""(phiếu gửi được, tên nhân viên không có email nào) — giữ thứ tự phiếu đã chọn.

	Cùng thứ tự ưu tiên người nhận với `SalarySlip.email_salary_slip` (`get_employee_email`)."""
	slips = {
		r.name: r
		for r in frappe.get_all(
			"Salary Slip", filters={"name": ["in", names]}, fields=["name", "employee", "employee_name"]
		)
	}
	emails = {emp: get_employee_email(emp) for emp in {s.employee for s in slips.values()}}
	sendable, missing = [], []
	for name in names:
		slip = slips.get(name)
		if not slip:
			continue
		if emails.get(slip.employee):
			sendable.append(name)
		else:
			missing.append(slip.employee_name or slip.employee)
	return sendable, missing


def deliver_salary_slip_email(salary_slip: str, receiver: str) -> None:
	"""Job nền của `SalarySlip.email_salary_slip`: render PDF + tạo Email Queue."""
	frappe.get_doc("Salary Slip", salary_slip).deliver_email(receiver)


def email_salary_slips(names) -> None:
	# Miyano: mỗi phiếu độc lập — trước đây một phiếu lỗi (PDF / email template) làm dừng cả job và
	# mọi phiếu sau nó không bao giờ được gửi. Phiếu lỗi ghi Error Log + báo người bấm gửi.
	# Đã ở trong job nền nên render PDF + tạo Email Queue tại chỗ (không xếp thêm job con) — lỗi PDF
	# vẫn được bắt ở đây và báo lại cho người bấm.
	failed = []
	for name in names:
		try:
			salary_slip = frappe.get_doc("Salary Slip", name)
			receiver = get_employee_email(salary_slip.employee)
			if not receiver:
				frappe.throw(
					_("{0}: Employee email not found, hence email not sent").format(salary_slip.employee_name)
				)
			salary_slip.deliver_email(receiver)
		except Exception:
			frappe.log_error(
				title=_("Sending salary slip email {0} failed").format(name),
				reference_doctype="Salary Slip",
				reference_name=name,
			)
			failed.append(name)
	if failed:
		frappe.publish_realtime(
			"msgprint",
			{
				"message": _("Could not send {0} salary slips (see Error Log): {1}").format(
					len(failed), ", ".join(failed)
				),
				"indicator": "red",
			},
			user=frappe.session.user,
		)

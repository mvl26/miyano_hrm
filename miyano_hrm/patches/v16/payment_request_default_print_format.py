"""Mẫu in mặc định của Expense Claim đổi sang "Giấy đề nghị thanh toán" trên site đã cài.

Spec `docs/superpowers/specs/2026-12-30-de-nghi-thanh-toan-design.md` mục 4.2. Người dùng đã tự chọn mẫu khác thì giữ."""

from miyano_hrm.miyano_hrm.hr_customizations import use_payment_request_print_format


def execute():
	use_payment_request_print_format()

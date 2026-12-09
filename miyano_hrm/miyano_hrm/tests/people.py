# Copyright (c) 2026, Miyano Việt Nam.
"""Người dùng, nhân viên và chặn commit cho test của module Miyano HRM (HĐLĐ, lịch tháng; Task 16).

Chuyển từ `miyano_erp/miyano_hr/tests/chung.py`: nhân viên thuộc công ty mặc định của site (`default_company`) thay vì
công ty viết tắt "M", và không còn phần chạy Server Script gốc (nội dung script không vào `miyano_hrm`).
"""

import frappe

from miyano_hrm.tests.isolation import _UNSET, restore_commit
from miyano_hrm.tests.vn_test_utils import default_company


def make_user(email, first_name=None, *roles):
	if not frappe.db.exists("User", email):
		user = frappe.get_doc(
			{
				"doctype": "User",
				"email": email,
				"first_name": first_name or email.split("@")[0],
				"send_welcome_email": 0,
			}
		)
		user.flags.no_welcome_mail = True
		user.insert(ignore_permissions=True)
		if roles:
			user.add_roles(*roles)
	return email


def make_person(first_name, user=None, department=None, status="Active"):
	"""Nhân viên test. Ma trận RBAC (nếu đã đồng bộ) bắt buộc người duyệt nghỉ phép / chi phí: điền Administrator."""
	meta = frappe.get_meta("Employee")
	approvers = {
		f: "Administrator"
		for f in ("leave_approver", "expense_approver")
		if (df := meta.get_field(f)) and df.reqd
	}
	doc = frappe.get_doc(
		{
			**approvers,
			"doctype": "Employee",
			"first_name": first_name,
			"company": default_company(),
			"date_of_birth": "1990-01-01",
			"date_of_joining": "2020-01-01",
			"gender": frappe.db.get_value("Gender", {}, "name"),
			"user_id": user,
			"department": department,
			"status": "Active",
		}
	).insert(ignore_permissions=True)
	if status != "Active":
		frappe.db.set_value("Employee", doc.name, "status", status)
	return doc.name


def suspend_commit_for_class(cls) -> None:
	"""Chặn COMMIT cho cả lớp test (trả lại ở cleanup của lớp).

	Lớp dựng cảnh bằng cách xoá / sửa dữ liệu có sẵn của site trong giao dịch (cho Đã nghỉ mọi nhân viên, xoá việc
	trong tháng…) để kết quả chỉ còn dữ liệu của test. Một lần commit lọt giữa chừng sẽ ghi vĩnh viễn các thay đổi đó;
	`FrappeTestCase` chỉ rollback ở cuối lớp."""
	db = frappe.local.db
	previous = db.__dict__.get("commit", _UNSET)
	db.commit = lambda *args, **kwargs: None
	cls.addClassCleanup(restore_commit, db, previous)

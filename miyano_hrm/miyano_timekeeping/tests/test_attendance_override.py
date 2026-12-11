# Copyright (c) 2026, Miyano Việt Nam.
"""Lớp `MiyanoAttendance` thay phần sửa trong lớp `Attendance` của fork `0c2e5de` (Task 7).

- Hook `override_doctype_class` trỏ đúng lớp, và Attendance dựng ra là lớp của Miyano.
- Những phương thức gốc mà lớp con dựa vào (gọi `super()` rồi nối thêm, hoặc dựa vào thứ tự chạy) được
  ghim mã băm trên `hrms` 16.60.3 (nhánh fix/loi-v16, không đổi so với v15.64.12). Nâng `hrms` làm đổi chúng thì test đỏ: đọc lại phương thức gốc và
  lớp con, đừng chỉ cập nhật mã băm.
- `reset_skipped_checkins` khi huỷ / xoá ngày công. Ở fork hai hành vi này được test qua
  `ShiftType.process_auto_attendance` trong `test_shift_type.py` (test upstream bị sửa); Task 8 viết lại test đó
  cùng lớp `MiyanoShiftType` (`test_shift_type_override.TestResetSkippedCheckinsThroughAutoAttendance`). Ở đây
  dựng thẳng lượt chấm đã bị bỏ qua.
"""

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import get_datetime, getdate
from hrms.hr.doctype.attendance.attendance import Attendance
from hrms.hr.doctype.employee_checkin.test_employee_checkin import make_checkin

from miyano_hrm import core_patches
from miyano_hrm.overrides.attendance import MiyanoAttendance
from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.vn_test_utils import test_employee

OVERRIDE = "miyano_hrm.overrides.attendance.MiyanoAttendance"

# Phương thức của `hrms` 16.60.3 (giống v15.64.12) mà lớp con dựa vào, kèm sha256 mã nguồn:
# - `validate`: lớp con gọi `super().validate()` rồi chạy ba bước sau `check_leave_record`, đúng như fork
#   chèn ba dòng vào CUỐI `validate`. Gốc thêm bước sau `check_leave_record` thì thứ tự lệch fork;
# - `check_leave_record`: cầu nối dựa vào việc nó ép `half_day_status = "Absent"` khi không có đơn nghỉ và
#   lật `status` theo đơn nghỉ đã duyệt (`restore_code_driven_half_day_status`,
#   `resync_code_after_leave_record`);
# - `on_cancel`, `after_delete`: lớp con gọi `super()` rồi `reset_skipped_checkins`;
# - `before_insert`: lớp con không sửa, ghim để thấy khi gốc thêm việc trước cầu nối.
UPSTREAM_METHODS = {
	"validate": "205f1d10bf771f94cfb7ca3015a16509fb539da0d3dbab71647e8b7a26a928c6",
	"check_leave_record": "279be82f7e3ead356e7e4348eabfc48330ffd3408fd3bb3d30f08428c323028b",
	"on_cancel": "6617daa63435dc99c05f27b1b945d1f36ac7a5c41476e84f9ce1e350f9b50e1e",
	"after_delete": "c09abe14d937bbfced991aa5406acbf4c43dd89705845e8fc9df2136739d710b",
	"before_insert": "961357d76a1ceef7ad551086a4cde84bf29c2e98ad04824727a00c32956781ec",
}

# Gốc chưa có hai phương thức này; lớp con định nghĩa mới (không cần `super()`). Gốc thêm vào thì phải
# đọc lại lớp con.
UPSTREAM_ABSENT = ("before_validate", "before_update_after_submit")


class TestAttendanceOverride(FrappeTestCase):
	def test_hook_points_at_the_miyano_class(self):
		self.assertEqual(
			frappe.get_hooks("override_doctype_class", app_name="miyano_hrm").get("Attendance"), [OVERRIDE]
		)
		self.assertEqual(frappe.get_hooks("override_doctype_class").get("Attendance"), [OVERRIDE])
		self.assertIsInstance(frappe.get_doc({"doctype": "Attendance"}), MiyanoAttendance)
		self.assertTrue(issubclass(MiyanoAttendance, Attendance))

	def test_upstream_methods_the_override_builds_on_are_unchanged(self):
		for name, sha in UPSTREAM_METHODS.items():
			self.assertEqual(core_patches.source_hash(vars(Attendance)[name]), sha, name)
		for name in UPSTREAM_ABSENT:
			self.assertNotIn(name, vars(Attendance), name)
			self.assertFalse(hasattr(super(MiyanoAttendance, MiyanoAttendance), name), name)

	def test_no_helper_name_starts_with_an_underscore(self):
		"""CLAUDE.md: phương thức Document bắt đầu bằng `_` là bẫy; helper của lớp con không dùng tên đó."""
		# chỉ xét phương thức: frappe v16 tự gắn cờ `_computed_ct_props_updated` lên lớp Document
		own = [
			n
			for n, v in vars(MiyanoAttendance).items()
			if n.startswith("_") and not n.startswith("__") and (callable(v) or isinstance(v, property))
		]
		self.assertEqual(own, [])


class TestResetSkippedCheckins(PerTestRollback, FrappeTestCase):
	"""Huỷ / xoá ngày công đang chặn chấm công tự động thì bật lại các lượt chấm đã bị bỏ qua."""

	def setUp(self):
		self.emp = test_employee("reset_skipped@codes.com")
		self.date = getdate("2099-05-06")

	def skipped_checkins(self):
		logs = []
		for hm in ("08:00:00", "12:00:00"):
			log = make_checkin(self.emp, get_datetime(f"{self.date} {hm}"))
			# đúng dấu vết `process_auto_attendance` để lại khi không tạo được ngày công
			frappe.db.set_value(
				"Employee Checkin",
				log.name,
				{"skip_auto_attendance": 1, "shift_start": get_datetime(f"{self.date} 08:00:00")},
			)
			logs.append(log.name)
		return logs

	def skip_flags(self, logs):
		return [frappe.db.get_value("Employee Checkin", log, "skip_auto_attendance") for log in logs]

	def attendance(self):
		return frappe.get_doc(
			{"doctype": "Attendance", "employee": self.emp, "attendance_date": self.date, "status": "Present"}
		).insert()

	def test_reset_skip_auto_attendance_on_cancel(self):
		att = self.attendance()
		att.submit()
		logs = self.skipped_checkins()
		self.assertEqual(self.skip_flags(logs), [1, 1])

		att.cancel()

		self.assertEqual(self.skip_flags(logs), [0, 0])

	def test_reset_skip_auto_attendance_on_delete(self):
		att = self.attendance()  # bản nháp (docstatus 0) cũng chặn chấm công tự động
		logs = self.skipped_checkins()

		att.delete()

		self.assertEqual(self.skip_flags(logs), [0, 0])

	def test_other_days_and_linked_checkins_stay_skipped(self):
		att = self.attendance()
		att.submit()
		logs = self.skipped_checkins()
		other_day = make_checkin(self.emp, get_datetime("2099-05-07 08:00:00"))
		frappe.db.set_value(
			"Employee Checkin",
			other_day.name,
			{"skip_auto_attendance": 1, "shift_start": get_datetime("2099-05-07 08:00:00")},
		)
		frappe.db.set_value("Employee Checkin", logs[1], "attendance", "HR-ATT-KHAC")

		att.cancel()

		self.assertEqual(self.skip_flags([logs[0], logs[1], other_day.name]), [0, 1, 1])

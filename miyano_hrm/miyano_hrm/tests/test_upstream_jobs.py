# Copyright (c) 2026, Miyano Việt Nam.
"""Job lịch của `hrms` 15.64 mà production chưa từng chạy và làm đổi số liệu Miyano phải bị dừng (Q-FINAL-1).

`mark_expired_shift_assignments_as_inactive` (job `daily` mới ở 15.64) đặt `Inactive` cho phân ca đã hết hạn; lịch tuần
của Miyano chỉ đọc phân ca `Active`, nên ca của tháng trước rơi khỏi mẫu số lương. Xem docstring
`miyano_hrm/miyano_hrm/upstream_jobs.py`.

Chạy bằng `bench --site miyano2 run-tests --app miyano_hrm --module miyano_hrm.miyano_hrm.tests.test_upstream_jobs`.
"""

import frappe
from frappe.core.doctype.scheduled_job_type.scheduled_job_type import sync_jobs
from frappe.tests.utils import FrappeTestCase

from miyano_hrm.tests.isolation import PerTestRollback

EXPIRY_JOB = "hrms.hr.doctype.shift_assignment.shift_assignment.mark_expired_shift_assignments_as_inactive"
STOP = "miyano_hrm.miyano_hrm.upstream_jobs.stop_upstream_jobs"


def job_rows(method):
	return frappe.get_all(
		"Scheduled Job Type", filters={"method": method}, fields=["name", "stopped", "frequency"]
	)


def due_methods():
	"""Method các job mà scheduler sẽ xếp hàng (`frappe/utils/scheduler.py::enqueue_events` chỉ lấy `stopped = 0`)."""
	return set(frappe.get_all("Scheduled Job Type", filters={"stopped": 0}, pluck="method"))


class TestStopUpstreamJobs(PerTestRollback, FrappeTestCase):
	def test_expiry_job_is_still_declared_by_hrms(self):
		# nếu `hrms` bỏ job này ở bản sau thì danh sách dừng phải xem lại
		self.assertIn(EXPIRY_JOB, frappe.get_hooks("scheduler_events", app_name="hrms").get("daily", []))

	def test_stop_is_wired_to_install_and_migrate(self):
		self.assertIn(STOP, frappe.get_hooks("after_install", app_name="miyano_hrm"))
		self.assertIn(STOP, frappe.get_hooks("after_migrate", app_name="miyano_hrm"))

	def test_stops_existing_job_and_is_idempotent(self):
		from miyano_hrm.miyano_hrm.upstream_jobs import stop_upstream_jobs

		frappe.db.set_value("Scheduled Job Type", {"method": EXPIRY_JOB}, "stopped", 0)
		self.assertIn(EXPIRY_JOB, due_methods())

		self.assertEqual(stop_upstream_jobs(), [EXPIRY_JOB])
		self.assertEqual([r.stopped for r in job_rows(EXPIRY_JOB)], [1])
		self.assertNotIn(EXPIRY_JOB, due_methods())
		# chạy lại: không đổi gì
		self.assertEqual(stop_upstream_jobs(), [])
		self.assertEqual([r.stopped for r in job_rows(EXPIRY_JOB)], [1])

	def test_sync_jobs_keeps_the_job_stopped(self):
		# `migrate` gọi `sync_jobs` ở mỗi lần chạy; nó chỉ sửa tần suất của job đã có, không đụng `stopped`
		from miyano_hrm.miyano_hrm.upstream_jobs import stop_upstream_jobs

		stop_upstream_jobs()
		sync_jobs()
		rows = job_rows(EXPIRY_JOB)
		self.assertEqual([(r.stopped, r.frequency) for r in rows], [(1, "Daily")])

	def test_creates_the_job_stopped_when_install_runs_before_sync_jobs(self):
		# `install-app` chạy `after_install` TRƯỚC `sync_jobs`: nếu job chưa có thì tạo sẵn ở trạng thái dừng, và
		# `sync_jobs` sau đó nhận đúng bản ghi đó (tìm theo `method`) chứ không tạo bản chạy được
		from miyano_hrm.miyano_hrm.upstream_jobs import stop_upstream_jobs

		for row in job_rows(EXPIRY_JOB):
			frappe.db.delete("Scheduled Job Type", {"name": row.name})
		self.assertEqual(job_rows(EXPIRY_JOB), [])

		self.assertEqual(stop_upstream_jobs(), [EXPIRY_JOB])
		self.assertEqual([(r.stopped, r.frequency) for r in job_rows(EXPIRY_JOB)], [(1, "Daily")])

		sync_jobs()
		self.assertEqual([(r.stopped, r.frequency) for r in job_rows(EXPIRY_JOB)], [(1, "Daily")])
		self.assertNotIn(EXPIRY_JOB, due_methods())

	def test_other_hrms_jobs_are_untouched(self):
		from miyano_hrm.miyano_hrm.upstream_jobs import STOPPED_UPSTREAM_JOBS, stop_upstream_jobs

		self.assertEqual(STOPPED_UPSTREAM_JOBS, (EXPIRY_JOB,))
		before = {
			r.method: r.stopped
			for r in frappe.get_all("Scheduled Job Type", fields=["method", "stopped"])
			if r.method != EXPIRY_JOB
		}
		stop_upstream_jobs()
		after = {
			r.method: r.stopped
			for r in frappe.get_all("Scheduled Job Type", fields=["method", "stopped"])
			if r.method != EXPIRY_JOB
		}
		self.assertEqual(after, before)

# Copyright (c) 2026, Miyano Việt Nam.
"""Dừng job lịch của `hrms` mà production (fork 15.51) chưa từng chạy và làm đổi số liệu Miyano (Q-FINAL-1).

Phương án (a) của Q-FINAL-1 (`docs/cho-nguoi-dung.md`), đang làm theo đề xuất: giữ hành vi production bằng cách dừng
job, không sửa logic lịch tuần của Miyano.

- `mark_expired_shift_assignments_as_inactive`: job `daily` mới ở `hrms` 15.64
  (`hrms/hr/doctype/shift_assignment/shift_assignment.py`). Mỗi ngày nó đặt `status = "Inactive"` cho mọi Shift
  Assignment đã gửi có `end_date` trước hôm qua. Lịch tuần của Miyano chỉ đọc phân ca `Active`
  (`work_schedule.shift_runs`; `work_schedule.employee_shift` qua `get_shifts_for_date` của `hrms`). Miyano phân ca
  theo tháng, nên từ ngày 2 của tháng sau, ca của tháng trước rơi khỏi mọi phép tính theo lịch và mọi thứ quay về
  `Employee.default_shift` hoặc lịch mặc định của công ty: mẫu số lương (`total_working_days`, `payment_days`), số
  ngày của đơn nghỉ, bỏ cuối tuần của Yêu cầu chấm công, lấp công người miễn chấm công, báo cáo chấm công tháng.

Cách dừng: đặt `stopped = 1` trên Scheduled Job Type. Gọi ở `after_install` và `after_migrate`; chạy lại an toàn.

- `migrate` chạy `sync_jobs` TRƯỚC `after_migrate` (`frappe/migrate.py`, `SiteMigration.post_schema_updates`), nên
  lúc hàm chạy job đã có.
- `install-app` chạy `after_install` TRƯỚC `sync_jobs` (`frappe/installer.py`, `install_app`). Job của `hrms` thường đã
  có, vì cài `hrms` (kể cả qua `required_apps`) tự chạy `sync_jobs`. Nếu chưa có thì hàm tạo sẵn bản ghi với
  `stopped = 1`.
- `sync_jobs` về sau giữ cờ: `insert_single_event` tìm job theo `method` và chỉ sửa `frequency`, `cron_format`
  (`frappe/core/doctype/scheduled_job_type/scheduled_job_type.py`). Scheduler chỉ xếp hàng job `stopped = 0`
  (`frappe/utils/scheduler.py`, `enqueue_events`).

HR bật lại job trên giao diện thì lần `migrate` sau dừng lại. Muốn chạy job thật (người dùng chọn phương án khác ở
Q-FINAL-1) thì bỏ method khỏi `STOPPED_UPSTREAM_JOBS`.
"""

import frappe

STOPPED_UPSTREAM_JOBS = (
	"hrms.hr.doctype.shift_assignment.shift_assignment.mark_expired_shift_assignments_as_inactive",
)


def stop_upstream_jobs() -> list[str]:
	"""Dừng các job trong `STOPPED_UPSTREAM_JOBS`. Trả method của các job vừa dừng hoặc vừa tạo ở trạng thái dừng."""
	changed = []
	for method in STOPPED_UPSTREAM_JOBS:
		name = frappe.db.get_value("Scheduled Job Type", {"method": method}, "name")
		if name:
			if not frappe.db.get_value("Scheduled Job Type", name, "stopped"):
				frappe.db.set_value("Scheduled Job Type", name, "stopped", 1)
				changed.append(method)
			continue

		frequency = hrms_job_frequency(method)
		if not frequency:
			continue  # `hrms` không còn khai job này: không có gì để dừng
		frappe.get_doc(
			{"doctype": "Scheduled Job Type", "method": method, "frequency": frequency, "stopped": 1}
		).insert(ignore_permissions=True)
		changed.append(method)
	return changed


def hrms_job_frequency(method: str) -> str | None:
	"""Tần suất mà `sync_jobs` sẽ đặt cho `method` theo `scheduler_events` của `hrms` (không tính job cron).

	Đọc thẳng `hrms/hooks.py` (`app_name`), không qua bộ nhớ đệm hook của site: lúc `install-app` bộ đệm có thể chưa
	có `hrms`."""
	for event_type, events in (frappe.get_hooks("scheduler_events", app_name="hrms") or {}).items():
		if isinstance(events, list) and method in events:
			return event_type.replace("_", " ").title()
	return None

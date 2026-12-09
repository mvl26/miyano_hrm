# Copyright (c) 2026, Miyano Việt Nam.
"""Chụp số liệu công-lương để so "trước" và "sau" khi tách fork `hrms`.

Dùng được bằng `exec()` trên bench KHÔNG có `miyano_hrm` (bench "trước" chạy fork `hrms`):

	bench --site <site> console
	>>> exec(open("<app>/miyano_hrm/tools/hr_snapshot.py").read())
	>>> snapshot(None, "/đường/dẫn/snap.json")

Chạy được trong `bench console` (IPython tách globals khỏi locals): cuối file có `globals().update(locals())` để
các hàm thấy nhau; test `test_works_when_exec_splits_globals_and_locals` giữ điều này.

Vì vậy file này: chỉ `import frappe` bên trong hàm, không import tương đối, không import gì của
`miyano_hrm` ở mức module. Trường và DocType chỉ có sau khi tách (mã công, Bảng Công Tháng…) được
đọc nếu có trong meta; vắng thì ghi dấu vắng, không lỗi.

Trên bench có `miyano_hrm` (bench tập dượt), phần tính lại lương gọi `miyano_hrm.core_patches.apply()` trước, vì
`bench console` không qua hook `before_request`/`before_job` nên bản vá lõi chưa áp; bản vá nào không áp được thì
dừng hẳn, không chụp số liệu của mã chưa vá (`apply_core_patches`). Bench "trước" không có `miyano_hrm` thì bỏ qua.

Chỉ chạy trên site của bản sao hoặc site dev, KHÔNG BAO GIỜ trên site dữ liệu thật.
"""

import json

SITES_ALLOWED = frozenset({"miyano-before", "miyano-after", "miyano2"})

ABSENT_FIELD = "<không có trường>"
ABSENT_DOCTYPE = "<không có DocType>"

# module chứa DocType nhân sự và DocType Miyano
HR_MODULES = (
	"HR",
	"Payroll",
	"Miyano HRM",
	"Miyano Timekeeping",
	"Miyano Business Trip",
	"Miyano Payroll",
)
# DocType nhân sự nằm ngoài các module trên
HR_EXTRA_DOCTYPES = ("Employee", "Holiday List", "Holiday")

ATTENDANCE_FIELDS = (
	"status",
	"leave_type",
	"half_day_status",
	"custom_attendance_code",
	"custom_morning_code",
	"custom_afternoon_code",
	"custom_work_credit",
)

# Bảng Công Tháng (Monthly Attendance Sheet Detail) → khoá ổn định của snapshot
SHEET_FIELDS = {
	"cong": "total_paid_days",
	"phep": "annual_leave",
	"om": "sick_leave",
	"thai_san": "maternity_leave",
	"tnld": "work_accident_leave",
	"nghi_bu": "comp_off",
	"khong_luong": "unpaid_leave",
	"vang": "absent",
}

SLIP_FIELDS = (
	"employee",
	"start_date",
	"end_date",
	"payment_days",
	"absent_days",
	"leave_without_pay",
	"total_working_days",
	"gross_pay",
	"net_pay",
)

COUNT_DOCTYPES = (
	"Employee",
	"Attendance",
	"Attendance Request",
	"Leave Application",
	"Leave Allocation",
	"Shift Type",
	"Holiday List",
	"Salary Structure",
	"Salary Structure Assignment",
	"Salary Slip",
	"Business Trip",
	"Monthly Attendance Sheet",
	"Custom DocPerm",
	"Workflow",
	"Server Script",
	"Client Script",
)

PERM_FIELDS = (
	"role",
	"permlevel",
	"read",
	"write",
	"create",
	"delete",
	"submit",
	"cancel",
	"amend",
	"report",
	"export",
	"import",
	"share",
	"print",
	"email",
	"if_owner",
	"select",
)

SAVEPOINT = "hr_snapshot_salary"


def guard_site():
	"""Từ chối chạy trên site không nằm trong danh sách cho phép."""
	import frappe

	site = frappe.local.site
	if site not in SITES_ALLOWED:
		raise RuntimeError(f"hr_snapshot chỉ chạy trên {sorted(SITES_ALLOWED)}, không chạy trên '{site}'")


def month_bounds(month):
	"""`"YYYY-MM"` → (ngày đầu, ngày cuối) dạng `date`."""
	from frappe.utils import get_last_day, getdate

	first = getdate(f"{month}-01")
	return first, get_last_day(first)


def list_months(months):
	"""`None` nghĩa là mọi tháng có Attendance, tới tháng gần nhất đã đóng (trước tháng hiện tại)."""
	import frappe
	from frappe.utils import getdate, nowdate

	if months is not None:
		return sorted(months)
	current = getdate(nowdate()).strftime("%Y-%m")
	# không dùng date_format: `%` trong câu SQL không có values không được driver giải mã
	rows = frappe.db.sql("select distinct left(cast(attendance_date as char), 7) from `tabAttendance`")
	return sorted(m for (m,) in rows if m and m < current)


def exists_doctype(doctype):
	import frappe

	return bool(frappe.db.exists("DocType", doctype))


def hr_doctypes():
	"""Tên các DocType nhân sự và DocType Miyano, đã sắp xếp."""
	import frappe

	names = set(frappe.get_all("DocType", filters={"module": ["in", list(HR_MODULES)]}, pluck="name"))
	names.update(d for d in HR_EXTRA_DOCTYPES if exists_doctype(d))
	return sorted(names)


def collect_versions():
	import subprocess

	import frappe

	versions = {}
	for app in frappe.get_installed_apps():
		info = {}
		try:
			module = frappe.get_module(app)
			info["version"] = getattr(module, "__version__", None)
			path = frappe.get_app_path(app)
		except Exception as e:
			info["error"] = f"{type(e).__name__}: {e}"
			versions[app] = info
			continue
		try:
			info["commit"] = subprocess.check_output(
				["git", "-C", path, "rev-parse", "HEAD"], stderr=subprocess.DEVNULL, text=True
			).strip()
		except Exception:
			info["commit"] = None
		versions[app] = info
	return versions


def collect_counts():
	import frappe

	counts = {}
	for doctype in COUNT_DOCTYPES:
		counts[doctype] = frappe.db.count(doctype) if exists_doctype(doctype) else ABSENT_DOCTYPE
	return counts


def collect_attendance(months):
	"""`attendance[emp][date]` — chỉ các trường lương đọc, cộng trường Miyano nếu có."""
	import frappe

	meta = frappe.get_meta("Attendance")
	present = [f for f in ATTENDANCE_FIELDS if f in ("status",) or meta.has_field(f)]
	result = {}
	for month in months:
		first, last = month_bounds(month)
		rows = frappe.get_all(
			"Attendance",
			filters={"docstatus": 1, "attendance_date": ["between", [first, last]]},
			fields=["employee", "attendance_date", *present],
			order_by="employee, attendance_date",
			limit_page_length=0,
		)
		for r in rows:
			cell = {f: r.get(f) if f in present else ABSENT_FIELD for f in ATTENDANCE_FIELDS}
			result.setdefault(r.employee, {})[str(r.attendance_date)] = cell
	return result


def collect_sheet(months):
	"""`sheet[month][emp]` từ Bảng Công Tháng; DocType chưa có thì để trống."""
	import frappe

	if not exists_doctype("Monthly Attendance Sheet"):
		return {}
	meta = frappe.get_meta("Monthly Attendance Sheet Detail")
	result = {}
	for month in months:
		year, mon = month.split("-")
		sheets = frappe.get_all(
			"Monthly Attendance Sheet",
			filters={"docstatus": ["<", 2], "year": int(year), "month": str(int(mon))},
			pluck="name",
			order_by="creation, name",
		)
		for name in sheets:
			doc = frappe.get_doc("Monthly Attendance Sheet", name)
			for row in doc.get("employees") or []:
				result.setdefault(month, {})[row.employee] = {
					key: (row.get(field) if meta.has_field(field) else ABSENT_FIELD)
					for key, field in SHEET_FIELDS.items()
				}
	return result


def collect_salary_stored():
	"""Giá trị đang lưu của mọi Salary Slip có sẵn."""
	import frappe

	result = {}
	rows = frappe.get_all(
		"Salary Slip",
		fields=["name", "docstatus", *SLIP_FIELDS],
		order_by="name",
		limit_page_length=0,
	)
	for r in rows:
		slip = {k: r.get(k) for k in ("docstatus", *SLIP_FIELDS)}
		doc = frappe.get_doc("Salary Slip", r.name)
		slip["components"] = components_of(doc)
		result[r.name] = slip
	return result


def components_of(slip):
	"""`{tên thành phần: số tiền}` — thu nhập cộng khấu trừ; trùng tên thì cộng dồn."""
	from frappe.utils import flt

	out = {}
	for table in ("earnings", "deductions"):
		for row in slip.get(table) or []:
			key = f"{table}:{row.salary_component}"
			out[key] = flt(out.get(key, 0)) + flt(row.amount)
	return out


def assignments_for(month):
	"""Nhân viên có Salary Structure Assignment đã gửi, bắt đầu không sau cuối tháng, VÀ đang làm trong tháng.

	"Đang làm trong tháng" theo đúng bộ lọc nhân viên của Payroll Entry (`hrms`, `payroll_entry.get_filtered_employees`),
	tức người mà một lượt lập lương của tháng sẽ lập phiếu: trạng thái khác `Inactive`; `date_of_joining` trống hoặc
	không sau cuối tháng; `relieving_date` trống hoặc không trước đầu tháng. Người đã nghỉ trước tháng, vào làm sau
	tháng hay bị tạm ngưng thì `hrms` từ chối lập phiếu; tính lại cho họ chỉ ra dòng lỗi vô nghĩa ở cả "trước" lẫn
	"sau"."""
	import frappe
	from frappe.utils import getdate

	first, last = month_bounds(month)
	rows = frappe.get_all(
		"Salary Structure Assignment",
		filters={"docstatus": 1, "from_date": ["<=", last]},
		fields=["employee", "company"],
		order_by="employee",
		limit_page_length=0,
	)
	employees = {
		e.name: e
		for e in frappe.get_all(
			"Employee",
			filters={"name": ["in", sorted({r.employee for r in rows}) or [""]]},
			fields=["name", "status", "date_of_joining", "relieving_date"],
			limit_page_length=0,
		)
	}

	def active_in_month(employee):
		e = employees.get(employee)
		return bool(
			e
			and e.status != "Inactive"
			and (not e.date_of_joining or getdate(e.date_of_joining) <= last)
			and (not e.relieving_date or getdate(e.relieving_date) >= first)
		)

	seen, result = set(), []
	for r in rows:
		if r.employee not in seen and active_in_month(r.employee):
			seen.add(r.employee)
			result.append(r)
	return result


def recompute_slip(employee, month):
	"""Tính lại lương bằng Salary Slip nháp mới; savepoint rồi rollback, không để lại gì.

	- `check_existing` của Salary Slip chặn tạo phiếu trùng kỳ; ở đây phiếu chỉ sống trong savepoint
	nên chặn đó được tắt tạm (không đụng phiếu có sẵn). Vá cả lớp controller thật đang dùng (có thể
	là lớp con của `override_doctype_class`) lẫn lớp gốc của `hrms`. Mọi hook chặn khác vẫn chạy
	thật: lỗi của chúng được ghi lại thành `{"error": ...}`.
	- `frappe.db.commit` bị chặn trong lúc tính: một COMMIT sẽ huỷ savepoint và để lại phiếu. Số lần
	hook gọi commit được ghi ở khoá `commit_blocked`.
	- Callback `before_commit`/`after_commit` mà hook thêm vào bị bỏ đi, để tác dụng phụ của phiếu
	nháp không chạy ở lần commit sau.
	"""
	import contextlib
	from unittest import mock

	import frappe
	from frappe.model.document import get_controller
	from frappe.utils import flt

	first, last = month_bounds(month)
	company = frappe.db.get_value("Employee", employee, "company")
	db = frappe.db
	blocked = []
	queues = [q for q in (db.before_commit, db.after_commit)]
	sizes = [len(q._functions) for q in queues]
	frappe.db.savepoint(SAVEPOINT)
	try:
		from hrms.payroll.doctype.salary_slip.salary_slip import SalarySlip

		with contextlib.ExitStack() as stack:
			for cls in {SalarySlip, get_controller("Salary Slip")}:
				stack.enter_context(mock.patch.object(cls, "check_existing", lambda self: None))
			stack.enter_context(mock.patch.object(db, "commit", lambda *a, **k: blocked.append(1)))
			slip = frappe.new_doc("Salary Slip")
			slip.employee = employee
			slip.company = company
			slip.start_date = first
			slip.end_date = last
			slip.posting_date = last
			slip.insert(ignore_permissions=True)
		out = {
			"payment_days": flt(slip.payment_days),
			"absent_days": flt(slip.absent_days),
			"leave_without_pay": flt(slip.leave_without_pay),
			"total_working_days": flt(slip.total_working_days),
			"gross_pay": flt(slip.gross_pay),
			"net_pay": flt(slip.net_pay),
			"components": components_of(slip),
		}
	except Exception as e:
		out = {"error": f"{type(e).__name__}: {e}"}
	finally:
		for queue, size in zip(queues, sizes, strict=True):
			while len(queue._functions) > size:
				queue._functions.pop()
		try:
			frappe.db.rollback(save_point=SAVEPOINT)
		except Exception:
			# savepoint mất (commit lọt qua đường khác): lùi về rollback cả giao dịch
			frappe.db.rollback()
	if blocked:
		out["commit_blocked"] = len(blocked)
	return out


def apply_core_patches():
	"""Áp bản vá lõi của `miyano_hrm` nếu bench có app đó; bản vá nào không áp được thì raise.

	Bench "trước" (fork `hrms`, không có `miyano_hrm`, hoặc `miyano_hrm` giai đoạn 1 chưa có `core_patches`) thì không
	làm gì: ở đó hành vi Miyano nằm sẵn trong fork."""
	try:
		from miyano_hrm.core_patches import FAILED, apply
	except ImportError:
		return
	apply()
	if FAILED:
		raise RuntimeError(
			f"Bản vá lõi của miyano_hrm không áp được, số liệu tính lại sẽ là của hrms gốc: {dict(FAILED)}"
		)


def collect_salary(months):
	"""`salary[month][emp]` — tính lại bằng Salary Slip nháp trong savepoint.

	Bản vá lõi của `miyano_hrm` được áp trước (`apply_core_patches`). Sau khi tính xong, số Salary Slip phải bằng lúc
	đầu; lệch nghĩa là có phiếu nháp còn sót lại (rollback hỏng hoặc commit lọt qua) nên báo lỗi, không im lặng.
	"""
	import frappe

	apply_core_patches()
	count_before = frappe.db.count("Salary Slip")
	result = {}
	for month in months:
		per_month = {}
		for a in assignments_for(month):
			per_month[a.employee] = recompute_slip(a.employee, month)
		result[month] = per_month
	frappe.clear_messages()
	count_after = frappe.db.count("Salary Slip")
	if count_after != count_before:
		raise RuntimeError(
			f"Tính lại lương để lại dấu vết: số Salary Slip {count_before} -> {count_after}. "
			"Kiểm tra hook commit trong Salary Slip trên site này."
		)
	return result


def collect_perms(doctypes):
	import frappe

	result = {}
	rows = frappe.get_all(
		"Custom DocPerm",
		filters={"parent": ["in", doctypes]},
		fields=["parent", *PERM_FIELDS],
		limit_page_length=0,
	)
	for r in rows:
		result.setdefault(r.parent, []).append({k: r.get(k) for k in PERM_FIELDS})
	for rows_of in result.values():
		rows_of.sort(key=lambda p: (str(p["role"]), p["permlevel"] or 0, json.dumps(p, sort_keys=True)))
	return result


def collect_workflows(doctypes):
	import frappe

	rows = frappe.get_all(
		"Workflow",
		filters={"document_type": ["in", doctypes]},
		fields=["name", "document_type", "is_active"],
		order_by="name",
	)
	return {r.name: {"document_type": r.document_type, "is_active": r.is_active} for r in rows}


def collect_server_scripts(doctypes):
	"""Script nhân sự theo một luật đoán, chỉ ghi tên và cờ, không ghi nội dung script.

	Luật đoán:
	- script có `reference_doctype` là DocType nhân sự (`hr_doctypes()`: DocType của 6 module nhân sự cùng Employee,
	  Holiday List, Holiday) thì lấy;
	- script không gắn DocType (API, Scheduler Event, Permission Query không có `reference_doctype`) thì lấy nếu nội dung
	  có chứa nguyên văn tên một DocType nhân sự, kể cả trong tên bảng (`tabAttendance` chứa "Attendance");
	- script gắn DocType ngoài nhân sự (ví dụ `User`) thì không lấy, dù nội dung có đụng tới dữ liệu nhân sự.

	Đây là so khớp chuỗi con nên có nhiễu theo cả hai chiều: tên ngắn như "Employee", "Holiday" kéo vào script không
	thuộc nhân sự; script viết tên DocType theo kiểu khác (biến, ghép chuỗi) bị sót. Chấp nhận được vì "trước" và "sau"
	dùng cùng một luật, trên cùng tập DocType nhân sự: lệch chỉ có thể do script đổi cờ, đổi `reference_doctype` hay
	DocType đổi module, không do luật. Không dựa vào luật này để kiểm 7 script của `CONVERTED_SCRIPTS` (ví dụ
	Employment Contract chỉ vào `hr_doctypes()` khi DocType đó mang module `HR`): Task 20 Step 4 kiểm riêng chúng.

	Script loại Scheduler Event có Scheduled Job Type đi kèm thì ghi thêm `stopped` của job đó.
	"""
	import frappe

	result = {}
	for s in frappe.get_all(
		"Server Script",
		fields=["name", "reference_doctype", "script_type", "disabled", "script"],
		order_by="name",
		limit_page_length=0,
	):
		hit = s.reference_doctype in doctypes or (
			not s.reference_doctype and any(dt in (s.script or "") for dt in doctypes)
		)
		if not hit:
			continue
		entry = {
			"reference_doctype": s.reference_doctype,
			"script_type": s.script_type,
			"disabled": s.disabled,
		}
		if frappe.get_meta("Scheduled Job Type").has_field("server_script"):
			stopped = frappe.db.get_value("Scheduled Job Type", {"server_script": s.name}, "stopped")
			if stopped is not None:
				entry["stopped"] = stopped
		result[s.name] = entry
	return result


def collect_client_scripts(doctypes):
	import frappe

	rows = frappe.get_all(
		"Client Script",
		filters={"dt": ["in", doctypes]},
		fields=["name", "dt", "view", "enabled"],
		order_by="name",
	)
	return {r.name: {"dt": r.dt, "view": r.view, "enabled": r.enabled} for r in rows}


def collect_meta(doctypes):
	import frappe

	result = {}
	for dt in doctypes:
		fields = [
			[f.fieldname or "", f.fieldtype or "", f.options if f.options is not None else ""]
			for f in frappe.get_meta(dt).fields
		]
		result[dt] = sorted(fields, key=lambda f: [str(x) for x in f])
	return result


def snapshot(months, out_path):
	"""Chụp số liệu công-lương, ghi JSON ra `out_path` và trả về dict.

	`months`: danh sách `"YYYY-MM"`; `None` = mọi tháng có Attendance tới tháng gần nhất đã đóng.
	"""
	import frappe

	guard_site()
	months = list_months(months)
	doctypes = hr_doctypes()
	data = {
		"versions": collect_versions(),
		"counts": collect_counts(),
		"attendance": collect_attendance(months),
		"sheet": collect_sheet(months),
		"salary_stored": collect_salary_stored(),
		"salary": collect_salary(months),
		"perms": collect_perms(doctypes),
		"workflows": collect_workflows(doctypes),
		"server_scripts": collect_server_scripts(doctypes),
		"client_scripts": collect_client_scripts(doctypes),
		"meta": collect_meta(doctypes),
	}
	# qua JSON một vòng cho kiểu dữ liệu giống hệt khi đọc lại từ file (ngày, Decimal → chuỗi)
	data = json.loads(json.dumps(data, default=str, ensure_ascii=False, sort_keys=True))
	with open(out_path, "w", encoding="utf-8") as f:
		json.dump(data, f, default=str, ensure_ascii=False, indent="\t", sort_keys=True)
	frappe.clear_messages()
	return data


def flatten(value, prefix=""):
	"""Dàn phẳng dict lồng nhau thành `{đường.dẫn: lá}`; danh sách và giá trị đơn là lá."""
	if isinstance(value, dict) and value:
		out = {}
		for key, child in value.items():
			out.update(flatten(child, f"{prefix}.{key}" if prefix else str(key)))
		return out
	return {prefix: value}


def is_ignored(path, ignore):
	return any(path == p or path.startswith(p + ".") for p in ignore)


_MISSING = "<thiếu>"


def compare(before, after, ignore=frozenset()):
	"""So hai snapshot, trả danh sách `{"path", "before", "after"}` cho mỗi lá khác nhau.

	`ignore`: tập tiền tố đường dẫn bỏ qua (khớp theo ranh giới dấu chấm).
	"""
	flat_before, flat_after = flatten(before), flatten(after)
	diffs = []
	for path in sorted(set(flat_before) | set(flat_after)):
		if is_ignored(path, ignore):
			continue
		b, a = flat_before.get(path, _MISSING), flat_after.get(path, _MISSING)
		if b != a:
			diffs.append({"path": path, "before": b, "after": a})
	return diffs


# `bench console` chạy `exec()` với locals khác globals (IPython nhúng trong một hàm), nên mọi hàm/hằng vừa định nghĩa
# nằm ở locals mà `__globals__` của hàm là dict kia: gọi chéo giữa các hàm sẽ `NameError`. Chép sang globals để các
# hàm thấy nhau. Khi `import` thường hai dict là một, dòng này không làm gì.
globals().update(locals())

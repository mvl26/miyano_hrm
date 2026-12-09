# Copyright (c) 2026, Miyano Việt Nam.
"""Lớp `Attendance` của Miyano: cầu nối mã công ↔ `status`/`leave_type`/`half_day_status`, số công
doanh nghiệp trả (`custom_work_credit`), bộ phân loại ngày theo giờ vào/ra của ca tách buổi.

Chuyển phần sửa TRONG lớp `Attendance` của fork `0c2e5de` (`hrms/hr/doctype/attendance/attendance.py`, Task
7) sang lớp con, gắn bằng `override_doctype_class` trong `miyano_hrm/hooks.py`. `hrms` 15.64 không đổi
phương thức nào của lớp `Attendance` so với 15.51 (gốc của fork), nên lớp con chỉ cần:
- `before_validate`: phương thức mới (gốc không có);
- `validate`, `on_cancel`, `after_delete`: gọi `super()` rồi nối đúng các dòng fork chèn vào CUỐI phương
  thức gốc. Mã băm của các phương thức gốc được ghim ở `test_attendance_override.UPSTREAM_METHODS`;
- các helper mới, giữ nguyên thân của fork. Ba helper có tên bắt đầu bằng `_` ở fork được đổi tên
  (CLAUDE.md): `_get_attendance_code` → `get_attendance_code_row`, `_apply_codes_forward` →
  `apply_codes_forward`, `_derive_attendance_code_reverse` → `derive_attendance_code_reverse`.

Hai phần của lớp fork đi cùng task sở hữu module chúng gọi:
- cờ ăn trưa (`set_lunch_flag`, `before_update_after_submit`) gọi `miyano_payroll/lunch.py`: chèn ở Task 13;
- nhánh người miễn chấm công trong `apply_vn_half_day_classifier` gọi `attendance_exempt`: đã chèn ở
  Task 8.

**Bất biến lương** (CLAUDE.md): payroll chỉ đọc `status`, `leave_type`, `half_day_status`. Cầu nối chỉ
đặt đúng những field mà người nhập gốc đặt; mã công và `custom_work_credit` là field hiển thị. Không đổi
logic ở đây khi chưa được người dùng duyệt.
"""

from datetime import datetime

import frappe
from frappe.query_builder.functions import Date
from frappe.utils import cint, flt, get_datetime, getdate
from hrms.hr.doctype.attendance.attendance import Attendance

from miyano_hrm.miyano_timekeeping.vn_day_classifier import (
	DEFAULT_FLEX_BAND_MINUTES,
	DEFAULT_LUNCH_END,
	DEFAULT_LUNCH_START,
	classify_day,
	resolve_lunch_window,
)
from miyano_hrm.miyano_timekeeping.work_credit import paid_credit

# Khi NHIỀU mã công cùng maps_to_status (leave_type trống), reverse-derive (status→mã, thuần hiển thị)
# phải chọn ĐỊNH DANH. Mã "chính" cho mỗi native status có thể trùng: Present có X (+CV cũ), Work From
# Home có CT và W (làm nhà). W chỉ được đặt tường minh bởi hook Yêu cầu chấm công nên bản ghi WFH
# không mã phải quy về CT. Các status khác phân biệt bằng leave_type nên không cần liệt kê.
CANONICAL_REVERSE_CODE = {"Present": "X", "Work From Home": "CT"}


def _pick_reverse_code(status, matches):
	"""Chọn mã reverse xác định khi nhiều mã cùng khớp một status (thuần hiển thị)."""
	if not matches:
		return None
	if len(matches) == 1:
		return matches[0]
	preferred = CANONICAL_REVERSE_CODE.get(status)
	if preferred and preferred in matches:
		return preferred
	return sorted(matches)[0]  # ổn định (deterministic) khi không có mã ưu tiên


class MiyanoAttendance(Attendance):
	def before_validate(self):
		self.apply_vn_half_day_classifier()
		self.apply_attendance_code_bridge()
		self.set_lunch_flag()
		# Ghi lại Ý ĐỊNH trước khi validate chạy. check_leave_record sẽ ép half_day_status="Absent"
		# khi không có Leave Application; restore_code_driven_half_day_status chỉ được hoàn tác ĐÚNG
		# lần ép đó, tuyệt đối không đè giá trị "Absent" do người gọi cố ý đặt (payroll đọc field này).
		self.flags.vn_half_day_status_intent = self.half_day_status
		# Mốc so sánh cho resync_code_after_leave_record: check_leave_record (chạy trong `validate`,
		# tức SAU cầu nối) có thể lật status/leave_type theo đơn nghỉ đã duyệt. Chụp lại ở đây để
		# biết chính xác nó có đổi hay không.
		self.flags.vn_status_before_leave_record = (self.status, self.leave_type)

	def before_update_after_submit(self):
		"""Sửa ô "Ăn trưa" trên ngày ĐÃ CHỐT thì cờ kết quả phải theo kịp.

		`run_before_save_methods` chỉ gọi `before_validate` cho `save`/`submit`; đường
		update-after-submit chỉ chạy đúng method này. Không móc vào đây thì HR đổi ô Ăn trưa mà
		`custom_lunch` đứng yên — lựa chọn tay không có tác dụng gì. Chấm công vận hành thực tế
		luôn ở trạng thái đã submit nên đây mới là đường đi chính, không phải ngoại lệ."""
		self.set_lunch_flag()

	def set_lunch_flag(self):
		"""Miyano: ghi cờ ăn trưa (custom_lunch) — nguồn duy nhất cho số buổi ăn trưa (report + Bảng
		Công Tháng + phiếu lương đều đếm từ cờ). Thuần dữ liệu; không đụng status/leave_type/
		half_day_status → số công không đổi, chỉ phụ cấp ăn đổi.

		Ô "Ăn trưa" (`custom_lunch_override`) do người chọn thì THẮNG: chạy lại bao nhiêu lần cũng
		không đè lên lựa chọn tay (spec §5.3)."""
		meta = frappe.get_meta("Attendance")
		if not meta.has_field("custom_lunch"):
			return  # field chưa migrate
		from miyano_hrm.miyano_payroll.lunch import lunch_flag_for_attendance

		override = self.get("custom_lunch_override") if meta.has_field("custom_lunch_override") else None
		self.custom_lunch = (
			1
			if lunch_flag_for_attendance(
				self.employee,
				self.attendance_date,
				self.status,
				self.shift,
				self.get("custom_attendance_code"),
				override,
				self.get("custom_auto_filled"),
				self.get("custom_morning_code"),
				self.get("custom_afternoon_code"),
			)
			else 0
		)

	def restore_code_driven_half_day_status(self):
		"""A half-day *leave* entered via mã công (1/2P, 1/2K, or a worked+leave split like X|P)
		has no backing Leave Application, so check_leave_record forces half_day_status="Absent".
		That is wrong here: the worked half IS present and the leave half's pay effect is already
		carried by leave_type (paid leaves aren't in payroll's LWP map; unpaid ones dock via it).
		Forcing Absent makes get_half_absent_days dock an extra 0.5 — over-deducting a paid half
		(1/2P) and double-deducting an unpaid half (1/2K). When a code drove this Half Day and set
		a leave_type, restore the worked half to Present. 1/2X (no leave_type) is left Absent so it
		still docks 0.5 exactly like a native Half Day."""
		code_driven = (
			self.get("custom_attendance_code")
			or self.get("custom_morning_code")
			or self.get("custom_afternoon_code")
		)
		if (
			code_driven
			and self.status == "Half Day"
			and self.leave_type
			and not self.leave_application
			# chỉ khi chính check_leave_record vừa lật Present -> Absent; nếu người gọi đặt "Absent"
			# ngay từ đầu (nửa ngày nghỉ KHÔNG hưởng công) thì giữ nguyên, nếu không payment_days
			# bị cộng thêm 0,5 cho mỗi ngày như vậy.
			and self.flags.get("vn_half_day_status_intent") == "Present"
		):
			self.half_day_status = "Present"

	# fallbacks for shifts that enable the split but leave a config field blank
	# (giờ nghỉ trưa: một nguồn duy nhất trong `vn_day_classifier`, xem `resolve_lunch_window`)
	VN_DEFAULT_LUNCH_START = DEFAULT_LUNCH_START
	VN_DEFAULT_LUNCH_END = DEFAULT_LUNCH_END
	VN_DEFAULT_FLEX_BAND_MINUTES = DEFAULT_FLEX_BAND_MINUTES
	VN_DEFAULT_MIN_WORK_HOURS = 8.0

	def get_split_shift_config(self):
		"""Cấu hình ca cho luật chấm công VN, hoặc None nếu ca không bật tách buổi.

		Đọc PHÒNG THỦ: 3 field giờ linh hoạt là custom field (fixtures), site chưa migrate thì
		chưa có → bỏ qua chúng và coi như tắt giờ linh hoạt, tức hành vi y hệt trước đây."""
		meta = frappe.get_meta("Shift Type")
		fields = ["start_time", "end_time", "custom_split_half_day", "custom_lunch_start", "custom_lunch_end"]
		fields.append("mark_auto_attendance_on_holidays")  # quyết định ngày nghỉ có được chấm hay không
		fields += [
			f
			for f in ("custom_flexible_shift", "custom_flex_band_minutes", "custom_min_work_hours")
			if meta.has_field(f)
		]
		cfg = frappe.db.get_value("Shift Type", self.shift, fields, as_dict=True)
		if not cfg or not cint(cfg.custom_split_half_day) or not (cfg.start_time and cfg.end_time):
			return None
		return cfg

	def falls_on_non_working_day(self) -> bool:
		"""Ngày chấm công có phải ngày KHÔNG đi làm không (ngoài lịch tuần, hoặc ngày lễ).

		Hỏi lịch tuần của ca chứ không hỏi Holiday List: sau khi tách, danh sách đó chỉ còn ngày lễ
		nên hỏi nó về thứ Bảy sẽ ra "ngày làm việc".
		"""
		from miyano_hrm.miyano_timekeeping.work_schedule import is_working_day

		return not is_working_day(self.employee, getdate(self.attendance_date))

	def apply_vn_half_day_classifier(self):
		"""Chấm mã công + giờ net từ giờ vào/ra theo luật ca trượt & đủ giờ (`vn_day_classifier`).

		Chỉ chạy khi: ca có bật `custom_split_half_day`, có đủ in/out, chưa có mã nhập tay, và ngày
		không thuộc diện nghỉ phép. Ngày nghỉ (T7/CN/lễ) thì tuỳ cờ `mark_auto_attendance_on_holidays`
		của ca: tắt → không chấm gì; bật → chấm y như ngày thường. Xem spec §4.2 và §13."""
		if not self.get("shift") or not self.get("in_time") or not self.get("out_time"):
			return
		if (
			self.get("custom_attendance_code")
			or self.get("custom_morning_code")
			or self.get("custom_afternoon_code")
		):
			return  # respect a manually entered code
		if self.get("status") == "On Leave" or self.get("leave_type"):
			# A day already attributed to a leave — full day, or a half-day leave whose other half
			# was worked — must keep that attribution. Re-deriving both halves from the clock would
			# rewrite leave_type from the leave-less "V" code and silently drop the employee's leave.
			return

		cfg = self.get_split_shift_config()
		if not cfg:
			return
		if not cint(cfg.get("mark_auto_attendance_on_holidays")) and self.falls_on_non_working_day():
			# Ngày nghỉ (T7/CN/lễ) mà ca KHÔNG bật chấm công ngày nghỉ: không tự chấm mã. Bản ghi vẫn
			# có thể sinh ra từ nhập tay / Yêu cầu chấm công; đem khung ca ngày thường ra chấm thì
			# người đi làm ngày nghỉ bị quy thành V hoặc nửa công.
			#
			# Ca CÓ bật cờ thì ngược lại: công ty chủ động tính công ngày nghỉ, nên ngày đó phải đi
			# đúng luật như ngày thường (trừ nghỉ trưa, đủ giờ mới X). Bỏ qua ở đây thì `working_hours`
			# là giờ THÔ chưa trừ trưa và chấm 10 phút cũng thành X đủ công.
			return

		band = cfg.get("custom_flex_band_minutes")
		lunch_start, lunch_end = resolve_lunch_window(cfg.custom_lunch_start, cfg.custom_lunch_end)
		# `working_hours` nhận GIỜ LÀM THỰC TẾ (không bị khung ca cắt) — làm 08:23-18:55 phải ghi
		# 9h02 chứ không phải 8h. Mã công thì quyết định theo `counted` (phần trong khung ca), nên
		# ở lại muộn vẫn không tự thành công thêm. Xem `DayResult`.
		ket_qua = classify_day(
			get_datetime(self.in_time),
			get_datetime(self.out_time),
			day=datetime.combine(getdate(self.attendance_date), datetime.min.time()),
			start_time=cfg.start_time,
			end_time=cfg.end_time,
			lunch_start=lunch_start,
			lunch_end=lunch_end,
			flexible=bool(cint(cfg.get("custom_flexible_shift"))),
			# 0 nghĩa là "tắt trượt" (khác với bỏ trống → dùng mặc định)
			band_minutes=self.VN_DEFAULT_FLEX_BAND_MINUTES if band is None else cint(band),
			min_work_hours=flt(cfg.get("custom_min_work_hours")) or self.VN_DEFAULT_MIN_WORK_HOURS,
		)
		self.working_hours = ket_qua.hours
		from miyano_hrm.miyano_timekeeping.attendance_exempt import EXEMPT_CODE, is_exempt_working_day

		if is_exempt_working_day(self.employee, self.attendance_date):
			# Người miễn chấm công: giờ vào/ra chỉ để BÁO CÁO, không bao giờ quyết định công. Bỏ
			# bước này thì giám đốc ghé một tiếng bị quy 1/2K và mất nửa ngày lương.
			self.custom_attendance_code = EXEMPT_CODE
			return
		self.custom_attendance_code = ket_qua.code

	def apply_attendance_code_bridge(self):
		"""Two-way bridge between VN attendance codes (mã công) and the native status fields
		that payroll reads (status / leave_type / half_day_status). It never touches the
		skip logic and only sets fields native entry would set, so payroll stays invariant.

		Forward (user entered code(s)): morning/afternoon (or a single day code) -> native fields
		+ custom_work_credit (số công DOANH NGHIỆP TRẢ cho ngày đó — xem `apply_codes_forward`).
		Reverse (record has a status but no code, e.g. from auto-attendance / leave): derive
		custom_attendance_code for display only, without changing native fields.
		"""
		if not frappe.get_meta("Attendance").has_field("custom_attendance_code"):
			return  # custom-field fixtures not installed yet

		self.clear_stale_work_code_on_leave()

		morning = self.get("custom_morning_code") or self.get("custom_attendance_code")
		afternoon = self.get("custom_afternoon_code") or self.get("custom_attendance_code")

		if morning or afternoon:
			self.apply_codes_forward(morning or afternoon, afternoon or morning)
		else:
			self.derive_attendance_code_reverse()

	def clear_stale_work_code_on_leave(self):
		"""Ngày do NGHỈ PHÉP dẫn dắt (có leave_application, status On Leave/Half Day) mà mã đang là mã ĐI
		LÀM (category "Công": X/CT/1/2X…) là mã CŨ sót từ lần auto-attendance chấm Present TRƯỚC khi áp đơn
		nghỉ. Giữ lại thì forward-bridge sẽ lật status về Present (mã X → Present) → mất nửa/cả ngày nghỉ.
		Bỏ mã sót để reverse suy lại đúng từ leave_type (vd nghỉ phép nửa ngày → 1/2P). Mã nghỉ / tách đúng
		(morning là mã nghỉ) được giữ nguyên."""
		if not (self.get("leave_application") and self.get("status") in ("On Leave", "Half Day")):
			return
		code = self.get("custom_morning_code") or self.get("custom_attendance_code")
		if not code:
			return
		c = self.get_attendance_code_row(code)
		if c and c.category == "Công":
			self.custom_attendance_code = None
			self.custom_morning_code = None
			self.custom_afternoon_code = None

	def resync_code_after_leave_record(self):
		"""Suy lại mã công SAU khi `check_leave_record` chốt `status`/`leave_type`.

		**Vì sao cần:** cầu nối mã công chạy ở `before_validate`, còn upstream `check_leave_record`
		chạy trong `validate` — tức SAU đó — và âm thầm lật `status` sang `On Leave`/`Half Day` +
		gán `leave_type`/`leave_application` khi ngày đó có đơn nghỉ ĐÃ DUYỆT. Mã vì thế được suy từ
		status CŨ rồi kẹt lại: auto-attendance chấm Vắng lên ngày đã có phép thì bản ghi lưu xuống
		là `status = On Leave` nhưng mã `V`. Bảng chấm công ưu tiên mã đã lưu hơn suy ngược từ status
		(`_resolve_day`) nên ngày nghỉ hiện thành VẮNG, trong khi lương (đọc `status`) tính là nghỉ.

		THUẦN HIỂN THỊ: chỉ ghi mã + `custom_work_credit`, KHÔNG đụng
		`status`/`leave_type`/`half_day_status` → lương bất biến.

		Hai ràng buộc, giống hệt bộ đồng bộ thủ công (`attendance_code_sync.expected_code`):
		- **Giữ nguyên** mã đang có nếu nó vẫn hợp lệ với status mới — nhiều mã chung một status và
		  KHÔNG thay được cho nhau (`W` làm tại nhà vs `CT` đi công tác).
		- **Không bịa** mã khi loại nghỉ chưa map tới `Attendance Code` nào.
		"""
		if not frappe.get_meta("Attendance").has_field("custom_attendance_code"):
			return  # custom-field fixtures chưa cài

		before = self.flags.get("vn_status_before_leave_record")
		if before is None or before == (self.status, self.leave_type):
			return  # check_leave_record không đổi gì → mã hiện tại vẫn suy từ đúng status

		from miyano_hrm.miyano_timekeeping.attendance_code_sync import matching_codes

		matches = matching_codes(self)
		if self.custom_attendance_code in matches:
			return  # mã đang có vẫn hợp lệ với status mới

		code = _pick_reverse_code(self.status, matches)
		if not code:
			return  # chưa map được thì GIỮ NGUYÊN mã cũ

		self.custom_attendance_code = code
		# cả ngày đã do đơn nghỉ dẫn dắt → mã nửa buổi cũ (vd V/V) là rác, phải dọn
		self.custom_morning_code = None
		self.custom_afternoon_code = None
		self.custom_work_credit = paid_credit(self.get_attendance_code_row(code))

	def get_attendance_code_row(self, name):
		"""`_get_attendance_code` của fork (đổi tên: CLAUDE.md, helper không bắt đầu bằng `_`)."""
		if not name:
			return None
		return frappe.db.get_value(
			"Attendance Code",
			name,
			["category", "work_fraction", "is_paid", "maps_to_status", "leave_type"],
			as_dict=True,
		)

	def apply_codes_forward(self, morning, afternoon):
		"""`_apply_codes_forward` của fork (đổi tên: CLAUDE.md, helper không bắt đầu bằng `_`)."""
		m = self.get_attendance_code_row(morning)
		a = self.get_attendance_code_row(afternoon)
		if not (m and a):
			return

		# Field "Công" = số công DOANH NGHIỆP TRẢ cho ngày này — khớp đúng cột "Tổng công" của bảng
		# công tháng (dùng chung `paid_credit`, không chép luật sang đây để hai nơi không lệch nhau).
		#
		# Trước đây field mang `work_fraction` — công ĐI LÀM thực tế — nên một ngày nghỉ phép năm hiện
		# "Công = 0" dù công ty trả đủ lương ngày đó, và con số 0 ấy gộp chung ba nhóm khác hẳn nhau:
		# nghỉ công ty trả (P/KH/R1/R2/NB/T), nghỉ BHXH chi trả (Ô/Cô/TS) và không ai trả (K/V).
		self.custom_work_credit = sum(paid_credit(c) * 0.5 for c in (m, a))
		# single display code only when the whole day is one code
		self.custom_attendance_code = morning if morning == afternoon else None

		if m.maps_to_status == a.maps_to_status:
			self.status = m.maps_to_status
			self.leave_type = m.leave_type if m.maps_to_status in ("On Leave", "Half Day") else None
			if m.maps_to_status == "Half Day":
				# a single Half-Day code (1/2X/1/2P/1/2K): worked half is present, the other half is
				# leave (if leave_type set) or unpaid absence (1/2X). Mirrors native Half-Day entry.
				if self.leave_type:
					# MÃ CÔNG LÀ CHUẨN (HR chốt 2026-11-03): 1/2P / 1/2K nghĩa là nửa nghỉ + nửa ĐI LÀM.
					# Một "Absent" còn sót (từ 1/2X cũ, hoặc ô để nguyên khi nhập) làm ô Công ghi 1
					# nhưng phiếu lương trừ 0,5. Nửa nghỉ + nửa vắng thật thì ghi tách (vd P/V).
					self.half_day_status = "Present"
				else:
					# 1/2X: CHỈ điền khi còn trống — check_leave_record sẽ ép Absent (trừ 0,5) như native.
					self.half_day_status = self.half_day_status or "Present"
			else:
				# non-Half-Day status: half_day_status is meaningless -> clear any stale value the
				# threshold path (auto-attendance) may have pre-set before the code reclassified it.
				self.half_day_status = None
		else:
			# one working half + one non-working half -> Half Day; the non-working half sets leave_type
			self.status = "Half Day"
			worked = ("Present", "Work From Home")
			leave_half = next(
				(h for h in (m, a) if h.maps_to_status == "On Leave"),
				m if m.maps_to_status not in worked else a,
			)
			other_half = a if leave_half is m else m
			self.leave_type = leave_half.leave_type
			# Nửa kia đi làm thì Present; nửa kia vắng (P/V, K/V) thì Absent — payroll trừ đúng nửa đó.
			# Trước đây mọi nửa nghỉ đều ra Present nên P/V được trả 1 ngày trong khi Công ghi 0,5.
			self.half_day_status = (
				"Present"
				if leave_half.maps_to_status == "On Leave" and other_half.maps_to_status in worked
				else "Absent"
			)

	def derive_attendance_code_reverse(self):
		"""`_derive_attendance_code_reverse` của fork (đổi tên: CLAUDE.md, helper không bắt đầu bằng `_`)."""
		if self.get("custom_attendance_code") or not self.status:
			return
		if (
			self.status == "Half Day"
			and self.leave_type
			and self.half_day_status == "Absent"
			# có đơn nghỉ nửa ngày đã duyệt thì nửa kia là đi làm (keep_half_leave_code_present lật lại
			# Present) → mã đúng là 1/2P, không phải tách P/V
			and not self.backed_by_half_day_leave()
		):
			# Nửa nghỉ + nửa kia VẮNG: mã 1/2P/1/2K nói nửa kia đi làm (Công 1 / 0,5) trong khi payroll
			# trừ thêm 0,5 → hiện tách nửa nghỉ / V để Công khớp đúng số ngày payroll trả.
			if self.set_leave_plus_absent_codes():
				return
		# ["is","not set"] reliably matches NULL/'' Link values (unlike ["in", ["", None]])
		filters = {"maps_to_status": self.status, "leave_type": self.leave_type or ["is", "not set"]}
		matches = frappe.get_all("Attendance Code", filters=filters, pluck="name")
		code = _pick_reverse_code(self.status, matches)
		if not code:
			return
		self.custom_attendance_code = code
		c = self.get_attendance_code_row(code)
		# cùng một luật "ai trả" như nhánh forward — xem `apply_codes_forward`
		self.custom_work_credit = paid_credit(c) if c else 0

	def set_leave_plus_absent_codes(self) -> bool:
		"""Đặt mã tách <mã nghỉ cả ngày> / V cho ngày Half Day + loại nghỉ + nửa kia Absent. Thuần
		hiển thị: không đụng status / leave_type / half_day_status. Nửa nghỉ theo buổi của đơn nghỉ
		(nếu biết), mặc định buổi sáng."""
		leave = _pick_reverse_code(
			"On Leave",
			frappe.get_all(
				"Attendance Code", {"maps_to_status": "On Leave", "leave_type": self.leave_type}, pluck="name"
			),
		)
		absent = _pick_reverse_code(
			"Absent",
			frappe.get_all(
				"Attendance Code", {"maps_to_status": "Absent", "leave_type": ["is", "not set"]}, pluck="name"
			),
		)
		if not (leave and absent):
			return False

		period = (
			frappe.db.get_value("Leave Application", self.leave_application, "custom_half_day_period")
			if self.get("leave_application")
			and frappe.get_meta("Leave Application").has_field("custom_half_day_period")
			else None
		)
		self.custom_morning_code, self.custom_afternoon_code = (
			(absent, leave) if period == "Chiều" else (leave, absent)
		)
		self.custom_work_credit = sum(
			paid_credit(self.get_attendance_code_row(c)) * 0.5 for c in (leave, absent)
		)
		return True

	def backed_by_half_day_leave(self) -> str | None:
		"""Đơn nghỉ NỬA NGÀY đã duyệt rơi đúng ngày này (kể cả khi người nhập chưa chọn đơn — chính
		check_leave_record sẽ gắn nó vào sau cầu nối)."""
		if self.status != "Half Day" or not (self.employee and self.attendance_date):
			return None
		return frappe.db.get_value(
			"Leave Application",
			{
				"employee": self.employee,
				"half_day": 1,
				"half_day_date": getdate(self.attendance_date),
				"status": "Approved",
				"docstatus": 1,
			},
			"name",
		)

	def keep_half_leave_code_present(self):
		"""Chốt chặn cuối của `validate` — nửa kia của ngày nghỉ nửa buổi là ĐI LÀM (Present) khi:

		- ngày mang MỘT mã nửa-ngày-nghỉ (1/2P, 1/2K…): mã công là chuẩn (HR 2026-11-03). Bắt cả đường
		  đặt mã SAU cầu nối (`resync_code_after_leave_record`);
		- hoặc ngày có đơn nghỉ nửa ngày đã duyệt và không ai ghi tách nửa kia (vd P/V): HR 2026-07-28 —
		  nửa nghỉ theo đơn + nửa kia = đi làm. Bắt bản ghi tạo TAY chọn "Absent" ở ô nửa kia
		  (HR-ATT-2026-04029: Công 1, phiếu lương trừ 0,5)."""
		if self.status != "Half Day" or not self.leave_type:
			return
		code = self.get_attendance_code_row(self.get("custom_attendance_code"))
		if code and code.maps_to_status == "Half Day" and code.leave_type:
			self.half_day_status = "Present"
			return
		morning, afternoon = self.get("custom_morning_code"), self.get("custom_afternoon_code")
		split_by_hand = morning and afternoon and morning != afternoon
		if not split_by_hand and self.backed_by_half_day_leave():
			self.half_day_status = "Present"

	def validate(self):
		# Gốc kết thúc bằng `check_leave_record()`; fork chèn ba bước dưới đây ngay sau nó.
		super().validate()
		# check_leave_record forces half_day_status="Absent" when no Leave Application backs the day;
		# undo that for mã-công half-day leaves (the worked half is present). Runs on every save path.
		self.restore_code_driven_half_day_status()
		# ... và nếu chính check_leave_record vừa đổi status theo đơn nghỉ, suy lại mã công cho khớp.
		self.resync_code_after_leave_record()
		self.keep_half_leave_code_present()

	def on_cancel(self):
		super().on_cancel()
		self.reset_skipped_checkins()

	def reset_skipped_checkins(self):
		"""Re-enable auto attendance for check-ins that were auto-skipped (and are still
		unlinked) for this employee & date, so the next `process_auto_attendance` run can
		reprocess them. This Attendance may have been the record that blocked them (e.g. a
		duplicate/overlapping-shift attendance), so cancelling it should un-stick them
		instead of leaving `skip_auto_attendance` set forever."""
		EmployeeCheckin = frappe.qb.DocType("Employee Checkin")
		(
			frappe.qb.update(EmployeeCheckin)
			.set(EmployeeCheckin.skip_auto_attendance, 0)
			.where(
				(EmployeeCheckin.employee == self.employee)
				& (EmployeeCheckin.skip_auto_attendance == 1)
				& (EmployeeCheckin.attendance.isnull() | (EmployeeCheckin.attendance == ""))
				& (Date(EmployeeCheckin.shift_start) == self.attendance_date)
			)
		).run()

	def after_delete(self):
		super().after_delete()
		# a deleted draft Attendance can also have been the record blocking auto attendance
		# (duplicate check uses docstatus < 2); un-stick those check-ins too
		self.reset_skipped_checkins()

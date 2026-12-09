# Copyright (c) 2026, Miyano Việt Nam.
"""Luật "công DOANH NGHIỆP TRẢ" của một mã công — nguồn duy nhất của field "Công"
(`Attendance.custom_work_credit`) và cột "Tổng công" của bảng chấm công tháng.

Chuyển nguyên từ `hrms/hr/report/monthly_attendance_report/monthly_attendance_report.py` của fork `0c2e5de`
(Task 7): `NON_PAID_LEAVE_CATEGORIES`, `is_paid_leave`, `paid_credit`. Ở fork ba thứ này nằm trong báo cáo
chấm công tháng, còn cầu nối mã công (`miyano_hrm/overrides/attendance.py`), bộ đồng bộ mã công và báo
cáo đều import từ đó. Cầu nối chuyển ở Task 7, trước báo cáo (Task 9), nên luật được đặt riêng ở đây; báo
cáo import lại từ module này để form ngày công và bảng công vẫn chỉ có MỘT luật. Thân hàm giữ nguyên.
"""

from frappe.utils import cint, flt

# Loại nghỉ CÓ LƯƠNG (đếm vào Tổng công): mọi mã is_paid=1 KHÔNG thuộc mấy loại này. "Công" chỉ tính
# phần đi làm thực (work_fraction); "Không lương"/"Vắng" không lương → không vào Tổng công.
NON_PAID_LEAVE_CATEGORIES = ("Công", "Không lương", "Vắng")


def is_paid_leave(code) -> bool:
	"""Mã nghỉ mà DOANH NGHIỆP trả lương → ngày đó tính vào Tổng công.

	Quyết định 2026-07-30: nghỉ do **BHXH chi trả** (ốm Đ.28, chăm con ốm Đ.25, thai sản Đ.39 Luật
	BHXH) KHÔNG phải công của doanh nghiệp — người lao động nhận tiền từ quỹ BHXH, công ty không trả
	lương ngày đó. Ba mã Ô/Cô/TS vì thế mang `is_paid = 0` trong fixtures và rơi khỏi Tổng công.

	Ngược lại, **tai nạn lao động vẫn tính công**: Đ.38.3 Luật ATVSLĐ bắt người sử dụng lao động trả
	đủ lương trong thời gian điều trị — "nghỉ chế độ" không đồng nghĩa "BHXH trả"."""
	return bool(code and cint(code.is_paid) and code.category not in NON_PAID_LEAVE_CATEGORIES)


def paid_credit(code) -> float:
	"""Số công DOANH NGHIỆP TRẢ cho một buổi mang mã này (0 → 1; nhân 0.5 khi cộng từng nửa).

	Phần đi làm luôn được trả (`work_fraction`); phần không đi làm chỉ được trả nếu là nghỉ CÓ
	LƯƠNG của công ty. Đây chính là luật cột "Tổng công" của bảng công, tách ra thành hàm để form
	ngày công và báo cáo không thể lệch nhau."""
	worked = flt(code.work_fraction)
	rest = 1.0 - worked
	return worked + (rest if (rest and is_paid_leave(code)) else 0.0)

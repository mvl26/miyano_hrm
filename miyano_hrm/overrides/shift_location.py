# Copyright (c) 2026, Miyano Việt Nam.
"""Lớp `Shift Location` của Miyano: điểm có bán kính chấm công được vẽ thành vòng tròn geofence.

Fork `0c2e5de` sửa `hrms/hr/utils.py::set_geolocation_from_coordinates` (hàm dùng chung cho Employee Checkin
và Shift Location) để doc có `checkin_radius > 0` ra feature `circle`. Chỉ Shift Location có trường đó, nên lớp
con này thay cho việc vá hàm dùng chung (bậc 2 thay vì bậc 3, CLAUDE.md): gọi `set_geolocation` gốc rồi vẽ
vòng tròn (`miyano_hrm.miyano_timekeeping.geofence.draw_checkin_radius`). `validate` gốc gọi
`self.set_geolocation()`, `shift_location.js` gọi `frm.call("set_geolocation")`, nên phương thức của lớp con
phải whitelisted như gốc.
"""

import frappe
from hrms.hr.doctype.shift_location.shift_location import ShiftLocation

from miyano_hrm.miyano_timekeeping.geofence import draw_checkin_radius


class MiyanoShiftLocation(ShiftLocation):
	@frappe.whitelist()
	def set_geolocation(self):
		super().set_geolocation()
		draw_checkin_radius(self)

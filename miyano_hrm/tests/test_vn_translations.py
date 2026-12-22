# Copyright (c) 2026, Miyano Việt Nam.
"""Bản dịch tiếng Việt của `miyano_hrm` (Task 17).

`miyano_hrm/translations/vi.csv` chỉ giữ dòng mà tiếng Việt khác bản `hrms/locale/vi.po` của upstream
(hoặc upstream không có). Thứ tự gộp của Frappe: app cài sau thắng, trong một app thì `.mo` thắng `.csv`.
Nên test chỉ khẳng định điều đúng với mọi thứ tự cài: chuỗi chỉ `miyano_hrm` dịch thì phải ra tiếng Việt.
Trường hợp phụ thuộc thứ tự (cùng chuỗi nguồn mà `hrms` và `miyano_hrm` dịch khác nhau) ghi ở
`docs/cho-nguoi-dung.md`, không khẳng định ở đây.
"""

import csv
import os
from collections import defaultdict

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.translate import get_translations_from_apps, get_translations_from_csv

from miyano_hrm.tests.isolation import PerTestRollback

# Nhãn VN mà nhân sự phải thấy cho DocType/Report đã đổi sang tên tiếng Anh
# (plan đổi tên tiếng Anh). Chuỗi nguồn -> bản dịch mong đợi.
VN_TIMEKEEPING_LABELS = {
	"Monthly Attendance Sheet": "Bảng Công Tháng",
	"Monthly Attendance Sheet Detail": "Chi tiết Bảng Công Tháng",
	"Monthly Attendance Report": "Bảng chấm công tháng",
	"Business Trip": "Công tác",
	"Business Trip Traveler": "Người đi công tác",
	# Đổi tên 2026-08-25: tên cũ "Bảng Lương MVL" có dấu nên `scrub(name)` ra đường dẫn không khớp
	# thư mục ASCII, báo cáo không import được.
	"MVL Salary Register": "Bảng lương MVL",
}


# Dòng trùng bản `hrms` nhưng vẫn phải có: `miyano_erp` (cài sau) dịch chuỗi chỉ HR dùng này khác bảng thuật ngữ, và
# `hr_translations.own_hr_translations` chỉ đưa lên bản dịch có trong file của `miyano_hrm` (spec mục D10).
NEEDED_OVER_LATER_APPS = {
	"Interview": "miyano_erp: Vòng phỏng vấn",
	"Interview Feedback": "miyano_erp: Phỏng vấn",
	"Leave Policy": "miyano_erp: Chính sách nghỉ",
}


def vi_csv_path():
	return os.path.join(frappe.get_app_path("miyano_hrm"), "translations", "vi.csv")


def read_vi_csv():
	with open(vi_csv_path(), encoding="utf-8") as f:
		return [row for row in csv.reader(f) if row]


def upstream_po_translations():
	"""Bản dịch vi mà `hrms` ship (`hrms/locale/vi.po`), khoá theo chuỗi nguồn không ngữ cảnh."""
	from babel.messages.pofile import read_po

	path = os.path.join(frappe.get_app_path("hrms"), "locale", "vi.po")
	with open(path, "rb") as f:
		catalog = read_po(f)
	return {m.id: m.string for m in catalog if m.id and isinstance(m.id, str) and m.string}


class TestVnTranslations(PerTestRollback, FrappeTestCase):
	def test_no_source_key_has_two_different_translations(self):
		"""frappe.translate khoá dòng 2 cột theo chuỗi nguồn, dòng sau đè dòng trước: trùng nguồn thì
		một bản dịch bị mất âm thầm."""
		by_source = defaultdict(set)
		for row in read_vi_csv():
			if len(row) == 2:
				by_source[row[0]].add(row[1])

		conflicting = {src: sorted(vals) for src, vals in by_source.items() if len(vals) > 1}
		self.assertEqual(conflicting, {}, f"vi.csv có chuỗi nguồn trùng bản dịch: {conflicting}")

	def test_no_bom_and_no_spreadsheet_header(self):
		"""Bản fork có BOM UTF-8 và dòng tiêu đề "Column1,Column2" của bảng tính; frappe đọc chúng thành bản dịch rác
		("\ufeffColumn1" -> "Column2")."""
		with open(vi_csv_path(), "rb") as f:
			self.assertFalse(f.read(3) == b"\xef\xbb\xbf", "vi.csv không được có BOM")
		sources = [row[0].lstrip("\ufeff") for row in read_vi_csv()]
		self.assertNotIn("Column1", sources)

	def test_every_row_is_well_formed(self):
		"""frappe ghi lỗi (và throw) nếu dòng không đủ 2 hoặc 3 cột."""
		bad = [(i, row) for i, row in enumerate(read_vi_csv(), 1) if len(row) not in (2, 3)]
		self.assertEqual(bad, [], f"dòng của vi.csv phải có 2 hoặc 3 cột: {bad}")

	def test_only_rows_that_differ_from_upstream(self):
		"""vi.csv chỉ giữ dòng khác `hrms/locale/vi.po`; dòng trùng bản upstream là thừa, trừ `NEEDED_OVER_LATER_APPS`."""
		upstream = upstream_po_translations()
		redundant = [
			row[0]
			for row in read_vi_csv()
			if len(row) == 2
			and row[0] not in NEEDED_OVER_LATER_APPS
			and upstream.get(row[0], None) is not None
			and upstream[row[0]].strip() == row[1].strip()
		]
		self.assertEqual(redundant, [], f"{len(redundant)} dòng trùng bản dịch upstream: {redundant[:5]}")

	def test_vi_backup_csv_is_dropped(self):
		self.assertFalse(
			os.path.exists(os.path.join(frappe.get_app_path("miyano_hrm"), "translations", "vi_backup.csv"))
		)

	def test_renamed_timekeeping_doctypes_keep_their_vn_labels(self):
		"""Đổi tên sang tiếng Anh phải vô hình với nhân sự: họ thấy nhãn VN trên Desk."""
		mapping = get_translations_from_csv("vi", "miyano_hrm")
		for source, expected in VN_TIMEKEEPING_LABELS.items():
			self.assertEqual(mapping.get(source), expected, f"vi.csv phải dịch {source!r} thành {expected!r}")

	def test_labels_only_miyano_hrm_translates_resolve_for_vi(self):
		"""Chuỗi chỉ `miyano_hrm` dịch thì ra tiếng Việt dù app nào cài trước/sau (không có app khác để thắng)."""
		others = [a for a in frappe.get_installed_apps() if a != "miyano_hrm"]
		other_tr = get_translations_from_apps("vi", others)
		own_only = {s: t for s, t in VN_TIMEKEEPING_LABELS.items() if s not in other_tr}
		self.assertTrue(own_only, "ít nhất một nhãn phải chỉ do miyano_hrm dịch")

		frappe.cache.delete_value("merged_translations")
		old_lang = frappe.local.lang
		frappe.local.lang = "vi"
		try:
			for source, expected in own_only.items():
				self.assertEqual(frappe._(source), expected)
		finally:
			frappe.local.lang = old_lang

	def test_tax_id_is_neutral_across_apps(self):
		"""Bản dịch miyano_hrm của "Tax ID" là trung tính, đã nằm trong vi.csv của app."""
		self.assertEqual(get_translations_from_csv("vi", "miyano_hrm").get("Tax ID"), "Mã số thuế")

	def test_miyano_hrm_wins_over_hrms_in_spec_install_order(self):
		"""Thứ tự cài của spec/production/CI: hrms trước, miyano_hrm sau, nên bản dịch của miyano_hrm thắng
		cho mọi chuỗi nó có. (Trên site dev miyano2 thứ tự cài là miyano_hrm trước hrms, nên hrms thắng:
		xem docs/cho-nguoi-dung.md.)"""
		own = get_translations_from_csv("vi", "miyano_hrm")
		merged = get_translations_from_apps("vi", ["frappe", "erpnext", "hrms", "miyano_hrm"])
		wrong = [s for s, t in own.items() if merged.get(s) != t]
		self.assertEqual(wrong, [], f"miyano_hrm phải thắng hrms khi cài sau: {wrong[:5]}")

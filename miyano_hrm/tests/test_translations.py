# Copyright (c) 2026, Miyano Việt Nam.
"""Bản dịch ba ngôn ngữ của `miyano_hrm`: chuỗi gốc tiếng Anh, bản dịch tiếng Việt và tiếng Nhật.

Spec: `docs/superpowers/specs/2026-12-21-ba-ngon-ngu-miyano-hrm-design.md`.

- `locale/main.pot` phải đúng là thứ `bench generate-pot-file --app miyano_hrm` sinh ra: bộ trích của Frappe cộng
  `babel_extractors.csv` của app (dữ liệu gieo, fixtures, mẫu in, dòng có ngữ cảnh của `vi.csv`). Thêm chuỗi mới
  không phải chép tay vào `.pot`.
- Chuỗi nào app đánh dấu cũng có tiếng Nhật (`locale/ja.po`). Chuỗi gốc tiếng Việt (dữ liệu gieo, tên mẫu in) có
  tiếng Anh (`translations/en.csv`). Chuỗi gốc tiếng Anh có tiếng Việt (`translations/vi.csv` hoặc `vi.po` của app
  nền).
- Tiếng Nhật của chuỗi `hrms` mà app không tự đánh dấu nằm ở `seed_data/core_translations_ja.csv`, nạp một lần thành
  bản ghi `Translation`: site sở hữu, người dùng sửa được, lần nạp sau không ghi đè.
"""

import csv
import io
import json
import os
import re
import unittest

import frappe
from babel.messages.extract import extract, extract_from_dir
from babel.messages.pofile import read_po
from frappe.gettext import translate as gettext
from frappe.tests.utils import FrappeTestCase
from frappe.translate import clear_cache as clear_translation_cache

from miyano_hrm import gettext_extractors
from miyano_hrm.miyano_hrm import core_translations
from miyano_hrm.tests.isolation import PerTestRollback

APP = "miyano_hrm"
# App nền mà `miyano_hrm` cần (`required_apps`): bản dịch tiếng Việt của chúng hiện cho chuỗi gốc tiếng Anh dùng chung.
BASE_APPS = ("frappe", "erpnext", "hrms")
# Chữ chỉ tiếng Việt có trong ba ngôn ngữ ở đây.
VIETNAMESE = re.compile(
	"[àáảãạăằắẳẵặâầấẩẫậđèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ]", re.IGNORECASE
)
WORD = re.compile(r"[^\W\d_]+")
HTML_TAG = re.compile(r"<[a-zA-Z/!][^>]*>")


def marked_messages() -> set[tuple[str, str | None]]:
	"""(msgid, ngữ cảnh) của mọi chuỗi app đánh dấu, tìm như `gettext.generate_pot` tìm."""
	app_path = frappe.get_pymodule_path(APP, "..")
	method_map = gettext.get_method_map(APP) + gettext.get_method_map("frappe")
	ignored = gettext._get_ignored_strings(APP)
	is_gitignored = gettext.get_is_gitignored_function_for_app(APP)

	def directory_filter(dirpath) -> bool:
		if is_gitignored(str(dirpath)):
			return False
		subdir = os.path.basename(dirpath)
		return not (subdir.startswith(".") or subdir.startswith("_"))

	found = set()
	for _file, _line, message, _comments, context in extract_from_dir(
		app_path, method_map, directory_filter=directory_filter, keywords=gettext.PYTHON_KEYWORDS
	):
		if message and (message, context) not in ignored:
			found.add((message, context))
	return found


def is_vietnamese_source(msgid: str) -> bool:
	"""Chuỗi gốc tiếng Việt: có từ tiếng Việt dài hơn 2 chữ, hoặc từ tiếng Việt chiếm từ 30% số từ trở lên. Ký hiệu công
	như `Ô` trong câu tiếng Anh ("The attendance symbol, e.g. X, P, Ô.") không làm câu thành tiếng Việt."""
	words = WORD.findall(msgid)
	viet = [word for word in words if VIETNAMESE.search(word)]
	return bool(viet) and (any(len(word) > 2 for word in viet) or len(viet) * 10 >= len(words) * 3)


def is_english_source(msgid: str) -> bool:
	return not is_vietnamese_source(msgid) and bool(re.search("[A-Za-z]{2,}", msgid))


def foreign_vietnamese(text: str, msgid: str) -> list[str]:
	"""Từ tiếng Việt trong bản dịch mà chuỗi gốc không có. Chép nguyên tên riêng hay ký hiệu công của chuỗi gốc thì
	được."""
	kept = set(WORD.findall(msgid))
	return [word for word in WORD.findall(text) if VIETNAMESE.search(word) and word not in kept]


def read_rows(path: str) -> list[list[str]]:
	with open(path, encoding="utf-8", newline="") as handle:
		return [row for row in csv.reader(handle) if row]


def csv_translations(lang: str) -> dict[tuple[str, str | None], str]:
	"""(msgid, ngữ cảnh) -> bản dịch trong `translations/<lang>.csv` của app."""
	rows = read_rows(os.path.join(frappe.get_app_path(APP), "translations", f"{lang}.csv"))
	return {
		(row[0], row[2] if len(row) == 3 and row[2] else None): row[1] for row in rows if len(row) in (2, 3)
	}


def catalog(app: str, locale: str):
	path = os.path.join(frappe.get_app_path(app), "locale", f"{locale}.po")
	if not os.path.exists(path):
		return None
	with open(path, "rb") as handle:
		return read_po(handle, locale=locale)


def lookup(translations: dict, msgid: str, context: str | None) -> str:
	"""Như `frappe._`: dòng có ngữ cảnh trước, không có thì dòng không ngữ cảnh."""
	return (context and translations.get((msgid, context))) or translations.get((msgid, None)) or ""


def po_translations(po) -> dict[tuple[str, str | None], str]:
	return {
		(entry.id, entry.context): entry.string
		for entry in po or ()
		if entry.id and isinstance(entry.id, str) and entry.string and not entry.fuzzy
	}


def core_rows() -> list[dict]:
	path = frappe.get_app_path(APP, *core_translations.CORE_TRANSLATIONS_FILE)
	with open(path, encoding="utf-8", newline="") as handle:
		return list(csv.DictReader(handle))


def hrms_plain_messages() -> set[str]:
	"""Chuỗi không ngữ cảnh, không số nhiều, không HTML của `hrms/locale/main.pot`: thứ bản ghi `Translation` dịch được."""
	with open(gettext.get_pot_path("hrms"), "rb") as handle:
		po = read_po(handle)
	return {
		entry.id
		for entry in po
		if entry.id and isinstance(entry.id, str) and not entry.context and not HTML_TAG.search(entry.id)
	}


def extracted(method, payload: str) -> set[tuple[str, str | None]]:
	"""Chạy một bộ trích của app qua babel, như `generate_pot` chạy nó."""
	return {
		(message, context)
		for _lineno, message, _comments, context in extract(
			method, io.BytesIO(payload.encode("utf-8")), keywords=gettext.PYTHON_KEYWORDS
		)
	}


class TestLocaleFiles(unittest.TestCase):
	"""File bản dịch khớp với chuỗi code đánh dấu hôm nay."""

	@classmethod
	def setUpClass(cls):
		cls.messages = marked_messages()
		cls.ja = po_translations(catalog(APP, "ja"))
		cls.vi = csv_translations("vi")
		cls.en = csv_translations("en")

	def test_the_app_marks_strings(self):
		self.assertGreater(len(self.messages), 900)

	def test_pot_is_what_generate_pot_file_makes(self):
		with open(gettext.get_pot_path(APP), "rb") as handle:
			pot = {(entry.id, entry.context) for entry in read_po(handle) if entry.id}
		self.assertEqual(
			sorted(self.messages - pot, key=str),
			[],
			"chuỗi code đánh dấu mà main.pot chưa có: chạy `bench generate-pot-file --app miyano_hrm`",
		)
		self.assertEqual(
			sorted(pot - self.messages, key=str),
			[],
			"main.pot có chuỗi không bộ trích nào sinh ra: đánh dấu nó trong code hoặc bỏ khỏi main.pot",
		)

	def test_every_marked_string_has_japanese(self):
		missing = sorted(
			(message, context)
			for message, context in self.messages
			if not lookup(self.ja, message, context)
			or foreign_vietnamese(lookup(self.ja, message, context), message)
		)
		self.assertEqual(missing, [])

	def test_japanese_catalog_has_nothing_the_compiler_drops(self):
		"""Frappe bỏ mục fuzzy khi dựng `.mo`; mục obsolete không vào `.mo`."""
		po = catalog(APP, "ja")
		self.assertEqual([entry.id for entry in po if entry.id and entry.fuzzy], [])
		self.assertEqual(list(po.obsolete), [])

	def test_every_vietnamese_source_string_has_english(self):
		missing = sorted(
			(message, context)
			for message, context in self.messages
			if is_vietnamese_source(message)
			and (
				not lookup(self.en, message, context)
				or foreign_vietnamese(lookup(self.en, message, context), message)
			)
		)
		self.assertEqual(missing, [])

	def test_every_english_source_string_has_vietnamese(self):
		upstream = set()
		for app in BASE_APPS:
			upstream |= {msgid for msgid, _context in po_translations(catalog(app, "vi"))}
		own = {msgid for msgid, _context in self.vi}
		# Chuỗi có dòng trong `en.csv` là chuỗi gốc tiếng Việt không dấu (như "Xem"), không phải tiếng Anh
		english = {msgid for msgid, _context in self.en}
		missing = sorted(
			message
			for message, _context in self.messages
			if is_english_source(message)
			and message not in english
			and message not in own
			and message not in upstream
		)
		self.assertEqual(missing, [])

	def test_translations_keep_the_placeholders(self):
		broken = []
		pairs = [("ja.po", msgid, text) for (msgid, _context), text in self.ja.items()]
		pairs += [("vi.csv", msgid, text) for (msgid, _context), text in self.vi.items()]
		pairs += [("en.csv", msgid, text) for (msgid, _context), text in self.en.items()]
		pairs += [("core ja.csv", row["source"], row["translation"]) for row in core_rows()]
		for where, msgid, text in pairs:
			if gettext._placeholder_fields(msgid) != gettext._placeholder_fields(text):
				broken.append((where, msgid, text))
		self.assertEqual(broken, [])


class TestPatchedCodeMessages(unittest.TestCase):
	def test_messages_in_patched_code_are_marked(self):
		"""Mã thay của bản vá lõi là chuỗi nguồn, bộ trích không đọc `_()` trong đó: chữ nào nó hiện phải có trong
		`PATCHED_CODE_MESSAGES`."""
		from miyano_hrm import core_patches

		shown = set()
		for patch in core_patches.PATCHES:
			for _anchor, replacement in patch.edits:
				shown |= set(re.findall(r'(?<![\w.])_\(\s*"((?:[^"\\]|\\.)*)"', replacement))
		self.assertTrue(shown)
		self.assertEqual(sorted(shown - set(core_patches.PATCHED_CODE_MESSAGES)), [])


class TestCoreJapaneseFile(unittest.TestCase):
	"""Tiếng Nhật của chuỗi `hrms`: mỗi chuỗi một dòng, chuỗi nào app tự đánh dấu thì để `ja.po` lo."""

	@classmethod
	def setUpClass(cls):
		cls.rows = core_rows()
		cls.sources = [row["source"] for row in cls.rows]
		cls.marked = {message for message, _context in marked_messages()}

	def test_each_source_has_one_row(self):
		self.assertEqual(sorted({s for s in self.sources if self.sources.count(s) > 1}), [])

	def test_every_row_is_an_hrms_string_with_japanese(self):
		hrms = hrms_plain_messages()
		self.assertEqual(sorted(s for s in self.sources if s not in hrms), [])
		bad = [
			(row["source"], row["translation"])
			for row in self.rows
			if not row["translation"].strip() or foreign_vietnamese(row["translation"], row["source"])
		]
		self.assertEqual(bad, [])

	def test_no_string_has_two_owners(self):
		"""Bản ghi `Translation` thắng file `.mo`: chuỗi có ở cả hai thì dòng của `ja.po` chết."""
		self.assertEqual(sorted(s for s in self.sources if s in self.marked), [])

	def test_every_hrms_string_has_japanese(self):
		missing = sorted(hrms_plain_messages() - self.marked - set(self.sources))
		self.assertEqual(missing, [], f"{len(missing)} chuỗi hrms chưa có tiếng Nhật")


class TestSeedExtractors(unittest.TestCase):
	"""Bộ trích của `babel_extractors.csv` lấy đúng chữ người xem thấy, không lấy code hay dữ liệu lưu."""

	def test_html_block_static_text_attributes_and_script_calls(self):
		block = {
			"name": "Khối thử",
			"html": (
				"<h3>BẢNG CÔNG</h3><style>.a { color: red }</style><script>var s = 'bỏ qua';</script>"
				'<button title="Tải lại">&laquo; Tháng trước</button><input placeholder="Ghi chú...">'
				"<p> 123 </p><textarea>không lấy</textarea>"
			),
			"script": 'el.innerHTML = __("Loading...") + __("Passed", null, "HR Workspace Block") + __(v);',
		}
		found = extracted(
			gettext_extractors.seed_workspaces, json.dumps({"workspaces": [], "custom_html_blocks": [block]})
		)
		self.assertEqual(
			found,
			{
				("BẢNG CÔNG", None),
				("Tải lại", None),
				("« Tháng trước", None),
				("Ghi chú...", None),
				("Loading...", None),
				("Passed", "HR Workspace Block"),
			},
		)

	def test_workspace_labels(self):
		workspace = {
			"doctype": "Workspace",
			"label": "Tổng quan",
			"links": [{"label": "Báo cáo", "type": "Card Break"}],
			"content": json.dumps(
				[
					{
						"type": "header",
						"data": {"text": '<span class="h4"><b>Dữ liệu &amp; Báo cáo</b></span>'},
					},
					{"type": "paragraph", "data": {"text": "Xem <b>báo cáo</b>"}},
					{"type": "shortcut", "data": {"shortcut_name": "Tạm ứng"}},
				]
			),
			"shortcuts": [{"label": "Tạm ứng", "type": "DocType", "format": "{} "}],
		}
		found = extracted(
			gettext_extractors.seed_workspaces,
			json.dumps({"workspaces": [workspace], "custom_html_blocks": []}),
		)
		# Header: Desk dịch chữ bên trong thẻ, đã escape như `frappe.utils.escape_html` (blocks/header.js); đoạn văn
		# dịch nguyên HTML; định dạng đếm không có chữ thì không lấy.
		self.assertEqual(
			found,
			{
				("Tổng quan", None),
				("Tạm ứng", None),
				("Báo cáo", None),
				("Dữ liệu &amp; Báo cáo", None),
				("Xem <b>báo cáo</b>", None),
			},
		)

	def test_customizations_fields_print_formats_and_block(self):
		data = {
			"custom_fields": {
				"Employee": [
					{"fieldname": "tax_id", "fieldtype": "Data", "label": "Tax ID", "description": "MST"}
				]
			},
			"custom_html_block": {"name": "Lịch", "html": "<b>Lịch tháng</b>", "script": ""},
			"print_format": {
				"name": "HĐLĐ Miyano",
				"doc_type": "Employment Contract",
				"html": "<p>Điều 1</p>",
			},
			"print_formats": [{"name": "Mẫu in lương", "doc_type": "Salary Slip"}],
			"property_setters": [
				{"doc_type": "Employee", "field_name": "x", "property": "label", "value": "Nhãn mới"},
				{"doc_type": "Employee", "field_name": "y", "property": "in_list_view", "value": "1"},
			],
			"list_view_settings": [{"name": "Employee", "fields": "[]"}],
		}
		found = extracted(gettext_extractors.seed_customizations, json.dumps(data))
		self.assertEqual(
			{message for message, _context in found},
			{"Tax ID", "MST", "Lịch tháng", "HĐLĐ Miyano", "Mẫu in lương", "Nhãn mới"},
		)

	def test_seed_records_names(self):
		codes = [
			{"doctype": "Attendance Code", "code": "X", "code_name": "Đi làm đủ công", "category": "Công"}
		]
		leave_types = [{"doctype": "Leave Type", "name": "Nghỉ tang", "leave_type_name": "Nghỉ tang"}]
		reports = [{"name": "khoản tạm ứng", "ref_doctype": "Employee Advance"}]
		found = set()
		for data in (codes, leave_types, reports):
			found |= extracted(gettext_extractors.seed_records, json.dumps(data))
		self.assertEqual(found, {("Đi làm đủ công", None), ("Nghỉ tang", None), ("khoản tạm ứng", None)})

	def test_context_rows_of_the_vietnamese_file(self):
		payload = 'Absent,Vắng,Monthly Attendance Sheet Detail\nTax ID,Mã số thuế\n"A, b",x,Weekday\n'
		self.assertEqual(
			extracted(gettext_extractors.translation_contexts, payload),
			{("Absent", "Monthly Attendance Sheet Detail"), ("A, b", "Weekday")},
		)

	def test_property_setter_fixture_text(self):
		data = [
			{
				"doc_type": "Attendance Request",
				"field_name": "reason",
				"property": "options",
				"value": "On Duty\n1\nRemote",
			},
			{
				"doc_type": "Shift Type",
				"field_name": "m",
				"property": "label",
				"value": "Mark on Non-Working Days",
			},
			{
				"doc_type": "Shift Type",
				"field_name": "m",
				"property": "description",
				"value": "Counts as a workday.",
			},
			{"doc_type": "Shift Type", "field_name": "m", "property": "hidden", "value": "1"},
		]
		self.assertEqual(
			{
				message
				for message, _context in extracted(gettext_extractors.property_setters, json.dumps(data))
			},
			{"On Duty", "Remote", "Mark on Non-Working Days", "Counts as a workday."},
		)

	def test_page_print_format_number_card_and_module_names(self):
		cases = [
			(
				gettext_extractors.page,
				{"doctype": "Page", "name": "attendance-review", "title": "Soát công tháng"},
			),
			(gettext_extractors.print_format, {"doctype": "Print Format", "name": "Giay Di Duong"}),
			(gettext_extractors.number_card, {"doctype": "Number Card", "label": "Employees Under Target"}),
		]
		for method, data in cases:
			self.assertEqual(
				extracted(method, json.dumps(data)),
				{(data.get("title") or data.get("label") or data["name"], None)},
			)
		self.assertEqual(
			extracted(gettext_extractors.module_names, "Miyano HRM\n\nMiyano Payroll\n"),
			{("Miyano HRM", None), ("Miyano Payroll", None)},
		)


def delete_japanese(source: str):
	frappe.db.delete("Translation", {"language": "ja", "source_text": source})


def japanese_records(source: str) -> list[str]:
	return frappe.get_all(
		"Translation", filters={"language": "ja", "source_text": source}, pluck="translated_text"
	)


class TestCoreJapaneseSeed(PerTestRollback, FrappeTestCase):
	"""Nạp tiếng Nhật của `hrms` thành bản ghi `Translation`: thêm cái còn thiếu, không đụng cái đã có."""

	# Chuỗi `hrms` mà `miyano_hrm` không tự đánh dấu, nên tiếng Nhật của nó chỉ đến từ file gieo
	SOURCE = "Gratuity"

	def setUp(self):
		self.addCleanup(setattr, frappe.local, "lang", frappe.local.lang)
		self.addCleanup(clear_translation_cache)
		delete_japanese(self.SOURCE)
		self.japanese = dict(core_translations.read_core_translations())[self.SOURCE]

	def test_seed_adds_the_missing_japanese(self):
		core_translations.seed_core_translations()
		self.assertEqual(japanese_records(self.SOURCE), [self.japanese])

	def test_japanese_reader_sees_the_seeded_label(self):
		core_translations.seed_core_translations()
		clear_translation_cache()
		frappe.local.lang = "ja"
		self.assertEqual(frappe._(self.SOURCE), self.japanese)

	def test_seed_keeps_a_record_a_person_edited(self):
		frappe.get_doc(
			{
				"doctype": "Translation",
				"language": "ja",
				"source_text": self.SOURCE,
				"translated_text": "慰労金",
			}
		).insert()
		core_translations.seed_core_translations()
		self.assertEqual(japanese_records(self.SOURCE), ["慰労金"])

	def test_second_seed_adds_nothing(self):
		core_translations.seed_core_translations()
		count = frappe.db.count("Translation", {"language": "ja"})
		core_translations.seed_core_translations()
		self.assertEqual(frappe.db.count("Translation", {"language": "ja"}), count)


class TestReaderLanguage(PerTestRollback, FrappeTestCase):
	"""Người xem nhận chữ theo ngôn ngữ của mình, từ file đã dựng như `bench build` dựng."""

	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		# Việc `bench build` làm cho app; từng locale một (pool của `compile_translations` cần main module).
		for locale in gettext.get_locales(APP):
			gettext._compile_translation(APP, locale, force=True)
		clear_translation_cache()

	def setUp(self):
		self.addCleanup(setattr, frappe.local, "lang", frappe.local.lang)

	def translate(self, lang: str, message: str, context: str | None = None) -> str:
		frappe.local.lang = lang
		return frappe._(message, context=context)

	def test_vietnamese_reader(self):
		self.assertEqual(self.translate("vi", "Monthly Attendance Sheet"), "Bảng Công Tháng")

	def test_japanese_reader(self):
		self.assertEqual(self.translate("ja", "Monthly Attendance Sheet"), "月次勤怠表")

	def test_english_reader_sees_english_for_seeded_vietnamese_text(self):
		self.assertEqual(self.translate("en", "Xem"), "View")

	def test_japanese_context_row_wins_over_the_plain_one(self):
		self.assertEqual(self.translate("ja", "Unpaid", "Monthly Attendance Report"), "無給")
		self.assertEqual(self.translate("ja", "Unpaid"), "未払い")

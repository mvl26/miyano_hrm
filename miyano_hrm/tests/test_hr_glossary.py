# Copyright (c) 2026, Miyano Việt Nam.
"""Bảng thuật ngữ HR (`docs/thuat-ngu-hr.csv`) và bản dịch của chuỗi chỉ HR dùng.

Spec `docs/superpowers/specs/2026-12-21-ba-ngon-ngu-miyano-hrm-design.md` mục D10.

- Thuật ngữ kỹ thuật, tên riêng (`giu-nguyen`) để nguyên trong cả ba ngôn ngữ.
- Thuật ngữ Frappe người dùng hay gặp (`dich`) và thuật ngữ nghiệp vụ HR (`bat-buoc`) dịch đúng một kiểu.
- Chuỗi chỉ HR dùng (có trong `main.pot` của `hrms` hay `miyano_hrm`, không có trong `main.pot` của app nào khác) hiện
  bản dịch của `miyano_hrm`, kể cả khi `miyano_erp` (cài sau) dịch nó khác. Chuỗi app khác cũng dùng thì không đụng:
  đổi nó là đổi màn hình của app đó.
"""

import csv
import glob
import json
import os
import re
import unittest

import frappe
from babel.messages.pofile import read_po
from frappe.gettext import translate as gettext
from frappe.tests.utils import FrappeTestCase
from frappe.translate import clear_cache as clear_translation_cache
from frappe.translate import get_all_translations

from miyano_hrm.miyano_hrm import core_translations, hr_translations
from miyano_hrm.tests.isolation import PerTestRollback
from miyano_hrm.tests.test_translations import another_app_translates
from miyano_hrm.tests.vn_test_utils import use_reader_language

GLOSSARY_FILE = ("..", "docs", "thuat-ngu-hr.csv")
CATEGORIES = ("giu-nguyen", "dich", "bat-buoc")
HR_APPS = ("hrms", "miyano_hrm")
# Chuỗi `hrms` chỉ có tiếng Nhật trong file gieo; giả như app khác cũng hiện và dịch nó
YIELDED = "Gratuity"
CJK = "\u3040-\u30ff\u3400-\u9fff"
SPACE_BETWEEN_SCRIPTS = re.compile(rf"[A-Za-z0-9] [{CJK}]|[{CJK}] [A-Za-z0-9]")


def glossary() -> list[dict]:
	# `frappe.get_app_path` đổi "-" thành "_" trong từng phần đường dẫn
	with open(
		os.path.join(frappe.get_app_path("miyano_hrm"), *GLOSSARY_FILE), encoding="utf-8", newline=""
	) as handle:
		return list(csv.DictReader(handle))


def hr_names() -> dict[str, bool]:
	"""Tên DocType, Report, Page của `hrms` và `miyano_hrm` -> có phải bảng con không."""
	names = {}
	for app in HR_APPS:
		for kind in ("doctype", "report", "page"):
			for path in glob.glob(os.path.join(frappe.get_app_path(app), "*", kind, "*", "*.json")):
				if os.path.basename(path)[:-5] != os.path.basename(os.path.dirname(path)):
					continue
				with open(path, encoding="utf-8") as handle:
					doc = json.load(handle)
				if doc.get("doctype") not in ("DocType", "Report", "Page"):
					continue
				name = (doc.get("title") if kind == "page" else None) or doc.get("name")
				if name:
					names[name] = bool(doc.get("istable"))
	return names


def pot_messages(app: str) -> set[tuple[str, str | None]]:
	with open(gettext.get_pot_path(app), "rb") as handle:
		return {
			(entry.id, entry.context) for entry in read_po(handle) if entry.id and isinstance(entry.id, str)
		}


def singular(word: str) -> str:
	return word[:-1] if word.endswith("s") else word


def glossary_terms_in(name: str, rows: list[dict]) -> list[dict]:
	"""Thuật ngữ của bảng có trong `name`, cụm dài khớp trước, không chồng nhau ("Employee Checkin" là một thuật
	ngữ, không phải "Employee" cộng "Checkin")."""
	words = [singular(word) for word in name.split()]
	taken = [False] * len(words)
	found = []
	for row in sorted(rows, key=lambda row: -len(row["term"].split())):
		term = [singular(word) for word in row["term"].split()]
		for start in range(len(words) - len(term) + 1):
			end = start + len(term)
			if words[start:end] == term and not any(taken[start:end]):
				taken[start:end] = [True] * len(term)
				found.append(row)
	return found


def mentions(text: str, term: str, keep_case: bool) -> bool:
	flags = 0 if keep_case else re.IGNORECASE
	return bool(re.search(rf"\b{re.escape(term)}s?\b", text, flags))


class TestGlossaryFile(unittest.TestCase):
	"""Mỗi thuật ngữ một dòng, đủ hai bản dịch."""

	def test_every_row_is_complete(self):
		rows = glossary()
		terms = [row["term"] for row in rows]
		self.assertEqual(sorted({term for term in terms if terms.count(term) > 1}), [])
		bad = [row for row in rows if row["category"] not in CATEGORIES or not row["vi"] or not row["ja"]]
		self.assertEqual(bad, [])

	def test_kept_terms_are_the_same_in_every_language(self):
		bad = [
			row
			for row in glossary()
			if row["category"] == "giu-nguyen" and not row["vi"] == row["ja"] == row["term"]
		]
		self.assertEqual(bad, [])


class HrTranslationCase(PerTestRollback, FrappeTestCase):
	"""Đọc như người dùng đọc, sau khi `miyano_hrm` đã đưa bản dịch của mình lên trên chuỗi chỉ HR dùng."""

	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cls.glossary = glossary()
		cls.names = hr_names()
		cls.other = hr_translations.other_app_messages()
		cls.hr_messages = sorted(
			{pair for app in HR_APPS for pair in pot_messages(app) if pair[0] not in cls.other}, key=str
		)
		cls.hr_message_ids = {message for message, _context in cls.hr_messages}

	def setUp(self):
		hr_translations.own_hr_translations()
		clear_translation_cache()
		# chạy trước khi rollback về savepoint: lần đọc sau dựng lại cache từ DB đã hoàn tác
		self.addCleanup(clear_translation_cache)

	def read(self, lang: str, message: str, context: str | None = None) -> str:
		use_reader_language(self, lang)
		return frappe._(message, context=context)

	def hr_name_list(self) -> list[str]:
		"""Tên không phải bảng con của chuỗi chỉ HR dùng: bảng con ít khi hiện, tên app khác cũng dùng thì không đụng,
		tên không có trong `main.pot` (như "HR Telemetry Milestone" của `hrms`) thì không ai dịch."""
		return sorted(name for name, child in self.names.items() if not child and name in self.hr_message_ids)


class TestHrNamesFollowGlossary(HrTranslationCase):
	def test_names_use_the_glossary_terms(self):
		bad = []
		for name in self.hr_name_list():
			for row in glossary_terms_in(name, self.glossary):
				for lang in ("vi", "ja"):
					shown = self.read(lang, name)
					if row[lang].casefold() not in shown.casefold():
						bad.append((name, row["term"], lang, shown))
		self.assertEqual(bad, [])

	def test_a_name_that_is_a_glossary_term_reads_as_the_term(self):
		rows = {row["term"]: row for row in self.glossary}
		bad = [
			(name, lang, self.read(lang, name))
			for name in self.hr_name_list()
			if name in rows
			for lang in ("vi", "ja")
			if self.read(lang, name).casefold() != rows[name][lang].casefold()
		]
		self.assertEqual(bad, [])

	def test_vietnamese_names_are_written_in_sentence_case(self):
		"""Chỉ chữ đầu viết hoa, trừ từ viết tắt và tên riêng có trong bảng ("Bảng Công Tháng")."""
		proper = sorted(
			(row["vi"] for row in self.glossary if any(char.isupper() for char in row["vi"])),
			key=len,
			reverse=True,
		)
		bad = []
		for name in self.hr_name_list():
			shown = self.read("vi", name)
			rest = shown
			for value in proper:
				rest = rest.replace(value, "")
			words = rest.split()
			if shown.split()[:1] == words[:1]:
				words = words[1:]
			if [word for word in words if word[:1].isupper() and not word.isupper()]:
				bad.append((name, shown))
		self.assertEqual(bad, [])

	def test_japanese_names_have_no_space_between_scripts(self):
		bad = [
			(name, self.read("ja", name))
			for name in self.hr_name_list()
			if SPACE_BETWEEN_SCRIPTS.search(self.read("ja", name))
		]
		self.assertEqual(bad, [])


class TestHrStringsFollowGlossary(HrTranslationCase):
	"""Thuật ngữ Frappe trong mọi chuỗi chỉ HR dùng, không chỉ tên."""

	def check(self, category: str, keep_case: bool) -> list[tuple]:
		bad = []
		for row in (row for row in self.glossary if row["category"] == category):
			for message, context in self.hr_messages:
				if not mentions(message, row["term"], keep_case):
					continue
				for lang in ("vi", "ja"):
					shown = self.read(lang, message, context)
					want = row[lang]
					found = want in shown if keep_case else want.casefold() in shown.casefold()
					if not found:
						bad.append((row["term"], lang, message, shown))
		return bad

	def test_kept_terms_stay_in_english(self):
		self.assertEqual(self.check("giu-nguyen", keep_case=True), [])

	def test_frappe_terms_are_translated(self):
		self.assertEqual(self.check("dich", keep_case=False), [])


class TestOwnHrTranslations(HrTranslationCase):
	"""Bản dịch của `miyano_hrm` thắng ở chuỗi chỉ HR dùng; bản ghi người sửa và chuỗi app khác dùng thì giữ."""

	def test_every_hr_only_string_shows_the_miyano_hrm_translation(self):
		"""So trên từ điển đã ghép mà cả Desk (`__`) lẫn `frappe._` đọc. `frappe._` cắt khoảng trắng hai đầu chuỗi
		trước khi tra, `__` thì không: nhãn trường "Current Odometer value " của `hrms` chỉ khớp đúng khoá có khoảng
		trắng."""
		bad = []
		for lang in hr_translations.LANGUAGES:
			use_reader_language(self, lang)
			shown = get_all_translations(lang)
			for source, translation in hr_translations.own_translations(lang).items():
				if shown.get(source) != translation:
					bad.append((lang, source, translation, shown.get(source)))
		self.assertEqual(bad, [])

	def test_train_is_a_means_of_travel(self):
		"""Frappe dịch không theo ngữ cảnh: "Train" là phương tiện đi lại của Travel Itinerary (`mode_of_travel`). Thẻ
		đào tạo trên workspace dùng nhãn "Training" của `hrms` gốc."""
		self.assertEqual((self.read("vi", "Train"), self.read("ja", "Train")), ("Tàu", "列車"))
		self.assertEqual((self.read("vi", "Training"), self.read("ja", "Training")), ("Đào tạo", "研修"))

	def test_seller_address_is_vietnamese_in_every_view(self):
		"""`miyano_erp` để "Seller Address" bằng tiếng Anh; dòng có ngữ cảnh chỉ sửa được trên form."""
		self.assertEqual(self.read("vi", "Seller Address"), "Địa chỉ người bán")

	def test_strings_other_apps_show_are_left_alone(self):
		"""`Expense` có trong `main.pot` của app khác: bản ghi của nó không đổi."""
		before = japanese_values("Expense")
		hr_translations.own_hr_translations()
		self.assertEqual(japanese_values("Expense"), before)
		self.assertNotIn("Expense", hr_translations.own_translations("ja"))

	def test_a_record_a_person_edited_is_kept(self):
		frappe.db.delete("Translation", {"language": "ja", "source_text": "Train"})
		doc = frappe.get_doc(
			{"doctype": "Translation", "language": "ja", "source_text": "Train", "translated_text": "研修会"}
		).insert()
		doc.translated_text = "トレーニング"
		doc.save()
		hr_translations.own_hr_translations()
		self.assertEqual(japanese_values("Train"), ["トレーニング"])

	def test_a_record_a_person_added_is_kept(self):
		frappe.db.delete("Translation", {"language": "ja", "source_text": "Train"})
		frappe.get_doc(
			{
				"doctype": "Translation",
				"language": "ja",
				"source_text": "Train",
				"translated_text": "トレーニング",
			}
		).insert()
		hr_translations.own_hr_translations()
		self.assertEqual(japanese_values("Train"), ["トレーニング"])

	def test_a_seeded_record_nobody_edited_is_replaced(self):
		"""Bản ghi gieo hàng loạt (cùng mốc tạo) chưa ai sửa: thay, và vẫn là bản chưa ai sửa."""
		self.seed_records(("Train", "研修"), ("Miyano glossary test", "テスト"))
		hr_translations.own_hr_translations()
		record = frappe.get_all(
			"Translation",
			filters={"language": "ja", "source_text": "Train"},
			fields=["translated_text", "creation", "modified"],
		)
		self.assertEqual([r.translated_text for r in record], ["列車"])
		self.assertEqual(record[0].creation, record[0].modified)

	def test_a_seeded_record_hiding_another_apps_translation_is_removed(self):
		"""Chuỗi của file gieo mà app khác cũng hiện và đã dịch: bản ghi gieo còn chữ cũ, chưa ai sửa thì gỡ."""
		seeded = dict(core_translations.read_core_translations())[YIELDED]
		self.seed_records((YIELDED, seeded), ("Miyano glossary test", "テスト"))
		with another_app_translates(YIELDED, "退職手当"):
			hr_translations.own_hr_translations()
		self.assertEqual(japanese_values(YIELDED), [])

	def test_a_record_a_person_edited_is_kept_when_yielding(self):
		frappe.db.delete("Translation", {"language": "ja", "source_text": YIELDED})
		doc = frappe.get_doc(
			{"doctype": "Translation", "language": "ja", "source_text": YIELDED, "translated_text": "退職金"}
		).insert()
		doc.translated_text = "慰労金"
		doc.save()
		with another_app_translates(YIELDED, "退職手当"):
			hr_translations.own_hr_translations()
		self.assertEqual(japanese_values(YIELDED), ["慰労金"])

	def seed_records(self, *pairs: tuple[str, str]):
		"""Bản ghi tiếng Nhật như một lượt gieo hàng loạt: cùng mốc tạo, chưa ai sửa."""
		frappe.db.delete(
			"Translation", {"language": "ja", "source_text": ("in", [source for source, _text in pairs])}
		)
		now = frappe.utils.now()
		frappe.db.bulk_insert(
			"Translation",
			(
				"name",
				"creation",
				"modified",
				"owner",
				"modified_by",
				"language",
				"source_text",
				"translated_text",
			),
			[
				(
					frappe.generate_hash(length=10),
					now,
					now,
					"Administrator",
					"Administrator",
					"ja",
					source,
					text,
				)
				for source, text in pairs
			],
		)

	def test_a_second_run_changes_nothing(self):
		before = frappe.get_all(
			"Translation", fields=["name", "translated_text", "modified"], order_by="name"
		)
		hr_translations.own_hr_translations()
		self.assertEqual(
			frappe.get_all("Translation", fields=["name", "translated_text", "modified"], order_by="name"),
			before,
		)


def japanese_values(source: str) -> list[str]:
	return [
		r.translated_text
		for r in frappe.get_all(
			"Translation",
			filters={"language": "ja", "source_text": source},
			fields=["source_text", "translated_text"],
		)
		if r.source_text == source
	]


# Tiếng Nhật của chuỗi chỉ HR dùng lấy đúng chữ của `miyano_erp` (người dùng chốt 22/12/2026), trừ chỗ chữ đó trái bảng
# thuật ngữ. Chuỗi gốc -> lý do.
JAPANESE_NOT_FROM_MIYANO_ERP = {
	"HR": "miyano_erp: HR; bảng thuật ngữ: 人事",
	"KRA": "miyano_erp: 重要業績領域 (KRA); bảng thuật ngữ giữ KRA",
	"Payroll Correction": "miyano_erp: 給与訂正; bảng thuật ngữ: Payroll là 給与計算",
	"Application Web Form Route": "miyano_erp còn chữ Web Form; bảng thuật ngữ: Webフォーム",
	"Exit Questionnaire Web Form": "miyano_erp còn chữ Web Form; bảng thuật ngữ: Webフォーム",
	"Employee can be named by Employee ID if you assign one, or via Naming Series. Select your preference here.": (
		"miyano_erp còn chữ Naming Series; bảng thuật ngữ: 採番シリーズ"
	),
}


class TestJapaneseFollowsMiyanoErp(unittest.TestCase):
	"""Cùng một chuỗi, cùng chữ tiếng Nhật với `miyano_erp`. Chỉ kiểm được trên site có `miyano_erp` (CI không có)."""

	@classmethod
	def setUpClass(cls):
		if "miyano_erp" not in frappe.get_installed_apps():
			raise unittest.SkipTest("site không cài miyano_erp")
		cls.erp = {
			**hr_translations.csv_translations("miyano_erp", "ja"),
			**hr_translations.po_translations("miyano_erp", "ja"),
		}
		cls.own = hr_translations.own_translations("ja")

	def test_hr_only_japanese_is_miyano_erps(self):
		bad = [
			(source, text, self.erp[source])
			for source, text in self.own.items()
			if self.erp.get(source)
			and text != self.erp[source]
			and source not in JAPANESE_NOT_FROM_MIYANO_ERP
		]
		self.assertEqual(bad, [])

	def test_every_exception_still_differs(self):
		"""Ngoại lệ nào `miyano_erp` đã sửa cho khớp thì bỏ khỏi danh sách."""
		stale = [
			source
			for source in JAPANESE_NOT_FROM_MIYANO_ERP
			if source not in self.own or self.erp.get(source) in (None, self.own[source])
		]
		self.assertEqual(stale, [])


class TestOwnHrTranslationsRuns(unittest.TestCase):
	"""Site đã có app chạy qua patch, site mới chạy qua `after_install`; cả hai sau khi gieo tiếng Nhật của `hrms`."""

	def test_patch_runs_after_the_core_japanese_seed(self):
		with open(frappe.get_app_path("miyano_hrm", "patches.txt"), encoding="utf-8") as handle:
			lines = [line.strip() for line in handle]
		self.assertGreater(
			lines.index("miyano_hrm.patches.v16.own_hr_translations"),
			lines.index("miyano_hrm.patches.v16.seed_core_ja_translations"),
		)

	def test_site_that_ran_it_gets_the_japanese_of_miyano_erp(self):
		"""Site đã chạy `own_hr_translations` nhận tiếng Nhật theo `miyano_erp` qua patch sau đó."""
		with open(frappe.get_app_path("miyano_hrm", "patches.txt"), encoding="utf-8") as handle:
			lines = [line.strip() for line in handle]
		self.assertGreater(
			lines.index("miyano_hrm.patches.v16.japanese_follows_miyano_erp"),
			lines.index("miyano_hrm.patches.v16.own_hr_translations"),
		)

	def test_site_that_ran_it_gets_the_japanese_of_the_train(self):
		"""Bản ghi ja "Train" → 研修 đã gieo được thay qua patch đổi nhãn thẻ đào tạo, chạy sau các patch trên."""
		with open(frappe.get_app_path("miyano_hrm", "patches.txt"), encoding="utf-8") as handle:
			lines = [line.strip() for line in handle]
		self.assertGreater(
			lines.index("miyano_hrm.patches.v16.training_card_label"),
			lines.index("miyano_hrm.patches.v16.japanese_follows_miyano_erp"),
		)

	def test_new_site_runs_it_after_the_core_japanese_seed(self):
		hooks = frappe.get_hooks("after_install", app_name="miyano_hrm")
		self.assertGreater(
			hooks.index("miyano_hrm.miyano_hrm.hr_translations.own_hr_translations"),
			hooks.index("miyano_hrm.miyano_hrm.core_translations.seed_core_translations"),
		)

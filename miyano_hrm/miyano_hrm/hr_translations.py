"""Bản dịch của `miyano_hrm` thắng ở chuỗi chỉ HR dùng.

Frappe ghép bản dịch theo thứ tự cài app rồi đặt bản ghi `Translation` lên trên. `miyano_erp` cài sau `miyano_hrm`
nên dòng không ngữ cảnh của nó đè dòng của `miyano_hrm`, kể cả ở chuỗi của `hrms` mà nó dịch hộ từ trước khi tách
(ví dụ "HR" để nguyên tiếng Anh). Ở những chuỗi chỉ HR dùng, hàm ở đây ghi bản ghi `Translation` mang bản dịch của
`miyano_hrm` (spec `docs/superpowers/specs/2026-12-21-ba-ngon-ngu-miyano-hrm-design.md` mục D10).

- Chuỗi chỉ HR dùng: không có trong `main.pot` của app nào đã cài ngoài `hrms`, `miyano_hrm`. Chuỗi app khác cũng
  hiện thì không đụng, vì đổi nó là đổi màn hình của app đó.
- Bản dịch của `miyano_hrm`: dòng không ngữ cảnh của `translations/{en,vi}.csv`, `locale/ja.po` và
  `seed_data/core_translations_ja.csv`, đọc từ file nguồn (`.mo` chỉ dựng khi `bench build`).
- Chuỗi `hrms` app khác cũng hiện (có trong file gieo tiếng Nhật vì `hrms` dùng nó) mà app khác đã dịch sang tiếng
  Nhật: `miyano_hrm` nhường. Không gieo (`yielded_sources`), và gỡ bản ghi đã gieo mà chưa ai sửa nếu nó đang che bản
  dịch của app đó ("Row {0}: {1}" là thông báo của frappe ở mọi màn hình). Site không có app nào dịch chuỗi đó (như
  CI) thì vẫn gieo, để người đọc tiếng Nhật không thấy tiếng Anh.
"""

import csv
import os
import re
from collections import Counter
from functools import cache

import frappe
from babel.messages.pofile import read_po
from frappe.core.doctype.translation.translation import clear_user_translation_cache
from frappe.gettext.translate import get_pot_path
from frappe.utils import strip

from miyano_hrm.miyano_hrm.core_translations import read_core_translations

APP = "miyano_hrm"
HR_APPS = ("hrms", "miyano_hrm")
LANGUAGES = ("en", "vi", "ja")
HTML_TAG = re.compile(r"<[a-zA-Z/!][^>]*>")


@cache
def read_catalog(path: str, mtime: float) -> dict[str, str]:
	"""Dòng không ngữ cảnh, không số nhiều, không fuzzy của một file `.po`. `mtime` làm khoá cache."""
	with open(path, "rb") as handle:
		return {
			entry.id: entry.string
			for entry in read_po(handle)
			if entry.id
			and isinstance(entry.id, str)
			and not entry.context
			and isinstance(entry.string, str)
			and entry.string
			and not entry.fuzzy
		}


@cache
def read_pot(path: str, mtime: float) -> frozenset[str]:
	with open(path, "rb") as handle:
		return frozenset(entry.id for entry in read_po(handle) if entry.id and isinstance(entry.id, str))


def po_translations(app: str, lang: str) -> dict[str, str]:
	path = os.path.join(frappe.get_app_path(app), "locale", f"{lang}.po")
	return read_catalog(path, os.path.getmtime(path)) if os.path.exists(path) else {}


def csv_translations(app: str, lang: str) -> dict[str, str]:
	"""Dòng không ngữ cảnh của `translations/<lang>.csv`, chuẩn hoá như `frappe.translate` làm."""
	path = os.path.join(frappe.get_app_path(app), "translations", f"{lang}.csv")
	if not os.path.exists(path):
		return {}
	with open(path, encoding="utf-8", newline="") as handle:
		return {
			row[0].replace("\\n", "\n"): strip(row[1].replace("\\n", "\n"))
			for row in csv.reader(handle)
			if len(row) == 2 or (len(row) == 3 and not row[2])
		}


def other_app_messages() -> set[str]:
	"""msgid trong `main.pot` của mọi app đã cài ngoài `hrms`, `miyano_hrm`."""
	messages = set()
	for app in frappe.get_installed_apps():
		if app in HR_APPS:
			continue
		path = get_pot_path(app)
		if path.exists():
			messages |= read_pot(str(path), path.stat().st_mtime)
	return messages


def own_translations(lang: str) -> dict[str, str]:
	"""Bản dịch không ngữ cảnh của `miyano_hrm` cho chuỗi chỉ HR dùng (không HTML)."""
	own = dict(read_core_translations()) if lang == "ja" else {}
	own.update(csv_translations(APP, lang))
	own.update(po_translations(APP, lang))
	other = other_app_messages()
	return {
		source: text
		for source, text in own.items()
		if source and text and source not in other and not HTML_TAG.search(source)
	}


def shown_translations(lang: str) -> dict[str, str]:
	"""Bản dịch không ngữ cảnh của các app, ghép theo thứ tự cài như `frappe.translate.get_translations_from_apps`."""
	shown = {}
	for app in frappe.get_installed_apps():
		shown.update(csv_translations(app, lang))
		shown.update(po_translations(app, lang))
	return shown


def yielded_sources() -> set[str]:
	"""Chuỗi gốc của file gieo tiếng Nhật mà app khác cũng hiện và đã dịch sang tiếng Nhật."""
	other = other_app_messages()
	japanese = shown_translations("ja")
	return {source for source, _text in read_core_translations() if source in other and japanese.get(source)}


def own_hr_translations() -> None:
	"""Ghi bản ghi `Translation` cho chuỗi chỉ HR dùng mà người đọc đang thấy khác bản của `miyano_hrm`.

	- Chưa có bản ghi (không ngữ cảnh) cho chuỗi đó: thêm.
	- Bản ghi do gieo hàng loạt (cùng mốc tạo với bản ghi khác, như `erp_ai` và `miyano_hrm` gieo) mà chưa ai sửa
	  (`modified` bằng `creation`): thay chữ, giữ nguyên `modified` để lần chạy sau vẫn nhận ra nó.
	- Bản ghi người thêm hay đã sửa: giữ.
	- Bản ghi tiếng Nhật của chuỗi `miyano_hrm` nhường (`yielded_sources`) còn đúng chữ đã gieo, chưa ai sửa, và đang
	  che bản dịch của các app: gỡ.

	Bản ghi mới thêm trong một lượt cùng mốc tạo, nên lần chạy sau thay được nếu bản dịch của app đổi. Lượt nào chỉ
	thêm đúng một bản ghi thì bản ghi đó trông như người thêm và sẽ được giữ.
	"""
	records = frappe.get_all(
		"Translation",
		fields=["name", "language", "source_text", "translated_text", "context", "creation", "modified"],
	)
	batch_sizes = Counter(record.creation for record in records)

	def seeded_untouched(record) -> bool:
		return record.creation == record.modified and batch_sizes[record.creation] > 1

	plain = {(record.language, record.source_text): record for record in records if not record.context}
	now, user = frappe.utils.now(), frappe.session.user
	inserts, changed = [], set()
	for lang in LANGUAGES:
		if not frappe.db.exists("Language", lang):
			continue
		shown = shown_translations(lang)
		for source, text in own_translations(lang).items():
			record = plain.get((lang, source))
			if (record.translated_text if record else shown.get(source)) == text:
				continue
			if record is None:
				inserts.append((frappe.generate_hash(length=10), now, now, user, user, lang, source, text))
				changed.add(lang)
			elif seeded_untouched(record):
				frappe.db.set_value(
					"Translation", record.name, "translated_text", text, update_modified=False
				)
				changed.add(lang)
		if lang == "ja":
			yielded = yielded_sources()
			for source, seeded in read_core_translations():
				record = plain.get((lang, source))
				if (
					source in yielded
					and record
					and record.translated_text == seeded != shown.get(source)
					and seeded_untouched(record)
				):
					frappe.delete_doc("Translation", record.name, ignore_permissions=True, force=True)
					changed.add(lang)
	if inserts:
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
			inserts,
		)
	for lang in changed:
		clear_user_translation_cache(lang)

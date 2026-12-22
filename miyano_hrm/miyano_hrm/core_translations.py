"""Tiếng Nhật của chuỗi `hrms` gốc: gieo một lần thành bản ghi Translation mà site sở hữu.

`hrms` 16.60.3 không có `ja.po`. Chuỗi `hrms` mà `miyano_hrm` tự đánh dấu (nhãn workspace, trường...) đã có
tiếng Nhật trong `locale/ja.po` của app. Phần còn lại nằm ở `seed_data/core_translations_ja.csv` (một dòng
một chuỗi gốc) và được gieo thành bản ghi Translation, như `erp_ai` làm với chuỗi lõi (spec
`docs/superpowers/specs/2026-12-21-ba-ngon-ngu-miyano-hrm-design.md`).

Bản ghi thuộc về site: người dùng sửa được trên Desk, lần gieo sau không ghi đè, không xoá. Gieo từ patch
(site đã có app) và từ `after_install` (site mới, vì `install-app` đánh dấu mọi patch là đã chạy).
"""

import csv

import frappe
from frappe.core.doctype.translation.translation import clear_user_translation_cache

CORE_TRANSLATION_LANGUAGE = "ja"
CORE_TRANSLATIONS_FILE = ("miyano_hrm", "seed_data", "core_translations_ja.csv")


def read_core_translations() -> list[tuple[str, str]]:
	"""Các dòng (chuỗi gốc, tiếng Nhật) của file gieo."""
	path = frappe.get_app_path("miyano_hrm", *CORE_TRANSLATIONS_FILE)
	with open(path, encoding="utf-8", newline="") as handle:
		return [(row["source"], row["translation"]) for row in csv.DictReader(handle)]


def seed_core_translations() -> None:
	"""Thêm bản ghi Translation tiếng Nhật cho mỗi chuỗi của file gieo chưa có bản ghi tiếng Nhật nào.

	Chuỗi đã có bản ghi (do người sửa, do `erp_ai` hay do lần gieo trước) giữ nguyên. Chuỗi app khác cũng hiện và đã
	dịch sang tiếng Nhật thì không gieo, để màn hình của app đó giữ bản dịch của nó (`hr_translations.yielded_sources`,
	spec mục D10). Ghi một lần bằng
	`bulk_insert` (khoảng hai nghìn chuỗi ngắn, không có HTML), rồi xoá cache bản dịch của ngôn ngữ như
	khi lưu một bản ghi Translation.
	"""
	from miyano_hrm.miyano_hrm.hr_translations import yielded_sources

	if not frappe.db.exists("Language", CORE_TRANSLATION_LANGUAGE):
		return
	have = set(
		frappe.get_all("Translation", filters={"language": CORE_TRANSLATION_LANGUAGE}, pluck="source_text")
	)
	have |= yielded_sources()
	now, user = frappe.utils.now(), frappe.session.user
	values = []
	for source, translation in read_core_translations():
		if not source or not translation or source in have:
			continue
		have.add(source)
		values.append(
			(
				frappe.generate_hash(length=10),
				now,
				now,
				user,
				user,
				CORE_TRANSLATION_LANGUAGE,
				source,
				translation,
			)
		)
	if not values:
		return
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
		values,
	)
	clear_user_translation_cache(CORE_TRANSLATION_LANGUAGE)

# Copyright (c) 2026, Miyano Việt Nam.
"""Bộ trích chuỗi của `miyano_hrm` cho babel, khai trong `babel_extractors.csv` ở gốc repo.

`bench generate-pot-file --app miyano_hrm` chạy các hàm này trước bộ trích của Frappe, nên `locale/main.pot` sinh lại
được, không phải chép tay. Chúng lấy chữ người xem thấy mà bộ trích của Frappe không đọc:

- dữ liệu gieo (`seed_data/*.json`): nhãn workspace, chữ tĩnh và lời gọi `__()` của khối HTML, Custom Field, tên và
  chuỗi `_()` của mẫu in, tên Mã công, Leave Type, Report;
- fixtures Property Setter, tên Page, Number Card, Module; tên Print Format và chuỗi qua `_()` trong mẫu Jinja của nó;
- dòng có ngữ cảnh của `translations/vi.csv`: chuỗi hiện ở một chỗ riêng (cột báo cáo, nhãn trên một DocType) nên
  tiếng Nhật cũng cần bản theo ngữ cảnh đó.

Mỗi hàm nhận `(fileobj, keywords, comment_tags, options)` và trả `(lineno, funcname, message, comments)` như babel đòi;
chuỗi có ngữ cảnh dùng `funcname = "pgettext"`, `message = (context, msgid)`.
"""

import csv
import io
import json
from html.parser import HTMLParser

from frappe.gettext.extractors import html_template, javascript, workspace
from frappe.gettext.extractors.utils import (
	EXCLUDE_SELECT_OPTIONS,
	extract_messages_from_docfield,
	get_line_number,
)

# Thẻ mà trình duyệt không hiện chữ bên trong: khối HTML cũng bỏ qua chúng lúc dịch (script đầu mỗi khối).
NOT_SHOWN_TAGS = {"script", "style", "textarea"}
SHOWN_ATTRIBUTES = ("placeholder", "title")


def has_letter(text: str) -> bool:
	return any(char.isalpha() for char in text)


class ShownText(HTMLParser):
	"""Chữ tĩnh khối HTML hiện ra: nút chữ (đã giải mã `&laquo;`, `&amp;`), `placeholder`, `title`. Đúng luật của script
	dịch ở đầu mỗi khối: bỏ chữ trong `script`/`style`/`textarea`, bỏ chữ không có chữ cái."""

	def __init__(self):
		super().__init__(convert_charrefs=True)
		self.texts = []
		self.hidden_depth = 0

	def handle_starttag(self, tag, attrs):
		if tag in NOT_SHOWN_TAGS:
			self.hidden_depth += 1
		for name, value in attrs:
			if name in SHOWN_ATTRIBUTES and value and has_letter(value):
				self.texts.append(value.strip())

	def handle_endtag(self, tag):
		if tag in NOT_SHOWN_TAGS and self.hidden_depth:
			self.hidden_depth -= 1

	def handle_data(self, data):
		text = data.strip()
		if text and not self.hidden_depth and has_letter(text):
			self.texts.append(text)


def html_block_messages(block: dict, text: str, keywords, comment_tags, options):
	name = block.get("name")
	lineno = get_line_number(text, "name", name)
	parser = ShownText()
	parser.feed(block.get("html") or "")
	parser.close()
	for shown in parser.texts:
		yield lineno, "_", shown, [f"Text shown in the Custom HTML Block '{name}'"]
	script = block.get("script") or ""
	if script:
		for _line, funcname, message, _comments in javascript.extract(
			io.BytesIO(script.encode("utf-8")), keywords, comment_tags, options
		):
			yield lineno, funcname, message, [f"Script of the Custom HTML Block '{name}'"]


# `frappe.utils.escape_html` của Desk (JS): header của workspace dịch chữ đã escape theo bảng này.
DESK_ESCAPES = {
	"&": "&amp;",
	"<": "&lt;",
	">": "&gt;",
	'"': "&quot;",
	"'": "&#39;",
	"/": "&#x2F;",
	"`": "&#x60;",
	"=": "&#x3D;",
}


class InnerText(HTMLParser):
	def __init__(self):
		super().__init__(convert_charrefs=True)
		self.parts = []

	def handle_data(self, data):
		self.parts.append(data)


def header_shown_text(html: str) -> str:
	"""Chữ Desk đem dịch cho header workspace (`blocks/header.js`): `innerText` của HTML, escape như
	`frappe.utils.escape_html`. Nguyên chuỗi HTML cũng qua `__()`, nhưng dịch chữ bên trong mới giữ được thẻ."""
	parser = InnerText()
	parser.feed(html)
	parser.close()
	return "".join(DESK_ESCAPES.get(char, char) for char in "".join(parser.parts))


def seed_workspaces(fileobj, keywords=None, comment_tags=(), options=None):
	"""`seed_data/hr_workspaces.json`: workspace (như bộ trích Workspace của Frappe, trừ header) và khối HTML."""
	text = fileobj.read().decode("utf-8")
	data = json.loads(text)
	for page in data.get("workspaces", []):
		# Chỉ là dữ liệu đưa vào bộ trích của Frappe (nó đòi trường `doctype`), không tạo bản ghi Workspace nào
		payload = json.dumps(dict(page, doctype="Workspace")).encode("utf-8")
		for _line, funcname, message, comments in workspace.extract(io.BytesIO(payload)):
			if comments and comments[0].startswith("Header text"):
				message = header_shown_text(message)
			if message and has_letter(message):
				yield get_line_number(text, "label", message), funcname, message, comments
	for block in data.get("custom_html_blocks", []):
		yield from html_block_messages(block, text, keywords, comment_tags, options)


def property_setter_messages(setters: list, text: str):
	for setter in setters:
		value = setter.get("value")
		if not isinstance(value, str) or not value:
			continue
		doctype, fieldname, prop = setter.get("doc_type"), setter.get("field_name"), setter.get("property")
		where = f"Property Setter {doctype}.{fieldname} {prop}"
		lineno = get_line_number(text, "value", value)
		if prop in ("label", "description"):
			yield lineno, "_", value, [where]
		elif prop == "options" and fieldname not in EXCLUDE_SELECT_OPTIONS:
			for option in value.split("\n"):
				if option and not option.isdigit():
					yield lineno, "_", option, [where]


def seed_customizations(fileobj, keywords=None, comment_tags=(), options=None):
	"""`seed_data/hr_customizations.json`: Custom Field, khối HTML, tên mẫu in, Property Setter."""
	text = fileobj.read().decode("utf-8")
	data = json.loads(text)
	for doctype, fields in (data.get("custom_fields") or {}).items():
		for field in fields:
			for lineno, message, comment in extract_messages_from_docfield(doctype, field, text):
				yield lineno, "_", message, [comment]
	if block := data.get("custom_html_block"):
		yield from html_block_messages(block, text, keywords, comment_tags, options)
	formats = [data["print_format"]] if data.get("print_format") else []
	for print_format in formats + list(data.get("print_formats") or []):
		name = print_format.get("name")
		lineno = get_line_number(text, "name", name)
		yield lineno, "_", name, [f"Print Format name ({print_format.get('doc_type')})"]
		yield from print_format_messages(print_format, lineno, keywords, comment_tags, options)
	yield from property_setter_messages(data.get("property_setters") or [], text)


# Trường mang tên hiển thị của bản ghi gieo: Mã công hiện `code_name`, Leave Type và Report hiện tên.
RECORD_TITLE_FIELDS = {"Attendance Code": "code_name", "Leave Type": "leave_type_name"}


def seed_records(fileobj, keywords=None, comment_tags=(), options=None):
	"""`seed_data/attendance_code.json`, `leave_type.json`, `hr_reports.json`: tên bản ghi lưu tiếng Việt, hiện qua bản
	dịch."""
	text = fileobj.read().decode("utf-8")
	for record in json.loads(text):
		doctype = record.get("doctype") or "Report"
		field = RECORD_TITLE_FIELDS.get(doctype, "name")
		title = record.get(field) or record.get("name")
		yield get_line_number(text, field, title), "_", title, [f"{doctype} name stored in Vietnamese"]


def translation_contexts(fileobj, keywords=None, comment_tags=(), options=None):
	"""Dòng có ngữ cảnh của `translations/vi.csv`: chuỗi app hiện với ngữ cảnh đó (`_(label, context=...)`)."""
	text = fileobj.read().decode("utf-8")
	for lineno, row in enumerate(csv.reader(io.StringIO(text)), 1):
		if len(row) == 3 and row[0] and row[2]:
			msgid = row[0].replace("\\n", "\n")
			yield lineno, "pgettext", (row[2], msgid), ["Context row of translations/vi.csv"]


def property_setters(fileobj, keywords=None, comment_tags=(), options=None):
	"""`fixtures/property_setter.json`: nhãn, mô tả, lựa chọn mà app đặt lên DocType của app khác."""
	text = fileobj.read().decode("utf-8")
	yield from property_setter_messages(json.loads(text), text)


def single_field(doctype: str, field: str, comment: str):
	def extract(fileobj, keywords=None, comment_tags=(), options=None):
		text = fileobj.read().decode("utf-8")
		data = json.loads(text)
		if isinstance(data, dict) and data.get("doctype") == doctype and data.get(field):
			yield get_line_number(text, field, data[field]), "_", data[field], [comment]

	extract.__doc__ = f"JSON của {doctype}: `{field}` hiện cho người xem."
	return extract


page = single_field("Page", "title", "Page title")
number_card = single_field("Number Card", "label", "Number Card label")


def print_format_templates(print_format: dict) -> list[str]:
	"""Mẫu Jinja của một Print Format: `html` của mẫu tự viết và `options` của các trường HTML, Custom HTML (tiêu đề in)
	trong `format_data` của mẫu dựng bằng builder cũ: Frappe render từng trường đó bằng `frappe.render_template`."""
	templates = [print_format["html"]] if print_format.get("html") else []
	layout = print_format.get("format_data")
	items = json.loads(layout) if isinstance(layout, str) and layout else layout or []
	if isinstance(items, list):
		templates += [
			item["options"]
			for item in items
			if isinstance(item, dict)
			and item.get("fieldtype") in ("HTML", "Custom HTML")
			and item.get("options")
		]
	return templates


def print_format_messages(print_format: dict, lineno: int, keywords, comment_tags, options):
	"""Chuỗi qua `_()` trong mẫu Jinja của Print Format: chữ tĩnh không qua `_()` thì không được dịch lúc in."""
	comment = f"Print Format '{print_format.get('name')}'"
	for template in print_format_templates(print_format):
		for _line, funcname, message, _comments in html_template.extract(
			io.BytesIO(template.encode("utf-8")), keywords or ("_",), comment_tags, options or {}
		):
			yield lineno, funcname, message, [comment]


def print_format(fileobj, keywords=None, comment_tags=(), options=None):
	"""JSON của Print Format chuẩn: tên mẫu, và chuỗi qua `_()` trong mẫu Jinja."""
	text = fileobj.read().decode("utf-8")
	data = json.loads(text)
	if not isinstance(data, dict) or data.get("doctype") != "Print Format" or not data.get("name"):
		return
	lineno = get_line_number(text, "name", data["name"])
	yield lineno, "_", data["name"], ["Print Format name"]
	yield from print_format_messages(data, lineno, keywords, comment_tags, options)


def module_names(fileobj, keywords=None, comment_tags=(), options=None):
	"""`modules.txt`: tên Module Def hiện trên Desk."""
	for lineno, line in enumerate(fileobj.read().decode("utf-8").splitlines(), 1):
		if line.strip():
			yield lineno, "_", line.strip(), ["Module Def name"]

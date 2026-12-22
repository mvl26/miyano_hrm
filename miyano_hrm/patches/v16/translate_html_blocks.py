"""Visible text in the miyano_hrm Custom HTML Blocks goes through __() so non-Vietnamese users get it translated.

Seeding only creates missing blocks, so blocks already on the site keep their old script. This patch replaces the
script with the seed version when the site script is still the original one (sha1 below, after the user-field
fallback removal of `clean_hr_workspaces`). A block edited on the site is left alone and reported. `html` is
unchanged: the prepended helper translates static text at runtime. For Vietnamese users it only translates static
text without Vietnamese diacritics (English words such as Check-in or Draft); Vietnamese text stays as it was.
"""

import hashlib

import frappe

from miyano_hrm.miyano_hrm import hr_customizations, hr_workspaces

# sha1 of each block script before the __() wrapping (seed_data at develop 236e544); "" = block had no script
ORIGINAL_SCRIPT_SHA1 = {
	"Attendance": "03f2b5d753085630553d6a99e9670ff104426e23",
	"Biểu đồ chấm công của tôi": "a5d4ccb1474b27b87745f13c23cb48a3a31ac57e",
	"Chi phí (Tạm ứng + hoàn ứng)": "3c6ecdbb9e8881dad713f56050deb11907842334",
	"Chưa chấm công hôm nay + nghỉ hôm nay + công tác tuần + sinh nhật tháng": "3846130e0e05915827c7cde2435b561fcafd826e",
	"Phần dưới module chi phí": "da39a3ee5e6b4b0d3255bfef95601890afd80709",
	"Phần dưới module nhân sự": "9423c600bbae4b24e618aa0bfee9bc145a5c1107",
	"Lịch tháng dạng lưới": "e279617615c37b4bbb543599ab6300447522ff04",
}


def _sha1(text):
	return hashlib.sha1((text or "").encode("utf-8")).hexdigest()


def _seed_blocks():
	yield from hr_workspaces.load_data()["custom_html_blocks"]
	yield hr_customizations.load_data()["custom_html_block"]


def execute():
	for block in _seed_blocks():
		name = block["name"]
		if name not in ORIGINAL_SCRIPT_SHA1 or not frappe.db.exists("Custom HTML Block", name):
			continue
		script = frappe.db.get_value("Custom HTML Block", name, "script") or ""
		if script == block.get("script"):
			continue
		if _sha1(hr_workspaces.strip_user_fallback(script)) == ORIGINAL_SCRIPT_SHA1[name]:
			frappe.db.set_value("Custom HTML Block", name, "script", block["script"], update_modified=False)
		else:
			print(
				f"translate_html_blocks: block {name!r} differs from the original, NOT changed. "
				"Compare it with seed_data (hr_workspaces.json / hr_customizations.json)."
			)

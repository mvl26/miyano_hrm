# Copyright (c) 2026, Miyano Việt Nam.
"""Hợp đồng lao động (DocType "Employment Contract"): ba hàm của `hop_dong_lao_dong` phải ra GIỐNG HỆT ba Server
Script HĐLĐ của production ("Kiểm tra và trạng thái", "Cập nhật hồ sơ nhân viên", "Trạng thái và nhắc hết hạn hằng
ngày").

Chuyển từ `miyano_erp/miyano_hr/tests/test_hop_dong_lao_dong.py` (Task 16). Khác bản gốc:

- bản gốc chạy chính script của production trong sandbox Server Script rồi so với hàm. `miyano_hrm` không giữ nội dung
  script (CLAUDE.md), nên kết quả của script gốc trên đúng các tình huống dưới đây được chụp một lần (10/12/2026, site
  `miyano2`, script chạy trong sandbox bằng bộ chạy của `miyano_erp`) vào `hop_dong_lao_dong_expected.json`; test so
  hàm với bản chụp đó. Đổi tình huống thì phải chụp lại từ script gốc, không chép kết quả của hàm;
- tên hợp đồng (`HDLD-2026-###`, theo bộ đếm của site) trong thư, nhật ký nhắc được thay bằng tiêu đề hợp đồng;
- job hằng ngày chạy trên riêng hợp đồng của test: hợp đồng và nhật ký `EC::` có sẵn trên site bị xoá trong giao dịch
  (rollback cuối lớp, commit bị chặn cả lớp);
- nhân viên thuộc công ty mặc định của site; Global Defaults chưa có công ty mặc định thì test đặt (rollback);
- DocType "Employment Contract" và "Contract Reminder Log" còn nằm ở `miyano_erp` (chờ bản xuất 04/12): site không có
  chúng (CI chỉ cài `miyano_hrm`) thì cả lớp bỏ qua, có ghi lý do.

Controller: lớp `EmploymentContract` không có logic (`pass`), nên toàn bộ nghiệp vụ HĐLĐ là ba hàm này, gắn bằng
`doc_events` / `scheduler_events` của `miyano_hrm`; controller ở lại cạnh JSON tới bản xuất 04/12
(`test_controller_has_no_logic`).
"""

import datetime
import json
import os
from contextlib import contextmanager
from unittest.mock import patch

import frappe
from frappe.model.document import Document
from frappe.tests.utils import FrappeTestCase

from miyano_hrm import hooks
from miyano_hrm.miyano_hrm import hop_dong_lao_dong as hdld
from miyano_hrm.miyano_hrm.tests.people import make_person, make_user, suspend_commit_for_class
from miyano_hrm.tests.vn_test_utils import default_company

EXPECTED_FILE = os.path.join(os.path.dirname(__file__), "hop_dong_lao_dong_expected.json")
MODULE = "miyano_hrm.miyano_hrm.hop_dong_lao_dong."
TODAY = datetime.datetime(2026, 12, 7, 7, 5, 0)  # thứ Hai
BASE = {"contract_kind": "Xác định thời hạn", "document_kind": "Hợp đồng", "start_date": "2026-01-01"}
SIGNED = {"is_signed": 1, "legacy_import": 1}
# Tình huống lưu hợp đồng: giá trị nhập → lỗi hoặc trạng thái (như script gốc).
SAVE_CASES = {
	"chưa ký": {},
	"đã ký, còn dài": dict(SIGNED, end_date="2027-12-31"),
	"đã ký, không có ngày kết thúc": SIGNED,
	"còn đúng 30 ngày": dict(SIGNED, end_date="2027-01-06"),
	"còn 31 ngày": dict(SIGNED, end_date="2027-01-07"),
	"nhắc trước 60 ngày, còn 45": dict(SIGNED, end_date="2027-01-21", reminder_days=60),
	"hết hạn hôm qua": dict(SIGNED, end_date="2026-12-06"),
	"hết hạn hôm nay": dict(SIGNED, end_date="2026-12-07"),
	"đã thanh lý hôm nay": dict(SIGNED, end_date="2027-12-31", termination_date="2026-12-07"),
	"thanh lý ngày mai": dict(SIGNED, end_date="2027-12-31", termination_date="2026-12-08"),
	"không xác định thời hạn: bỏ ngày kết thúc": dict(
		SIGNED, contract_kind="Không xác định thời hạn", end_date="2026-06-30"
	),
	"phụ lục thiếu hợp đồng gốc": {"document_kind": "Phụ lục"},
	"biên bản thanh lý có hợp đồng gốc": {"document_kind": "Biên bản thanh lý", "parent_contract": "<GOC>"},
	"hợp đồng gốc là chính nó": {"document_kind": "Phụ lục", "parent_contract": "<CHINH_NO>"},
	"tick đã ký mà chưa có bản scan": {"is_signed": 1},
	"đã ký có bản scan": {"is_signed": 1, "signed_file": "/private/files/hdld.pdf", "end_date": "2027-12-31"},
	"ngày kết thúc trước ngày bắt đầu": {"end_date": "2025-12-31"},
}
# Tình huống sau khi lưu: ngày hết hạn trên hồ sơ nhân viên (trước đó đặt 2000-01-01).
UPDATE_CASES = {
	"hợp đồng hiệu lực": {"status": "Hiệu lực", "end_date": "2027-06-30"},
	"hợp đồng sắp hết hạn": {"status": "Sắp hết hạn", "end_date": "2026-12-20"},
	"hợp đồng dự thảo": {"status": "Dự thảo", "end_date": "2027-06-30"},
	"hợp đồng hết hạn": {"status": "Hết hạn", "end_date": "2026-01-01"},
	"phụ lục hiệu lực": {"status": "Hiệu lực", "end_date": "2027-06-30", "document_kind": "Phụ lục"},
	"hiệu lực, không có ngày kết thúc": {"status": "Hiệu lực", "end_date": None},
}
# Hợp đồng của kịch bản job hằng ngày, quanh tuần 07-15/12/2026 (thứ Bảy 12, Chủ nhật 13, nghỉ bù thứ Hai 14).
JOB_CONTRACTS = (
	("HDLD job 1 hết hạn 06/01 (nhắc 30 ngày)", dict(SIGNED, end_date="2027-01-06")),
	("HDLD job 2 hết hạn Chủ nhật 13/12", dict(SIGNED, end_date="2026-12-13")),
	("HDLD job 3 hết hạn 18/12 (nhắc 7 ngày)", dict(SIGNED, end_date="2026-12-18", reminder_days=10)),
	("HDLD job 4 chưa ký", {"end_date": "2026-12-08"}),
	("HDLD job 5 đã thanh lý", dict(SIGNED, end_date="2026-12-08", termination_date="2026-12-01")),
	(
		"HDLD job 6 phụ lục",
		dict(SIGNED, end_date="2026-12-08", document_kind="Phụ lục", parent_contract="<GOC>"),
	),
	("HDLD job 7 hết hạn 15/12", dict(SIGNED, end_date="2026-12-15")),
	# Mốc "còn 7 ngày" rơi đúng ngày nghỉ bù 14/12: phải được gửi dồn từ thứ Sáu 11/12.
	("HDLD job 8 hết hạn 21/12", dict(SIGNED, end_date="2026-12-21", reminder_days=45)),
)
RUN_DAYS = [
	"2026-12-07",
	"2026-12-08",
	"2026-12-11",
	"2026-12-12",
	"2026-12-14",
	"2026-12-15",
	"2026-12-16",
	"2026-12-18",
]
HOLIDAY_LIST = "HDLD Nghỉ"
HR_USERS = ("hdld.hr1@example.com", "hdld.hr2@example.com")


@contextmanager
def frozen(at=TODAY):
	with (
		patch("frappe.utils.data.now_datetime", return_value=at),
		patch("frappe.utils.now_datetime", return_value=at),
	):
		yield


def contract(employee, **values):
	return frappe.get_doc({"doctype": "Employment Contract", "employee": employee, **BASE, **values})


def missing_doctypes() -> list[str]:
	return [
		dt for dt in ("Employment Contract", "Contract Reminder Log") if not frappe.db.exists("DocType", dt)
	]


# ---------------------------------------------------------------- tình huống, dùng chung với bản chụp script gốc
def run_save_cases(employee, original, check) -> dict:
	"""`check(doc)`: hàm chạy ở `validate` (hàm của app, hoặc script gốc khi chụp)."""
	results = {}
	for case, values in SAVE_CASES.items():
		values = {k: (original if v == "<GOC>" else v) for k, v in values.items()}
		doc = contract(employee, **values)
		if values.get("parent_contract") == "<CHINH_NO>":
			doc.name = doc.parent_contract = "HDLD-TU-THAN"
		try:
			with frozen():
				check(doc)
		except frappe.ValidationError as e:
			results[case] = {"loi": str(e)}
			continue
		results[case] = {"status": doc.status, "end_date": str(doc.end_date)}
	return results


def run_update_cases(employee, update) -> dict:
	"""`update(doc)`: hàm chạy sau khi lưu. Trả ngày hết hạn trên hồ sơ nhân viên sau mỗi tình huống."""
	results = {}
	for case, values in UPDATE_CASES.items():
		frappe.db.set_value("Employee", employee, "contract_end_date", "2000-01-01")
		update(contract(employee, **values))
		results[case] = str(frappe.db.get_value("Employee", employee, "contract_end_date"))
	return results


def setup_daily_scenario(employee, original) -> None:
	"""Riêng hợp đồng, người nhận nhắc, ngày nghỉ của kịch bản (trong giao dịch của lớp test)."""
	company = frappe.db.get_single_value("Global Defaults", "default_company")
	if not company:
		company = default_company()
		frappe.db.set_single_value("Global Defaults", "default_company", company)
	if not frappe.db.exists("Holiday List", HOLIDAY_LIST):
		frappe.get_doc(
			{
				"doctype": "Holiday List",
				"holiday_list_name": HOLIDAY_LIST,
				"from_date": "2026-01-01",
				"to_date": "2027-12-31",
				"holidays": [{"holiday_date": "2026-12-14", "description": "Nghỉ bù"}],
			}
		).insert()
	frappe.db.set_value("Company", company, "default_holiday_list", HOLIDAY_LIST)
	frappe.db.delete("Has Role", {"role": hdld.VAI_TRO_NHAN_NHAC})
	for email, name in zip(HR_USERS, ("HR Một", "HR Hai"), strict=True):
		frappe.get_doc("User", make_user(email, name)).add_roles(hdld.VAI_TRO_NHAN_NHAC)
	disabled = make_user("hdld.nghi@example.com", "HR Nghỉ")
	frappe.get_doc("User", disabled).add_roles(hdld.VAI_TRO_NHAN_NHAC)
	frappe.db.set_value("User", disabled, "enabled", 0)
	# Chỉ hợp đồng của kịch bản: hợp đồng và nhật ký nhắc có sẵn trên site không được lọt vào thư.
	frappe.db.delete("Employment Contract", {"name": ["!=", original]})
	frappe.db.delete("Contract Reminder Log", {"key": ["like", "EC::%"]})
	for title, values in JOB_CONTRACTS:
		values = {k: (original if v == "<GOC>" else v) for k, v in values.items()}
		with frozen(datetime.datetime(2026, 11, 1)):
			contract(employee, contract_title=title, **values).insert()


def run_daily_chain(job, days) -> list:
	"""Chạy `job()` lần lượt vào 07:05 các ngày `days`, ghi thư, trạng thái và nhật ký nhắc; hoàn lại sau chuỗi."""
	mails, results = [], []

	def record_mail(**kw):
		mails.append(
			{k: kw.get(k) for k in ("subject", "message", "reference_doctype", "reference_name", "now")}
			| {"recipients": sorted(kw.get("recipients") or [])}
		)

	titles = dict(frappe.get_all("Employment Contract", fields=["name", "contract_title"], as_list=True))

	def by_title(value):
		text = json.dumps(value, default=str, ensure_ascii=False)
		for name, title in titles.items():
			if title:
				text = text.replace(name, "<" + title + ">")
		return json.loads(text)

	frappe.db.savepoint("hdld_chain")
	try:
		for day in days:
			at = datetime.datetime.strptime(day + " 07:05:00", "%Y-%m-%d %H:%M:%S")
			mails.clear()
			with frozen(at), patch("frappe.sendmail", side_effect=record_mail):
				job()
			results.append(
				by_title(
					{
						"ngay": day,
						"thu": sorted(mails, key=lambda m: (m["subject"], m["message"])),
						"trang_thai": frappe.get_all(
							"Employment Contract",
							filters={"contract_title": ["like", "HDLD job%"]},
							fields=["contract_title", "status"],
							order_by="contract_title",
						),
						"nhat_ky": sorted(
							frappe.get_all(
								"Contract Reminder Log",
								filters={"key": ["like", "EC::%"]},
								fields=["key", "reminder_type", "recipient_user", "end_date"],
							),
							key=lambda r: r["key"],
						),
					}
				)
			)
	finally:
		frappe.db.rollback(save_point="hdld_chain")
	return results


def load_expected() -> dict:
	with open(EXPECTED_FILE, encoding="utf-8") as f:
		return json.load(f)


class TestHopDongLaoDong(FrappeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		missing = missing_doctypes()
		if missing:
			raise cls.skipTest(
				cls,
				f"site không có DocType {missing}: Employment Contract còn ở `miyano_erp` (chờ bản xuất 04/12), "
				"Contract Reminder Log thuộc module Contract Management của `miyano_erp`",
			)
		suspend_commit_for_class(cls)
		cls.expected = load_expected()
		cls.employee = make_person("HDLD Nhân viên A")
		cls.employee_b = make_person("HDLD Nhân viên B")
		with frozen():
			cls.original = contract(cls.employee, **dict(SIGNED, end_date="2027-12-31")).insert().name

	def test_kiem_tra_va_trang_thai_like_the_original_script(self):
		# Bản chụp là chữ của script gốc (tiếng Việt): chạy trong ngôn ngữ vi để so đúng chữ người dùng thấy.
		with patch.object(frappe.local, "lang", "vi"):
			results = run_save_cases(self.employee, self.original, hdld.kiem_tra_va_trang_thai)
		self.assertEqual(results, self.expected["kiem_tra_va_trang_thai"])
		# Mấy điểm chính, đọc được khi bản chụp đổi:
		self.assertEqual(results["còn đúng 30 ngày"]["status"], "Sắp hết hạn")
		self.assertEqual(results["còn 31 ngày"]["status"], "Hiệu lực")
		self.assertEqual(results["không xác định thời hạn: bỏ ngày kết thúc"]["end_date"], "None")
		self.assertEqual(len([v for v in results.values() if "loi" in v]), 4)

	def test_cap_nhat_ho_so_nhan_vien_like_the_original_script(self):
		results = run_update_cases(self.employee_b, hdld.cap_nhat_ho_so_nhan_vien)
		self.assertEqual(results, self.expected["cap_nhat_ho_so_nhan_vien"])
		self.assertEqual(
			{case for case, end in results.items() if end != "2000-01-01"},
			{"hợp đồng hiệu lực", "hợp đồng sắp hết hạn", "hiệu lực, không có ngày kết thúc"},
		)

	def test_saving_goes_through_the_hooks(self):
		events = frappe.get_hooks("doc_events", app_name="miyano_hrm")["Employment Contract"]
		self.assertEqual(events["validate"], [MODULE + "kiem_tra_va_trang_thai"])
		self.assertEqual(events["on_update"], [MODULE + "cap_nhat_ho_so_nhan_vien"])
		with frozen():
			doc = contract(self.employee_b, **dict(SIGNED, end_date="2026-12-31")).insert()
		self.assertEqual(doc.status, "Sắp hết hạn")
		self.assertTrue(doc.name.startswith("HDLD-2026-"))
		self.assertEqual(
			str(frappe.db.get_value("Employee", self.employee_b, "contract_end_date")), "2026-12-31"
		)
		self.assertRaises(frappe.ValidationError, contract(self.employee_b, document_kind="Phụ lục").insert)

	def test_daily_job_like_the_original_script(self):
		self.assertEqual(hooks.scheduler_events["cron"]["5 7 * * *"], [MODULE + "trang_thai_va_nhac_het_han"])
		setup_daily_scenario(self.employee, self.original)
		chain = run_daily_chain(hdld.trang_thai_va_nhac_het_han, RUN_DAYS)
		for got, want in zip(chain, self.expected["trang_thai_va_nhac_het_han"], strict=True):
			self.assertEqual(got, want, want["ngay"])
		# Lỡ thứ Sáu trước đó: chạy riêng ngày nghỉ bù thì không gửi gì.
		holiday = run_daily_chain(hdld.trang_thai_va_nhac_het_han, ["2026-12-14"])
		self.assertEqual(holiday, self.expected["trang_thai_va_nhac_het_han_ngay_nghi"])
		self.assertEqual(holiday[0]["thu"], [])
		mails = {day["ngay"]: len(day["thu"]) for day in chain}
		# Thứ Bảy và ngày nghỉ bù không gửi; thứ Sáu 11/12 gửi dồn cho cả cuối tuần và ngày nghỉ bù.
		self.assertEqual((mails["2026-12-12"], mails["2026-12-14"]), (0, 0))
		self.assertGreater(mails["2026-12-11"], 1)
		self.assertGreater(sum(mails.values()), 5)
		self.assertEqual(chain[0]["thu"][0]["recipients"], list(HR_USERS))

	def test_controller_has_no_logic(self):
		"""Một controller có hiệu lực: lớp trần của JSON (chưa ai `override_doctype_class`), không có method riêng."""
		self.assertNotIn("Employment Contract", frappe.get_hooks("override_doctype_class"))
		controller = type(frappe.new_doc("Employment Contract"))
		self.assertEqual(controller.__bases__, (Document,))
		# frappe v16 tự gắn cờ `_computed_ct_props_updated` lên lớp Document khi nạp meta: không phải logic.
		own = {k for k in vars(controller) if not k.startswith("__")} - {"_computed_ct_props_updated"}
		self.assertEqual(own, set())

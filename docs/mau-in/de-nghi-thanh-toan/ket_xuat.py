"""Kết xuất bản in thử "Giấy đề nghị thanh toán" với dữ liệu giả, không cần bench.

    pip install jinja2 pyqrcode
    python docs/mau-in/de-nghi-thanh-toan/ket_xuat.py [đường dẫn chrome hoặc msedge]

Đọc mẫu từ Print Format "Giấy đề nghị thanh toán" của app, ghi `ban_in_thu.pdf`. Tên người, số tiền, số hóa đơn và nét
ký đều là giả.
"""

import base64
import io
import json
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path
from types import SimpleNamespace as NS

import pyqrcode
from jinja2.sandbox import SandboxedEnvironment

HERE = Path(__file__).resolve().parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
APP = HERE.parents[2] / "miyano_hrm" / "miyano_hrm"
PRINT_FORMAT = APP / "print_format" / "giay_de_nghi_thanh_toan" / "giay_de_nghi_thanh_toan.json"
sys.path.insert(0, str(APP))

from vnd_words import read_vnd


def data_uri(content: bytes) -> str:
	return "data:image/svg+xml;base64," + base64.b64encode(content).decode()


def qr(doc) -> str:
	buffer = io.BytesIO()
	pyqrcode.create(f"https://erp.example.com/app/expense-claim/{doc.name}").svg(
		buffer, scale=4, quiet_zone=1
	)
	return data_uri(buffer.getvalue())


def fake_signature(full_name: str, wave: str) -> NS:
	"""Nét vẽ bằng máy, không phải chữ ký của ai."""
	svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="300" height="110"><path d="{wave}" fill="none" stroke="#14288c" stroke-width="3"/></svg>'
	return NS(image=data_uri(svg.encode()), full_name=full_name, signed_on="09:30 28/12/2026")


def signatures(doc) -> NS:
	if not doc.docstatus:
		return NS(requester=None, director=None)
	return NS(
		requester=fake_signature(
			doc.employee_name, "M10 60 Q50 -20 80 70 T150 50 T220 60 T290 30 M30 95 L270 80"
		),
		director=fake_signature(
			"Trần Giám Đốc Thử", "M10 80 Q30 0 60 80 T120 40 T170 80 T290 20 M20 100 L250 90"
		),
	)


def row(description, amount, day, invoice="", note=""):
	return NS(
		description=description,
		expense_type="Khác",
		sanctioned_amount=amount,
		expense_date=day,
		custom_invoice_number=invoice,
		custom_note=note,
	)


def claim(name, remark, rows, *, approved=True, taxes=0, advance=0):
	total = sum(r.sanctioned_amount for r in rows)
	return NS(
		name=name,
		currency="VND",
		docstatus=int(approved),
		approval_status="Approved" if approved else "Draft",
		posting_date=date(2026, 12, 28),
		employee_name="Nguyễn Văn Thử",
		department="P. HCNS - MVL",
		remark=remark,
		expenses=rows,
		total_sanctioned_amount=total,
		total_taxes_and_charges=taxes,
		total_advance_amount=advance,
		grand_total=total + taxes - advance,
	)


D = date(2026, 12, 21)
CASES = [
	(
		"1. Đã duyệt, một dòng chi (giống mẫu Word)",
		claim(
			"HR-EXP-2026-90001",
			"Mua điện thoại làm máy hotline",
			[
				row("Máy điện thoại + phụ kiện + bảo hành", 12067000, D, "0000123"),
			],
		),
	),
	(
		"2. Đã duyệt, thuế nhập riêng, có tạm ứng",
		claim(
			"HR-EXP-2026-90002",
			"Chi phí tổ chức buổi đào tạo nội bộ tháng 12",
			[
				row("Thuê phòng họp nửa ngày, gồm máy chiếu và âm thanh", 3500000, D, "0000456"),
				row(
					"Nước uống, bánh ngọt giữa giờ cho 25 người",
					1250000,
					D,
					"0000457",
					"Có danh sách kèm theo",
				),
				row("In tài liệu", 415000, D, "0000458"),
			],
			taxes=413200,
			advance=3000000,
		),
	),
	(
		"3. Chưa duyệt: có dòng cảnh báo",
		claim(
			"HR-EXP-2026-90003",
			"Mua văn phòng phẩm",
			[
				row("Giấy A4, bút, bìa hồ sơ", 1000005, D, "0000789"),
			],
			approved=False,
		),
	),
	(
		"4. Đã duyệt, 24 dòng chi, sang trang",
		claim(
			"HR-EXP-2026-90004",
			"Chi phí đi lại gặp khách hàng trong tháng 12",
			[
				row(f"Taxi chuyến {i}, văn phòng - khách hàng", 85000 + i * 1000, D, f"00010{i:02d}")
				for i in range(1, 25)
			],
		),
	),
]


def main():
	env = SandboxedEnvironment()
	formats = {"dd": "%d", "MM": "%m", "yyyy": "%Y", "dd/MM/yyyy": "%d/%m/%Y"}
	env.globals.update(
		_=lambda text: text,
		vnd_in_words=read_vnd,
		payment_request_qr=qr,
		payment_request_signatures=signatures,
		frappe=NS(
			db=NS(get_value=lambda dt, name, field: name.removesuffix(" - MVL")),
			utils=NS(
				formatdate=lambda d, f: d.strftime(formats[f]),
				strip_html=lambda text: text,
			),
		),
	)
	template = env.from_string(json.loads(PRINT_FORMAT.read_text(encoding="utf-8"))["html"])
	pages = "".join(
		f'<section><div class="thu">BẢN IN THỬ - DỮ LIỆU GIẢ · {title}</div>{template.render(doc=doc)}</section>'
		for title, doc in CASES
	)
	html = f"""<!doctype html><html lang="vi"><meta charset="utf-8"><title>Giấy đề nghị thanh toán (bản in thử)</title><style>
@page {{ size: A4; margin: 15mm 20mm 15mm 25mm; }} body {{ margin: 0; }}
section + section {{ page-break-before: always; }}
.thu {{ font: 9pt Arial, sans-serif; color: #b00020; text-align: center; margin-bottom: 8pt; }}</style>{pages}</html>"""
	with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
		page = Path(tmp) / "in.html"
		page.write_text(html, encoding="utf-8")
		browser = sys.argv[1] if len(sys.argv) > 1 else CHROME
		subprocess.run(
			[
				browser,
				"--headless",
				"--disable-gpu",
				"--no-pdf-header-footer",
				f"--user-data-dir={tmp}/profile",
				f"--print-to-pdf={HERE / 'ban_in_thu.pdf'}",
				page.as_uri(),
			],
			check=True,
			timeout=50,
			capture_output=True,
		)


if __name__ == "__main__":
	main()

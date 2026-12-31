# Copyright (c) 2026, Miyano Việt Nam.
"""Đọc số tiền VND thành chữ. Không phụ thuộc Frappe: `docs/mau-in/de-nghi-thanh-toan/ket_xuat.py` cũng dùng.

`miyano_erp` có `so_thanh_chu`, nhưng app này cài trước `miyano_erp` nên không import từ đó."""

DIGITS = ("không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín")


def read_group(number: int, full: bool) -> list[str]:
	"""Một nhóm ba chữ số; `full`: có nhóm lớn hơn đứng trước nên đọc cả hàng trăm bằng không."""
	hundreds, tens, unit = number // 100, number // 10 % 10, number % 10
	words = [DIGITS[hundreds], "trăm"] if hundreds or full else []
	if tens > 1:
		words += [DIGITS[tens], "mươi"]
	elif tens == 1:
		words.append("mười")
	elif unit and words:
		words.append("linh")
	if unit == 1 and tens > 1:
		words.append("mốt")
	elif unit == 5 and tens:
		words.append("lăm")
	elif unit:
		words.append(DIGITS[unit])
	return words


def read_number(number: int, full: bool = False) -> list[str]:
	words = []
	if number >= 10**9:
		words = [*read_number(number // 10**9, full), "tỷ"]
		number, full = number % 10**9, True
	for size, name in ((10**6, "triệu"), (10**3, "nghìn"), (1, "")):
		group = number // size % 1000
		if group:
			words += read_group(group, full)
			if name:
				words.append(name)
		full = full or bool(group)
	return words


def read_vnd(amount: float | None) -> str:
	"""12067000 -> "Mười hai triệu không trăm sáu mươi bảy nghìn đồng." """
	number = round(amount or 0)
	text = " ".join(read_number(abs(number))) or "không"
	return ("âm " + text if number < 0 else text).capitalize() + " đồng."

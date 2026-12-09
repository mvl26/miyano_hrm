# Copyright (c) 2026, Miyano Việt Nam.
"""Thêm nhóm vào tab Connections của DocType `hrms` qua hook `override_doctype_dashboards`."""


def travel_request(data):
	"""Travel Request: Expense Claim và Employee Advance liên kết qua trường `travel_request`.

	Fork `0c2e5de` thêm hai dòng này vào `links` trong JSON chuẩn của Travel Request; `hrms` gốc không có.
	Trường `travel_request` trên hai DocType kia là Custom Field trong fixtures của app.
	"""
	data.transactions = data.transactions or []
	data.non_standard_fieldnames = data.non_standard_fieldnames or {}
	for group, doctype in (("Expense", "Expense Claim"), ("Advance", "Employee Advance")):
		if data.fieldname and data.fieldname != "travel_request":
			data.non_standard_fieldnames[doctype] = "travel_request"
		else:
			data.fieldname = "travel_request"
		items = next((g["items"] for g in data.transactions if g.get("label") == group), None)
		if items is None:
			data.transactions.append({"label": group, "items": [doctype]})
		elif doctype not in items:
			items.append(doctype)
	return data

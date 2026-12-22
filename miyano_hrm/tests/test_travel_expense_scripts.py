# Copyright (c) 2026, Miyano Việt Nam.
"""Hai script Desk trước là Client Script của production (Task 16), chuyển từ `miyano_erp/public/js/miyano_hr/`:

- `public/js/travel_request.js` (`doctype_js`, Client Script "Action travel request"): nút tạo Tạm ứng / Thanh toán
  từ Đề nghị công tác đã gửi; đã có chứng từ thì mở chứng từ đó;
- `public/js/expense_claim_list.js` (`doctype_list_js`, Client Script "Expense Claim List - Do rong cot"): độ rộng cột
  danh sách Thanh toán, gộp vào cài đặt danh sách của `hrms`.

Chạy script thật trong node (bench nào cũng có) với `frappe` giả tối thiểu, như `test_attendance_request_override`.
"""

import json
import shutil
import subprocess

import frappe
from frappe.tests.utils import FrappeTestCase

TRAVEL = "public/js/travel_request.js"
EXPENSE_LIST = "public/js/expense_claim_list.js"


def run_node(case, program: str) -> dict:
	node = shutil.which("node")
	case.assertTrue(node, "cần node (bench nào cũng có) để chạy script Desk")
	out = subprocess.run([node, "-e", program], capture_output=True, text=True, timeout=60, check=False)
	case.assertEqual(out.returncode, 0, out.stderr)
	return json.loads(out.stdout.strip().splitlines()[-1])


class TestTravelRequestScript(FrappeTestCase):
	def test_hooked_only_from_this_app(self):
		self.assertEqual(
			frappe.get_hooks("doctype_js", app_name="miyano_hrm").get("Travel Request"), [TRAVEL]
		)
		self.assertEqual(frappe.get_hooks("doctype_js").get("Travel Request"), [TRAVEL])

	def run_form(self, doc: dict, existing: dict, click: str | None) -> dict:
		"""Nạp script, gọi `refresh` (và bấm một nút): trả nút đã thêm, chứng từ mới, route, thông báo."""
		script = frappe.get_app_path("miyano_hrm", *TRAVEL.split("/"))
		program = f"""
const vm = require("vm"), fs = require("fs");
const log = {{ buttons: [], new_doc: [], route: [], msg: [] }};
const handlers = [];
const existing = {json.dumps(existing)};
const ctx = {{
	__: (text) => text,  // như Desk khi chưa có bản dịch
	frappe: {{
		ui: {{ form: {{ on: (dt, h) => handlers.push([dt, h]) }} }},
		db: {{ get_list: async (dt, args) => existing[dt] && existing[dt].travel === args.filters.travel_request
			? [{{ name: existing[dt].name }}] : [] }},
		new_doc: (dt, values) => log.new_doc.push([dt, values]),
		set_route: (...args) => log.route.push(args),
		msgprint: (m) => log.msg.push(m),
		datetime: {{ get_today: () => "2026-12-10" }},
	}},
}};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync({json.dumps(script)}, "utf8"), ctx);
const actions = {{}};
const frm = {{
	doc: {json.dumps(doc)},
	add_custom_button(label, fn, group) {{ log.buttons.push([label, group]); actions[label] = fn; }},
}};
(async () => {{
	for (const [dt, h] of handlers) if (dt === "Travel Request" && h.refresh) await h.refresh(frm);
	const click = {json.dumps(click)};
	if (click) await actions[click]();
	console.log(JSON.stringify(log));
}})();
"""
		return run_node(self, program)

	def test_buttons_only_on_submitted_request(self):
		draft = self.run_form({"name": "TR-1", "docstatus": 0, "employee": "E1"}, {}, None)
		self.assertEqual(draft["buttons"], [])
		submitted = self.run_form({"name": "TR-1", "docstatus": 1, "employee": "E1"}, {}, None)
		self.assertEqual(submitted["buttons"], [["Employee Advance", "Create"], ["Expense Claim", "Create"]])

	def test_new_advance_and_claim_from_the_request(self):
		doc = {
			"name": "TR-1",
			"docstatus": 1,
			"employee": "E1",
			"company": "C",
			"total_estimated_cost": 1500000,
		}
		advance = self.run_form(doc, {}, "Employee Advance")
		self.assertEqual(
			advance["new_doc"],
			[
				[
					"Employee Advance",
					{
						"employee": "E1",
						"company": "C",
						"travel_request": "TR-1",
						"purpose": "Advance for Travel: TR-1",
						"posting_date": "2026-12-10",
						"advance_amount": 1500000,
					},
				]
			],
		)
		claim = self.run_form(doc, {}, "Expense Claim")
		self.assertEqual(
			claim["new_doc"],
			[
				[
					"Expense Claim",
					{
						"employee": "E1",
						"company": "C",
						"travel_request": "TR-1",
						"posting_date": "2026-12-10",
						"remarks": "Expense from Travel Request: TR-1",
					},
				]
			],
		)

	def test_existing_document_is_opened_instead(self):
		doc = {"name": "TR-1", "docstatus": 1, "employee": "E1"}
		existing = {
			"Employee Advance": {"travel": "TR-1", "name": "EA-9"},
			"Expense Claim": {"travel": "TR-1", "name": "EC-9"},
		}
		for button, route in (("Employee Advance", "EA-9"), ("Expense Claim", "EC-9")):
			result = self.run_form(doc, existing, button)
			self.assertEqual((result["new_doc"], result["route"]), ([], [["Form", button, route]]))

	def test_missing_employee_is_reported(self):
		for button in ("Employee Advance", "Expense Claim"):
			result = self.run_form({"name": "TR-1", "docstatus": 1}, {}, button)
			self.assertEqual(
				(result["new_doc"], result["msg"]), ([], ["Missing Employee on Travel Request."])
			)


class TestExpenseClaimListScript(FrappeTestCase):
	def test_hooked_only_from_this_app(self):
		self.assertEqual(
			frappe.get_hooks("doctype_list_js", app_name="miyano_hrm").get("Expense Claim"), [EXPENSE_LIST]
		)
		self.assertEqual(frappe.get_hooks("doctype_list_js").get("Expense Claim"), [EXPENSE_LIST])

	def test_column_widths_merge_into_the_hrms_list_settings(self):
		"""Nạp script danh sách của `hrms` rồi của app: giữ `add_fields` của `hrms`, `onload` chèn CSS đúng một lần."""
		upstream = frappe.get_app_path("hrms", "hr", "doctype", "expense_claim", "expense_claim_list.js")
		ours = frappe.get_app_path("miyano_hrm", *EXPENSE_LIST.split("/"))
		program = f"""
const vm = require("vm"), fs = require("fs");
const head = [];
const ctx = {{
	frappe: {{ listview_settings: {{}} }},
	document: {{
		getElementById: (id) => head.find((s) => s.id === id) || null,
		createElement: (tag) => ({{ tag }}),
		head: {{ appendChild: (s) => head.push(s) }},
	}},
}};
vm.createContext(ctx);
for (const file of [{json.dumps(upstream)}, {json.dumps(ours)}]) vm.runInContext(fs.readFileSync(file, "utf8"), ctx);
const settings = ctx.frappe.listview_settings["Expense Claim"];
settings.onload({{}});
settings.onload({{}});
console.log(JSON.stringify({{
	add_fields: settings.add_fields,
	styles: head.map((s) => [s.tag, s.id]),
	css: head[0].textContent,
}}));
"""
		result = run_node(self, program)
		self.assertEqual(result["add_fields"], ["company"])
		self.assertEqual(result["styles"], [["style", "exp-col-width-css"]])
		self.assertIn(
			'div[id="page-List/Expense Claim/List"] .container { max-width: 1600px !important; }',
			result["css"],
		)

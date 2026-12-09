# Copyright (c) 2026, Miyano Việt Nam.
"""Giờ làm trên bảng điều khiển (Task 14): report, nguồn biểu đồ, biểu đồ, 3 number card, dashboard.

Các bản ghi này không phải DocType nên Frappe đồng bộ bằng thư mục của module (`sync_dashboards`:
`<module>_dashboard`, `dashboard_chart`, `number_card`; `sync_all`: `dashboard_chart_source`, `report`).
Test kiểm cái migrate dựa vào: bản ghi đã vào DB đúng module, đường dẫn hàm trỏ về `miyano_hrm` và gọi được.
"""

import os

import frappe
from frappe.tests.utils import FrappeTestCase

MODULE = "Miyano Timekeeping"
CARDS = {
	"Total Working Hours (This Month)": "get_total_working_hours_card",
	"Average Working Hours per Employee": "get_avg_working_hours_card",
	"Employees Under Target": "get_under_target_count_card",
}
CHART_SOURCES = ["Working Hours by Week", "Working Hours by Department"]


class TestWorkingHoursDashboard(FrappeTestCase):
	def test_records_live_in_the_miyano_timekeeping_module(self):
		for doctype, names in (
			("Number Card", CARDS),
			("Dashboard Chart", CHART_SOURCES),
			("Dashboard Chart Source", CHART_SOURCES),
			("Dashboard", ["Working Hours"]),
			("Report", ["Employee Working Hours"]),
		):
			for name in names:
				self.assertEqual(frappe.db.get_value(doctype, name, "module"), MODULE, (doctype, name))

	def test_number_card_methods_resolve_to_miyano_hrm(self):
		for name, fn in CARDS.items():
			method = frappe.db.get_value("Number Card", name, "method")
			self.assertEqual(method, f"miyano_hrm.miyano_timekeeping.working_hours.{fn}")
			self.assertTrue(callable(frappe.get_attr(method)))

	def test_chart_source_methods_resolve_to_miyano_hrm(self):
		for source in CHART_SOURCES:
			folder = frappe.scrub(source)
			js_path = frappe.get_app_path(
				"miyano_hrm", "miyano_timekeeping", "dashboard_chart_source", folder, f"{folder}.js"
			)
			with open(js_path) as f:
				js = f.read()
			dotted = f"miyano_hrm.miyano_timekeeping.dashboard_chart_source.{folder}.{folder}.get_data"
			self.assertIn(dotted, js)
			self.assertNotIn("hrms.", js)
			self.assertTrue(callable(frappe.get_attr(dotted)))

	def test_dashboard_links_its_cards_and_charts(self):
		dashboard = frappe.get_doc("Dashboard", "Working Hours")
		self.assertEqual({c.card for c in dashboard.cards}, set(CARDS))
		self.assertEqual({c.chart for c in dashboard.charts}, set(CHART_SOURCES))
		for chart in dashboard.charts:
			self.assertEqual(frappe.db.get_value("Dashboard Chart", chart.chart, "source"), chart.chart)

	def test_report_roles_match_the_fork(self):
		roles = {r.role for r in frappe.get_doc("Report", "Employee Working Hours").roles}
		self.assertEqual(roles, {"HR User", "HR Manager", "System Manager"})

	def test_dashboard_folder_follows_the_module_scrub(self):
		# `sync_dashboards` đọc `<module>/<module scrub>_dashboard`; tên thư mục sai thì dashboard không bao giờ vào DB.
		path = frappe.get_module_path(MODULE, f"{MODULE}_dashboard")
		self.assertTrue(os.path.isdir(path), path)

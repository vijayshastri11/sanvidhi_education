# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import cint, flt


def execute(filters=None):
	filters = frappe._dict(filters or {})
	if not filters.get("admission_cycle"):
		frappe.throw("Select an Admission Cycle.")
	return get_columns(), get_data(filters)


def get_columns():
	return [
		{"label": "Programme", "fieldname": "program", "fieldtype": "Link",
		 "options": "Program", "width": 220},
		{"label": "Category", "fieldname": "reservation_category", "fieldtype": "Link",
		 "options": "Reservation Category", "width": 130},
		{"label": "Lateral", "fieldname": "lateral_entry", "fieldtype": "Check", "width": 70},
		{"label": "Sanctioned", "fieldname": "sanctioned_seats", "fieldtype": "Int", "width": 100},
		{"label": "Allotted", "fieldname": "allotted_seats", "fieldtype": "Int", "width": 90},
		{"label": "Confirmed", "fieldname": "confirmed_seats", "fieldtype": "Int", "width": 100},
		{"label": "Vacant", "fieldname": "vacant_seats", "fieldtype": "Int", "width": 90},
		{"label": "Fill Rate", "fieldname": "fill_rate", "fieldtype": "Percent", "width": 110},
		{"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 130},
	]


def get_data(filters):
	conditions = {"parent": filters.admission_cycle}
	if filters.get("program"):
		conditions["program"] = filters.program

	rows = frappe.get_all(
		"Seat Matrix Entry",
		filters=conditions,
		fields=[
			"program", "reservation_category", "lateral_entry", "sanctioned_seats",
			"allotted_seats", "confirmed_seats", "vacant_seats",
		],
		order_by="program, reservation_category",
	)

	for row in rows:
		sanctioned = cint(row.sanctioned_seats) or 1
		row["fill_rate"] = flt(cint(row.confirmed_seats) * 100.0 / sanctioned, 2)
		if row["fill_rate"] >= 100:
			row["status"] = "Full"
		elif row["fill_rate"] >= 75:
			row["status"] = "Healthy"
		elif row["fill_rate"] >= 40:
			row["status"] = "Under-filled"
		else:
			row["status"] = "Critical"
	return rows

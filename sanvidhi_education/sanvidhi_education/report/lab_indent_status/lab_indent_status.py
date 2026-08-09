# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import date_diff, flt, today


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)


def get_columns():
	return [
		{"label": "Indent", "fieldname": "name", "fieldtype": "Link",
		 "options": "Lab Consumable Indent", "width": 150},
		{"label": "Laboratory", "fieldname": "laboratory", "fieldtype": "Link",
		 "options": "Laboratory", "width": 160},
		{"label": "Department", "fieldname": "department", "fieldtype": "Link",
		 "options": "Department", "width": 150},
		{"label": "Indent Date", "fieldname": "indent_date", "fieldtype": "Date", "width": 110},
		{"label": "Required By", "fieldname": "required_by", "fieldtype": "Date", "width": 110},
		{"label": "Value", "fieldname": "total_estimated_value", "fieldtype": "Currency",
		 "width": 130},
		{"label": "Status", "fieldname": "workflow_state", "fieldtype": "Data", "width": 150},
		{"label": "Material Request", "fieldname": "material_request", "fieldtype": "Link",
		 "options": "Material Request", "width": 160},
		{"label": "Purchase Order", "fieldname": "purchase_order", "fieldtype": "Link",
		 "options": "Purchase Order", "width": 150},
		{"label": "Ageing (days)", "fieldname": "ageing", "fieldtype": "Int", "width": 120},
	]


def get_data(filters):
	conditions = {"docstatus": ("<", 2)}
	for key in ("laboratory", "department", "workflow_state"):
		if filters.get(key):
			conditions[key] = filters.get(key)
	if filters.get("pending_only"):
		conditions["workflow_state"] = ("not in", ["Received", "Closed", "Rejected"])

	rows = frappe.get_all(
		"Lab Consumable Indent",
		filters=conditions,
		fields=[
			"name", "laboratory", "department", "indent_date", "required_by",
			"total_estimated_value", "workflow_state", "material_request", "purchase_order",
		],
		order_by="indent_date desc",
	)
	for row in rows:
		row["ageing"] = date_diff(today(), row.indent_date) if row.indent_date else 0
	return rows

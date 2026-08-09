# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)


def get_columns():
	return [
		{"label": "Record", "fieldname": "name", "fieldtype": "Link",
		 "options": "Faculty Development Record", "width": 150},
		{"label": "Instructor", "fieldname": "instructor", "fieldtype": "Link",
		 "options": "Instructor", "width": 130},
		{"label": "Name", "fieldname": "instructor_name", "fieldtype": "Data", "width": 170},
		{"label": "Department", "fieldname": "department", "fieldtype": "Link",
		 "options": "Department", "width": 140},
		{"label": "Type", "fieldname": "activity_type", "fieldtype": "Data", "width": 130},
		{"label": "Programme", "fieldname": "program_title", "fieldtype": "Data", "width": 250},
		{"label": "Organised By", "fieldname": "organised_by", "fieldtype": "Data", "width": 180},
		{"label": "From", "fieldname": "from_date", "fieldtype": "Date", "width": 100},
		{"label": "Days", "fieldname": "duration_days", "fieldtype": "Int", "width": 70},
		{"label": "Role", "fieldname": "role_in_program", "fieldtype": "Data", "width": 120},
		{"label": "API Score", "fieldname": "api_score", "fieldtype": "Float",
		 "precision": 2, "width": 100},
	]


def get_data(filters):
	conditions = {}
	for key in ("instructor", "department", "activity_type"):
		if filters.get(key):
			conditions[key] = filters.get(key)
	if filters.get("from_date") and filters.get("to_date"):
		conditions["from_date"] = ("between", [filters.from_date, filters.to_date])

	return frappe.get_all(
		"Faculty Development Record",
		filters=conditions,
		fields=[
			"name", "instructor", "instructor_name", "department", "activity_type",
			"program_title", "organised_by", "from_date", "duration_days",
			"role_in_program", "api_score",
		],
		order_by="from_date desc",
	)

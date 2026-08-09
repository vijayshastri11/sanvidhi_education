# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import flt


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)


def get_columns():
	return [
		{"label": "Instructor", "fieldname": "instructor", "fieldtype": "Link",
		 "options": "Instructor", "width": 160},
		{"label": "Name", "fieldname": "instructor_name", "fieldtype": "Data", "width": 180},
		{"label": "Department", "fieldname": "department", "fieldtype": "Link",
		 "options": "Department", "width": 150},
		{"label": "Designation", "fieldname": "designation", "fieldtype": "Link",
		 "options": "Designation", "width": 140},
		{"label": "Teaching", "fieldname": "teaching_hours", "fieldtype": "Float", "width": 90},
		{"label": "Practical", "fieldname": "practical_hours", "fieldtype": "Float", "width": 90},
		{"label": "Mentoring", "fieldname": "mentoring_hours", "fieldtype": "Float", "width": 95},
		{"label": "Weighted Hrs", "fieldname": "total_weighted_hours", "fieldtype": "Float",
		 "width": 120},
		{"label": "Norm Status", "fieldname": "norm_status", "fieldtype": "Data", "width": 190},
	]


def get_data(filters):
	conditions = {"docstatus": ("<", 2)}
	for key in ("academic_year", "academic_term", "department", "instructor"):
		if filters.get(key):
			conditions[key] = filters.get(key)

	return frappe.get_all(
		"Faculty Workload",
		filters=conditions,
		fields=[
			"instructor", "instructor_name", "department", "designation", "teaching_hours",
			"practical_hours", "mentoring_hours", "total_weighted_hours", "norm_status",
		],
		order_by="total_weighted_hours desc",
	)

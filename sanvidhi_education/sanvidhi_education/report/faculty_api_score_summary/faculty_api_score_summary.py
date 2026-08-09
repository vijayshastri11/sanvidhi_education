# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)


def get_columns():
	return [
		{"label": "Appraisal", "fieldname": "name", "fieldtype": "Link",
		 "options": "Faculty Self Appraisal", "width": 150},
		{"label": "Instructor", "fieldname": "instructor", "fieldtype": "Link",
		 "options": "Instructor", "width": 130},
		{"label": "Name", "fieldname": "instructor_name", "fieldtype": "Data", "width": 180},
		{"label": "Department", "fieldname": "department", "fieldtype": "Link",
		 "options": "Department", "width": 150},
		{"label": "Designation", "fieldname": "designation", "fieldtype": "Link",
		 "options": "Designation", "width": 140},
		{"label": "Teaching Hrs", "fieldname": "total_teaching_hours", "fieldtype": "Float",
		 "width": 110},
		{"label": "Result %", "fieldname": "average_result_percentage", "fieldtype": "Percent",
		 "width": 100},
		{"label": "Feedback", "fieldname": "average_feedback_score", "fieldtype": "Float",
		 "precision": 2, "width": 95},
		{"label": "Claimed", "fieldname": "self_claimed_score", "fieldtype": "Float",
		 "precision": 2, "width": 95},
		{"label": "Verified", "fieldname": "verified_score", "fieldtype": "Float",
		 "precision": 2, "width": 95},
		{"label": "Band", "fieldname": "performance_band", "fieldtype": "Data", "width": 140},
	]


def get_data(filters):
	conditions = {"docstatus": ("<", 2)}
	for key in ("academic_year", "department", "instructor"):
		if filters.get(key):
			conditions[key] = filters.get(key)

	return frappe.get_all(
		"Faculty Self Appraisal",
		filters=conditions,
		fields=[
			"name", "instructor", "instructor_name", "department", "designation",
			"total_teaching_hours", "average_result_percentage", "average_feedback_score",
			"self_claimed_score", "verified_score", "performance_band",
		],
		order_by="verified_score desc",
	)

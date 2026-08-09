# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)


def get_columns():
	return [
		{"label": "Student", "fieldname": "student", "fieldtype": "Link",
		 "options": "Student", "width": 120},
		{"label": "Name", "fieldname": "student_name", "fieldtype": "Data", "width": 180},
		{"label": "Programme", "fieldname": "program", "fieldtype": "Link",
		 "options": "Program", "width": 160},
		{"label": "Year", "fieldname": "academic_year", "fieldtype": "Link",
		 "options": "Academic Year", "width": 110},
		{"label": "Gross Fee", "fieldname": "gross_fee", "fieldtype": "Currency", "width": 120},
		{"label": "Concession Scheme", "fieldname": "concession_scheme", "fieldtype": "Link",
		 "options": "Concession Scheme", "width": 170},
		{"label": "Concession", "fieldname": "concession_amount", "fieldtype": "Currency",
		 "width": 120},
		{"label": "Scholarship Scheme", "fieldname": "scholarship_scheme", "fieldtype": "Link",
		 "options": "Scholarship Scheme", "width": 180},
		{"label": "Scholarship", "fieldname": "scholarship_amount", "fieldtype": "Currency",
		 "width": 120},
		{"label": "Total Relief", "fieldname": "total_relief", "fieldtype": "Currency",
		 "width": 130},
		{"label": "Net Payable", "fieldname": "net_payable", "fieldtype": "Currency",
		 "width": 130},
	]


def get_data(filters):
	conditions = {"docstatus": 1, "total_relief": (">", 0)}
	for key in ("program", "academic_year", "concession_scheme", "scholarship_scheme"):
		if filters.get(key):
			conditions[key] = filters.get(key)

	return frappe.get_all(
		"Fee Assignment",
		filters=conditions,
		fields=[
			"student", "student_name", "program", "academic_year", "gross_fee",
			"concession_scheme", "concession_amount", "scholarship_scheme",
			"scholarship_amount", "total_relief", "net_payable",
		],
		order_by="program, student_name",
	)

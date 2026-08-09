# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe


def execute(filters=None):
	filters = frappe._dict(filters or {})
	if not filters.get("examination_event"):
		frappe.throw("Select an Examination Event.")
	return get_columns(), get_data(filters)


def get_columns():
	return [
		{"label": "Hall Ticket", "fieldname": "name", "fieldtype": "Link",
		 "options": "Hall Ticket", "width": 150},
		{"label": "Student", "fieldname": "student", "fieldtype": "Link",
		 "options": "Student", "width": 120},
		{"label": "Name", "fieldname": "student_name", "fieldtype": "Data", "width": 190},
		{"label": "Programme", "fieldname": "program", "fieldtype": "Link",
		 "options": "Program", "width": 160},
		{"label": "Attendance %", "fieldname": "attendance_percentage",
		 "fieldtype": "Percent", "width": 120},
		{"label": "Dues", "fieldname": "outstanding_dues", "fieldtype": "Currency", "width": 110},
		{"label": "Eligibility", "fieldname": "eligibility_status", "fieldtype": "Data",
		 "width": 180},
		{"label": "Condonation", "fieldname": "condonation_granted", "fieldtype": "Check",
		 "width": 110},
		{"label": "Status", "fieldname": "docstatus_label", "fieldtype": "Data", "width": 100},
	]


def get_data(filters):
	conditions = {"examination_event": filters.examination_event, "docstatus": ("<", 2)}
	if filters.get("eligibility_status"):
		conditions["eligibility_status"] = filters.eligibility_status

	rows = frappe.get_all(
		"Hall Ticket",
		filters=conditions,
		fields=[
			"name", "student", "student_name", "program", "attendance_percentage",
			"outstanding_dues", "eligibility_status", "condonation_granted", "docstatus",
		],
		order_by="eligibility_status, student_name",
	)
	for row in rows:
		row["docstatus_label"] = "Issued" if row.docstatus == 1 else "Draft"
	return rows

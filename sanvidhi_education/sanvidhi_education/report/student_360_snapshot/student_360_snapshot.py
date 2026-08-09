# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import cint, flt

from sanvidhi_education.utils.academics import get_attendance_percentage, get_outstanding_dues


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)


def get_columns():
	return [
		{"label": "Student", "fieldname": "student", "fieldtype": "Link",
		 "options": "Student", "width": 120},
		{"label": "Name", "fieldname": "student_name", "fieldtype": "Data", "width": 190},
		{"label": "Roll No", "fieldname": "roll_number", "fieldtype": "Data", "width": 100},
		{"label": "Programme", "fieldname": "program", "fieldtype": "Link",
		 "options": "Program", "width": 170},
		{"label": "Attendance %", "fieldname": "attendance_percentage", "fieldtype": "Percent",
		 "width": 120},
		{"label": "Last SGPA", "fieldname": "sgpa", "fieldtype": "Float",
		 "precision": 3, "width": 100},
		{"label": "CGPA", "fieldname": "cgpa", "fieldtype": "Float",
		 "precision": 3, "width": 90},
		{"label": "Backlogs", "fieldname": "backlog_count", "fieldtype": "Int", "width": 90},
		{"label": "Net Fee", "fieldname": "net_payable", "fieldtype": "Currency", "width": 120},
		{"label": "Outstanding", "fieldname": "outstanding", "fieldtype": "Currency",
		 "width": 130},
		{"label": "Relief", "fieldname": "total_relief", "fieldtype": "Currency", "width": 110},
		{"label": "Mentor", "fieldname": "mentor", "fieldtype": "Link",
		 "options": "Instructor", "width": 130},
		{"label": "Risk", "fieldname": "risk_flag", "fieldtype": "Data", "width": 200},
	]


def get_data(filters):
	enrollment_filters = {"docstatus": 1}
	for key in ("program", "academic_year", "student"):
		if filters.get(key):
			enrollment_filters[key] = filters.get(key)

	enrollments = frappe.get_all(
		"Program Enrollment",
		filters=enrollment_filters,
		fields=["student", "student_name", "program", "academic_year"],
		order_by="student_name",
		limit_page_length=cint(filters.get("limit")) or 500,
	)

	rows = []
	for enrollment in enrollments:
		row = frappe._dict(enrollment)
		row.attendance_percentage = get_attendance_percentage(
			row.student, row.academic_year
		)
		row.outstanding = get_outstanding_dues(row.student, row.academic_year)

		result = frappe.db.get_value(
			"Student Result",
			{"student": row.student, "docstatus": 1},
			["sgpa", "cgpa", "backlog_count", "roll_number"],
			order_by="semester desc",
			as_dict=True,
		)
		if result:
			row.update(result)

		assignment = frappe.db.get_value(
			"Fee Assignment",
			{"student": row.student, "academic_year": row.academic_year, "docstatus": 1},
			["net_payable", "total_relief"],
			as_dict=True,
		)
		if assignment:
			row.update(assignment)

		row.mentor = frappe.db.get_value(
			"Student Mentor Log",
			{"student": row.student},
			"mentor",
			order_by="creation desc",
		)
		row.risk_flag = risk(row)
		rows.append(row)

	if filters.get("at_risk_only"):
		rows = [r for r in rows if r.risk_flag != "-"]
	return rows


def risk(row):
	flags = []
	threshold = flt(frappe.db.get_single_value(
		"Sanvidhi Education Settings", "min_attendance_percentage"
	)) or 75
	if flt(row.attendance_percentage) and flt(row.attendance_percentage) < threshold:
		flags.append("Attendance")
	if cint(row.backlog_count) >= 2:
		flags.append("Backlogs")
	if flt(row.outstanding) > 0:
		flags.append("Fee Dues")
	return ", ".join(flags) if flags else "-"

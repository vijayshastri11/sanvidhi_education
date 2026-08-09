# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)


def get_columns():
	return [
		{"label": "Student", "fieldname": "student", "fieldtype": "Link",
		 "options": "Student", "width": 130},
		{"label": "Name", "fieldname": "student_name", "fieldtype": "Data", "width": 190},
		{"label": "Roll No", "fieldname": "roll_number", "fieldtype": "Data", "width": 100},
		{"label": "Programme", "fieldname": "program", "fieldtype": "Link",
		 "options": "Program", "width": 170},
		{"label": "Sem", "fieldname": "semester", "fieldtype": "Int", "width": 60},
		{"label": "Course", "fieldname": "course", "fieldtype": "Link",
		 "options": "Course", "width": 130},
		{"label": "Course Name", "fieldname": "course_name", "fieldtype": "Data", "width": 200},
		{"label": "Marks", "fieldname": "total_marks", "fieldtype": "Float", "width": 80},
		{"label": "Grade", "fieldname": "grade", "fieldtype": "Data", "width": 70},
		{"label": "Attempts", "fieldname": "attempt_number", "fieldtype": "Int", "width": 90},
	]


def get_data(filters):
	conditions, values = ["r.docstatus = 1", "c.course_status = 'Fail'"], {}
	for key, column in (
		("program", "r.program"),
		("academic_year", "r.academic_year"),
		("student", "r.student"),
		("semester", "r.semester"),
	):
		if filters.get(key):
			conditions.append(f"{column} = %({key})s")
			values[key] = filters.get(key)

	return frappe.db.sql(
		f"""
		select r.student, r.student_name, r.roll_number, r.program, r.semester,
		       c.course, c.course_name, c.total_marks, c.grade, c.attempt_number
		from `tabStudent Result Course` c
		inner join `tabStudent Result` r on r.name = c.parent
		where {" and ".join(conditions)}
		order by r.program, r.semester, r.student_name
		""",
		values,
		as_dict=True,
	)

# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import cint, flt


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)


def get_columns():
	return [
		{"label": "Course", "fieldname": "course", "fieldtype": "Link",
		 "options": "Course", "width": 130},
		{"label": "Course Name", "fieldname": "course_name", "fieldtype": "Data", "width": 200},
		{"label": "CO", "fieldname": "co_code", "fieldtype": "Data", "width": 70},
		{"label": "Assessed", "fieldname": "students_assessed", "fieldtype": "Int", "width": 90},
		{"label": "Above Threshold", "fieldname": "students_above_threshold",
		 "fieldtype": "Int", "width": 130},
		{"label": "Direct %", "fieldname": "direct_percentage", "fieldtype": "Float",
		 "precision": 2, "width": 90},
		{"label": "Direct", "fieldname": "direct_attainment", "fieldtype": "Float",
		 "precision": 2, "width": 80},
		{"label": "Indirect", "fieldname": "indirect_attainment", "fieldtype": "Float",
		 "precision": 2, "width": 85},
		{"label": "Final", "fieldname": "final_attainment", "fieldtype": "Float",
		 "precision": 2, "width": 80},
		{"label": "Target", "fieldname": "target_level", "fieldtype": "Float",
		 "precision": 2, "width": 80},
		{"label": "Met", "fieldname": "target_met", "fieldtype": "Check", "width": 60},
	]


def get_data(filters):
	conditions, values = ["a.docstatus = 1"], {}
	for key, column in (
		("program", "a.program"),
		("academic_year", "a.academic_year"),
		("course", "a.course"),
	):
		if filters.get(key):
			conditions.append(f"{column} = %({key})s")
			values[key] = filters.get(key)

	rows = frappe.db.sql(
		f"""
		select a.course, a.course_name, d.co_code, d.students_assessed,
		       d.students_above_threshold, d.direct_percentage, d.direct_attainment,
		       d.indirect_attainment, d.final_attainment, d.target_level, d.target_met
		from `tabCO Attainment Detail` d
		inner join `tabCO Attainment` a on a.name = d.parent
		where {" and ".join(conditions)}
		order by a.course, d.co_code
		""",
		values,
		as_dict=True,
	)
	if filters.get("only_gaps"):
		rows = [r for r in rows if not cint(r.target_met)]
	return rows

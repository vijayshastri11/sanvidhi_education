# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import flt


def execute(filters=None):
	filters = frappe._dict(filters or {})
	data = get_data(filters)
	return get_columns(), data, None, get_chart(data)


def get_columns():
	return [
		{"label": "Programme", "fieldname": "program", "fieldtype": "Link",
		 "options": "Program", "width": 200},
		{"label": "Semester", "fieldname": "semester", "fieldtype": "Int", "width": 90},
		{"label": "Appeared", "fieldname": "appeared", "fieldtype": "Int", "width": 90},
		{"label": "Passed", "fieldname": "passed", "fieldtype": "Int", "width": 80},
		{"label": "ATKT", "fieldname": "atkt", "fieldtype": "Int", "width": 80},
		{"label": "Failed", "fieldname": "failed", "fieldtype": "Int", "width": 80},
		{"label": "Pass %", "fieldname": "pass_percentage", "fieldtype": "Percent", "width": 100},
		{"label": "Avg SGPA", "fieldname": "average_sgpa", "fieldtype": "Float",
		 "precision": 3, "width": 100},
		{"label": "Highest SGPA", "fieldname": "highest_sgpa", "fieldtype": "Float",
		 "precision": 3, "width": 120},
	]


def get_data(filters):
	conditions, values = ["docstatus = 1"], {}
	for key in ("program", "academic_year", "academic_term", "semester"):
		if filters.get(key):
			conditions.append(f"{key} = %({key})s")
			values[key] = filters.get(key)

	return frappe.db.sql(
		f"""
		select program, semester,
			count(name) as appeared,
			sum(case when result_status = 'Pass' then 1 else 0 end) as passed,
			sum(case when result_status = 'ATKT / Backlog' then 1 else 0 end) as atkt,
			sum(case when result_status = 'Fail' then 1 else 0 end) as failed,
			round(sum(case when result_status = 'Pass' then 1 else 0 end) * 100.0
			      / count(name), 2) as pass_percentage,
			round(avg(sgpa), 3) as average_sgpa,
			round(max(sgpa), 3) as highest_sgpa
		from `tabStudent Result`
		where {" and ".join(conditions)}
		group by program, semester
		order by program, semester
		""",
		values,
		as_dict=True,
	)


def get_chart(data):
	if not data:
		return None
	return {
		"data": {
			"labels": [f"{d.program} S{d.semester}" for d in data],
			"datasets": [{"name": "Pass %", "values": [flt(d.pass_percentage) for d in data]}],
		},
		"type": "bar",
		"colors": ["#1e3a8a"],
	}

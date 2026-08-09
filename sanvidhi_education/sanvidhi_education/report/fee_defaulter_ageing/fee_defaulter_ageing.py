# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import flt, getdate, today

BUCKETS = [(0, 30), (31, 60), (61, 90), (91, 180), (181, 100000)]
LABELS = ["0-30", "31-60", "61-90", "91-180", "180+"]


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)


def get_columns():
	columns = [
		{"label": "Student", "fieldname": "student", "fieldtype": "Link",
		 "options": "Student", "width": 120},
		{"label": "Name", "fieldname": "student_name", "fieldtype": "Data", "width": 190},
		{"label": "Programme", "fieldname": "program", "fieldtype": "Link",
		 "options": "Program", "width": 160},
		{"label": "Fee Assignment", "fieldname": "fee_assignment", "fieldtype": "Link",
		 "options": "Fee Assignment", "width": 150},
	]
	for label in LABELS:
		columns.append(
			{"label": f"{label} days", "fieldname": frappe.scrub(label), "fieldtype": "Currency",
			 "width": 110}
		)
	columns += [
		{"label": "Late Fee", "fieldname": "late_fee", "fieldtype": "Currency", "width": 110},
		{"label": "Total Outstanding", "fieldname": "total", "fieldtype": "Currency",
		 "width": 150},
	]
	return columns


def get_data(filters):
	conditions, values = ["a.docstatus = 1", "i.outstanding > 0"], {}
	for key, column in (
		("program", "a.program"),
		("academic_year", "a.academic_year"),
		("company", "a.company"),
	):
		if filters.get(key):
			conditions.append(f"{column} = %({key})s")
			values[key] = filters.get(key)

	rows = frappe.db.sql(
		f"""
		select a.name as fee_assignment, a.student, a.student_name, a.program,
		       i.due_date, i.outstanding, i.late_fee
		from `tabFee Assignment Instalment` i
		inner join `tabFee Assignment` a on a.name = i.parent
		where {" and ".join(conditions)}
		order by a.student_name
		""",
		values,
		as_dict=True,
	)

	grouped = {}
	for row in rows:
		key = row.fee_assignment
		entry = grouped.setdefault(
			key,
			{
				"student": row.student,
				"student_name": row.student_name,
				"program": row.program,
				"fee_assignment": key,
				"late_fee": 0.0,
				"total": 0.0,
				**{frappe.scrub(label): 0.0 for label in LABELS},
			},
		)
		days = (getdate(today()) - getdate(row.due_date)).days if row.due_date else 0
		bucket = LABELS[-1]
		for index, (low, high) in enumerate(BUCKETS):
			if low <= max(days, 0) <= high:
				bucket = LABELS[index]
				break
		entry[frappe.scrub(bucket)] += flt(row.outstanding)
		entry["late_fee"] += flt(row.late_fee)
		entry["total"] += flt(row.outstanding) + flt(row.late_fee)

	data = sorted(grouped.values(), key=lambda r: -r["total"])
	if filters.get("minimum_outstanding"):
		data = [r for r in data if r["total"] >= flt(filters.minimum_outstanding)]
	return data

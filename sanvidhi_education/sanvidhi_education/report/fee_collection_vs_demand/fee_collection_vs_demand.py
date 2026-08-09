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
		{"label": "Year", "fieldname": "year_of_study", "fieldtype": "Int", "width": 70},
		{"label": "Students", "fieldname": "students", "fieldtype": "Int", "width": 90},
		{"label": "Gross Demand", "fieldname": "gross_fee", "fieldtype": "Currency", "width": 140},
		{"label": "Relief", "fieldname": "total_relief", "fieldtype": "Currency", "width": 130},
		{"label": "Net Demand", "fieldname": "net_payable", "fieldtype": "Currency", "width": 140},
		{"label": "Collected", "fieldname": "total_paid", "fieldtype": "Currency", "width": 140},
		{"label": "Outstanding", "fieldname": "outstanding_amount", "fieldtype": "Currency",
		 "width": 140},
		{"label": "Collection %", "fieldname": "collection_percentage", "fieldtype": "Percent",
		 "width": 120},
	]


def get_data(filters):
	conditions, values = ["docstatus = 1"], {}
	for key in ("program", "academic_year", "company"):
		if filters.get(key):
			conditions.append(f"{key} = %({key})s")
			values[key] = filters.get(key)

	rows = frappe.db.sql(
		f"""
		select program, year_of_study, count(name) as students,
		       sum(gross_fee) as gross_fee, sum(total_relief) as total_relief,
		       sum(net_payable) as net_payable, sum(total_paid) as total_paid,
		       sum(outstanding_amount) as outstanding_amount
		from `tabFee Assignment`
		where {" and ".join(conditions)}
		group by program, year_of_study
		order by program, year_of_study
		""",
		values,
		as_dict=True,
	)
	for row in rows:
		row["collection_percentage"] = (
			flt(flt(row.total_paid) * 100.0 / flt(row.net_payable), 2)
			if flt(row.net_payable)
			else 0
		)
	return rows


def get_chart(data):
	if not data:
		return None
	labels = [f"{d.program} Y{d.year_of_study}" for d in data]
	return {
		"data": {
			"labels": labels,
			"datasets": [
				{"name": "Demand", "values": [flt(d.net_payable) for d in data]},
				{"name": "Collected", "values": [flt(d.total_paid) for d in data]},
			],
		},
		"type": "bar",
	}

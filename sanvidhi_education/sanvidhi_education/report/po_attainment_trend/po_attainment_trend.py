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
		{"label": "Academic Year", "fieldname": "academic_year", "fieldtype": "Link",
		 "options": "Academic Year", "width": 140},
		{"label": "Programme", "fieldname": "program", "fieldtype": "Link",
		 "options": "Program", "width": 180},
		{"label": "PO", "fieldname": "po_code", "fieldtype": "Data", "width": 80},
		{"label": "Attainment", "fieldname": "attainment_level", "fieldtype": "Float",
		 "precision": 2, "width": 110},
		{"label": "Target", "fieldname": "target_level", "fieldtype": "Float",
		 "precision": 2, "width": 90},
		{"label": "Met", "fieldname": "target_met", "fieldtype": "Check", "width": 60},
		{"label": "Gap", "fieldname": "gap", "fieldtype": "Float", "precision": 2, "width": 90},
	]


def get_data(filters):
	conditions, values = ["a.docstatus = 1"], {}
	for key, column in (("program", "a.program"), ("academic_year", "a.academic_year")):
		if filters.get(key):
			conditions.append(f"{column} = %({key})s")
			values[key] = filters.get(key)

	rows = frappe.db.sql(
		f"""
		select a.academic_year, a.program, d.po_code, d.attainment_level,
		       d.target_level, d.target_met
		from `tabPO Attainment Detail` d
		inner join `tabPO Attainment` a on a.name = d.parent
		where {" and ".join(conditions)}
		order by a.academic_year, d.po_code
		""",
		values,
		as_dict=True,
	)
	for row in rows:
		row["gap"] = flt(flt(row.target_level) - flt(row.attainment_level), 2)
	return rows


def get_chart(data):
	if not data:
		return None
	codes = sorted({d.po_code for d in data})
	years = sorted({d.academic_year for d in data})
	datasets = []
	for year in years:
		lookup = {d.po_code: flt(d.attainment_level) for d in data if d.academic_year == year}
		datasets.append({"name": year, "values": [lookup.get(c, 0) for c in codes]})
	return {"data": {"labels": codes, "datasets": datasets}, "type": "line"}

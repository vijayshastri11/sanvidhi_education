# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import flt

STAGES = [
	("Enquiries", "Admission Enquiry", None),
	("Applications", "Admission Application", None),
	("Verified", "Admission Application", "Verified"),
	("Allotted", "Admission Application", "Allotted"),
	("Admitted", "Admission Confirmation", None),
]


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)


def get_columns():
	return [
		{"label": "Stage", "fieldname": "stage", "fieldtype": "Data", "width": 200},
		{"label": "Count", "fieldname": "count", "fieldtype": "Int", "width": 100},
		{"label": "Conversion from Previous", "fieldname": "step_conversion",
		 "fieldtype": "Percent", "width": 190},
		{"label": "Conversion from Enquiry", "fieldname": "overall_conversion",
		 "fieldtype": "Percent", "width": 190},
		{"label": "Drop-off", "fieldname": "dropoff", "fieldtype": "Int", "width": 100},
	]


def get_data(filters):
	rows, previous, first = [], None, None

	for label, doctype, status in STAGES:
		conditions = base_conditions(filters, doctype)
		if status:
			conditions["application_status"] = status
		if doctype == "Admission Application" and not status:
			conditions["docstatus"] = 1
		count = frappe.db.count(doctype, conditions)

		if first is None:
			first = count
		rows.append(
			{
				"stage": label,
				"count": count,
				"step_conversion": flt(count * 100.0 / previous, 2) if previous else 100.0,
				"overall_conversion": flt(count * 100.0 / first, 2) if first else 0,
				"dropoff": (previous - count) if previous is not None else 0,
			}
		)
		previous = count

	return rows


def base_conditions(filters, doctype):
	conditions = {}
	if filters.get("admission_cycle"):
		conditions["admission_cycle"] = filters.admission_cycle
	if filters.get("from_date") and filters.get("to_date"):
		field = {
			"Admission Enquiry": "enquiry_date",
			"Admission Application": "application_date",
			"Admission Confirmation": "confirmation_date",
		}[doctype]
		conditions[field] = ("between", [filters.from_date, filters.to_date])
	if doctype == "Admission Confirmation":
		conditions["docstatus"] = 1
	return conditions

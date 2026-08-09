# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)


def get_columns():
	return [
		{"label": "Framework", "fieldname": "framework", "fieldtype": "Data", "width": 110},
		{"label": "Criterion", "fieldname": "criterion_number", "fieldtype": "Data", "width": 110},
		{"label": "Title", "fieldname": "title", "fieldtype": "Data", "width": 300},
		{"label": "Weightage", "fieldname": "weightage", "fieldtype": "Float", "width": 100},
		{"label": "Evidence Count", "fieldname": "evidence_count", "fieldtype": "Int",
		 "width": 130},
		{"label": "Verified", "fieldname": "verified_count", "fieldtype": "Int", "width": 90},
		{"label": "Readiness", "fieldname": "readiness", "fieldtype": "Data", "width": 130},
		{"label": "Data Source", "fieldname": "data_source", "fieldtype": "Data", "width": 260},
	]


def get_data(filters):
	conditions = {}
	if filters.get("framework"):
		conditions["framework"] = filters.framework

	criteria = frappe.get_all(
		"Accreditation Criterion",
		filters=conditions,
		fields=["name", "framework", "criterion_number", "title", "weightage", "data_source"],
		order_by="framework, criterion_number",
	)

	evidence_filters = {}
	if filters.get("academic_year"):
		evidence_filters["academic_year"] = filters.academic_year

	for row in criteria:
		base = dict(evidence_filters, accreditation_criterion=row.name)
		row["evidence_count"] = frappe.db.count("Accreditation Evidence", base)
		row["verified_count"] = frappe.db.count(
			"Accreditation Evidence", dict(base, status="Verified")
		)
		if row["verified_count"]:
			row["readiness"] = "Ready"
		elif row["evidence_count"]:
			row["readiness"] = "Evidence Pending Review"
		else:
			row["readiness"] = "Not Started"
	return criteria

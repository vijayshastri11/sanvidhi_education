# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import date_diff, flt, getdate, today


def execute(filters=None):
	filters = frappe._dict(filters or {})
	data = get_data(filters)
	return get_columns(), data, get_message(data), get_chart(data)


def get_columns():
	return [
		{"label": "Request", "fieldname": "name", "fieldtype": "Link",
		 "options": "Certificate Request", "width": 150},
		{"label": "Certificate Type", "fieldname": "certificate_type", "fieldtype": "Link",
		 "options": "Certificate Type", "width": 170},
		{"label": "Student", "fieldname": "student", "fieldtype": "Link",
		 "options": "Student", "width": 120},
		{"label": "Name", "fieldname": "student_name", "fieldtype": "Data", "width": 180},
		{"label": "Requested", "fieldname": "request_date", "fieldtype": "Date", "width": 110},
		{"label": "Due On", "fieldname": "due_on", "fieldtype": "Date", "width": 110},
		{"label": "Issued On", "fieldname": "issued_on", "fieldtype": "Date", "width": 110},
		{"label": "Turnaround", "fieldname": "turnaround_days", "fieldtype": "Int", "width": 110},
		{"label": "SLA", "fieldname": "sla_status", "fieldtype": "Data", "width": 130},
		{"label": "Ageing", "fieldname": "ageing_days", "fieldtype": "Int", "width": 90},
		{"label": "Stage", "fieldname": "workflow_state", "fieldtype": "Data", "width": 150},
		{"label": "Certificate", "fieldname": "issued_certificate", "fieldtype": "Link",
		 "options": "Issued Certificate", "width": 150},
	]


def get_data(filters):
	conditions = {"docstatus": ("<", 2)}
	for key in ("certificate_type", "student", "workflow_state"):
		if filters.get(key):
			conditions[key] = filters.get(key)
	if filters.get("from_date") and filters.get("to_date"):
		conditions["request_date"] = ("between", [filters.from_date, filters.to_date])
	if filters.get("pending_only"):
		conditions["workflow_state"] = ("not in", ["Issued", "Rejected", "Cancelled"])

	rows = frappe.get_all(
		"Certificate Request",
		filters=conditions,
		fields=[
			"name", "certificate_type", "student", "student_name", "request_date",
			"due_on", "issued_on", "workflow_state", "issued_certificate",
		],
		order_by="request_date desc",
	)

	for row in rows:
		closed = row.issued_on
		reference = closed or today()
		row["turnaround_days"] = (
			date_diff(reference, row.request_date) if row.request_date else 0
		)
		row["ageing_days"] = 0 if closed else row["turnaround_days"]

		if not row.due_on:
			row["sla_status"] = "No SLA Set"
		elif closed:
			row["sla_status"] = (
				"Met" if getdate(closed) <= getdate(row.due_on) else "Breached"
			)
		elif getdate(today()) > getdate(row.due_on):
			row["sla_status"] = "Overdue"
		else:
			row["sla_status"] = "In Progress"

	return rows


def get_message(data):
	if not data:
		return None
	closed = [r for r in data if r["sla_status"] in ("Met", "Breached")]
	met = sum(1 for r in closed if r["sla_status"] == "Met")
	overdue = sum(1 for r in data if r["sla_status"] == "Overdue")
	compliance = flt(met * 100.0 / len(closed), 1) if closed else 0
	return (
		f"<b>{compliance}%</b> of closed requests met their SLA "
		f"({met} of {len(closed)}). <b>{overdue}</b> open requests are past due."
	)


def get_chart(data):
	if not data:
		return None
	buckets = {}
	for row in data:
		buckets[row["sla_status"]] = buckets.get(row["sla_status"], 0) + 1
	labels = list(buckets.keys())
	return {
		"data": {
			"labels": labels,
			"datasets": [{"name": "Requests", "values": [buckets[k] for k in labels]}],
		},
		"type": "percentage",
	}

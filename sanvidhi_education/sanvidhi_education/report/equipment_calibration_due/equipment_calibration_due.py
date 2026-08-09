# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import add_days, date_diff, today


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)


def get_columns():
	return [
		{"label": "Equipment", "fieldname": "name", "fieldtype": "Link",
		 "options": "Lab Equipment", "width": 150},
		{"label": "Equipment Name", "fieldname": "equipment_name", "fieldtype": "Data",
		 "width": 220},
		{"label": "Laboratory", "fieldname": "laboratory", "fieldtype": "Link",
		 "options": "Laboratory", "width": 160},
		{"label": "Asset", "fieldname": "asset", "fieldtype": "Link", "options": "Asset",
		 "width": 130},
		{"label": "Last Calibration", "fieldname": "last_calibration_date", "fieldtype": "Date",
		 "width": 140},
		{"label": "Next Due", "fieldname": "next_calibration_date", "fieldtype": "Date",
		 "width": 120},
		{"label": "Days to Due", "fieldname": "days_to_due", "fieldtype": "Int", "width": 110},
		{"label": "AMC Expiry", "fieldname": "amc_expiry", "fieldtype": "Date", "width": 120},
		{"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 140},
	]


def get_data(filters):
	horizon = int(filters.get("days_ahead") or 60)
	conditions = {
		"requires_calibration": 1,
		"status": ("not in", ["Condemned", "Disposed"]),
		"next_calibration_date": ("<=", add_days(today(), horizon)),
	}
	if filters.get("laboratory"):
		conditions["laboratory"] = filters.laboratory

	rows = frappe.get_all(
		"Lab Equipment",
		filters=conditions,
		fields=[
			"name", "equipment_name", "laboratory", "asset", "last_calibration_date",
			"next_calibration_date", "amc_expiry", "status",
		],
		order_by="next_calibration_date asc",
	)
	for row in rows:
		row["days_to_due"] = (
			date_diff(row.next_calibration_date, today()) if row.next_calibration_date else 0
		)
	return rows

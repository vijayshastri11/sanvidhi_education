# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)


def get_columns():
	return [
		{"label": "Clash Type", "fieldname": "clash_type", "fieldtype": "Data", "width": 120},
		{"label": "Resource", "fieldname": "resource", "fieldtype": "Data", "width": 190},
		{"label": "Day", "fieldname": "day", "fieldtype": "Data", "width": 110},
		{"label": "Slot", "fieldname": "time_slot", "fieldtype": "Link",
		 "options": "Academic Time Slot", "width": 110},
		{"label": "Plan A", "fieldname": "plan_a", "fieldtype": "Link",
		 "options": "Timetable Plan", "width": 160},
		{"label": "Plan B", "fieldname": "plan_b", "fieldtype": "Link",
		 "options": "Timetable Plan", "width": 160},
		{"label": "Courses", "fieldname": "courses", "fieldtype": "Data", "width": 230},
	]


def get_data(filters):
	conditions, values = ["p.docstatus = 1", "p.status in ('Published', 'Revised')"], {}
	if filters.get("academic_year"):
		conditions.append("p.academic_year = %(academic_year)s")
		values["academic_year"] = filters.academic_year

	where = " and ".join(conditions)
	rows = []
	for field, label in (("instructor", "Instructor"), ("room", "Room")):
		rows += frappe.db.sql(
			f"""
			select '{label}' as clash_type, a.{field} as resource, a.day, a.time_slot,
			       a.parent as plan_a, b.parent as plan_b,
			       concat(ifnull(a.course, '-'), ' / ', ifnull(b.course, '-')) as courses
			from `tabTimetable Slot` a
			inner join `tabTimetable Slot` b
				on a.day = b.day and a.time_slot = b.time_slot
				and a.{field} = b.{field} and a.parent < b.parent
			inner join `tabTimetable Plan` p on p.name = a.parent
			inner join `tabTimetable Plan` q on q.name = b.parent
			where {where} and q.docstatus = 1 and a.{field} is not null and a.{field} != ''
			""",
			values,
			as_dict=True,
		)
	return rows

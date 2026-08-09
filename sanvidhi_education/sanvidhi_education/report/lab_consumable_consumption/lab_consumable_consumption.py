# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_data(filters)


def get_columns():
	return [
		{"label": "Laboratory", "fieldname": "laboratory", "fieldtype": "Link",
		 "options": "Laboratory", "width": 170},
		{"label": "Item", "fieldname": "item_code", "fieldtype": "Link",
		 "options": "Item", "width": 150},
		{"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 220},
		{"label": "Issued Qty", "fieldname": "quantity", "fieldtype": "Float", "width": 110},
		{"label": "Returned", "fieldname": "returned_quantity", "fieldtype": "Float",
		 "width": 100},
		{"label": "Net Qty", "fieldname": "net_quantity", "fieldtype": "Float", "width": 100},
		{"label": "UOM", "fieldname": "uom", "fieldtype": "Link", "options": "UOM", "width": 80},
		{"label": "Value", "fieldname": "amount", "fieldtype": "Currency", "width": 130},
		{"label": "Issues", "fieldname": "issue_count", "fieldtype": "Int", "width": 80},
	]


def get_data(filters):
	conditions, values = ["i.docstatus = 1"], {}
	if filters.get("laboratory"):
		conditions.append("i.laboratory = %(laboratory)s")
		values["laboratory"] = filters.laboratory
	if filters.get("from_date") and filters.get("to_date"):
		conditions.append("i.issue_date between %(from_date)s and %(to_date)s")
		values["from_date"] = filters.from_date
		values["to_date"] = filters.to_date

	return frappe.db.sql(
		f"""
		select i.laboratory, d.item_code, d.item_name, d.uom,
		       sum(d.quantity) as quantity,
		       sum(ifnull(d.returned_quantity, 0)) as returned_quantity,
		       sum(d.quantity) - sum(ifnull(d.returned_quantity, 0)) as net_quantity,
		       sum(d.amount) as amount, count(distinct i.name) as issue_count
		from `tabLab Issue Item` d
		inner join `tabLab Consumable Issue` i on i.name = d.parent
		where {" and ".join(conditions)}
		group by i.laboratory, d.item_code
		order by sum(d.amount) desc
		""",
		values,
		as_dict=True,
	)

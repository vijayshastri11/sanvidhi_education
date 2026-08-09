# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

"""Keeps a Lab Consumable Indent in step with the Buying documents it spawned."""

import frappe


def on_material_request(doc, method=None):
	indent = frappe.db.get_value(
		"Lab Consumable Indent", {"material_request": doc.name}, "name"
	)
	if indent:
		frappe.db.set_value("Lab Consumable Indent", indent, "workflow_state", "Material Requested")


def on_purchase_order(doc, method=None):
	for indent in indents_behind(doc):
		frappe.db.set_value("Lab Consumable Indent", indent, "purchase_order", doc.name)
		frappe.db.set_value("Lab Consumable Indent", indent, "workflow_state", "Ordered")


def on_purchase_receipt(doc, method=None):
	for indent in indents_behind(doc):
		frappe.get_doc("Lab Consumable Indent", indent).sync_procurement_status()


def indents_behind(doc):
	requests = {
		row.material_request for row in doc.get("items") or [] if row.get("material_request")
	}
	if not requests:
		return []
	return frappe.get_all(
		"Lab Consumable Indent",
		filters={"material_request": ("in", list(requests))},
		pluck="name",
	)

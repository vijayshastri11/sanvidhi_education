# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import flt


def on_submit(doc, method=None):
	refresh_assignment_for_fees(doc.name)


def on_cancel(doc, method=None):
	refresh_assignment_for_fees(doc.name)


def on_payment(doc, method=None):
	"""A payment against an Education Fees document must be reflected on the
	Fee Assignment straight away, otherwise the defaulter report lies."""
	if doc.doctype != "Payment Entry":
		return
	for reference in doc.get("references") or []:
		if reference.reference_doctype == "Fees":
			refresh_assignment_for_fees(reference.reference_name)


def refresh_assignment_for_fees(fees_name):
	row = frappe.db.get_value(
		"Fee Assignment Instalment", {"fees": fees_name}, ["parent", "name"], as_dict=True
	)
	if not row:
		return

	paid = flt(frappe.db.get_value("Fees", fees_name, "grand_total")) - flt(
		frappe.db.get_value("Fees", fees_name, "outstanding_amount")
	)
	frappe.db.set_value("Fee Assignment Instalment", row.name, "paid_amount", paid)

	assignment = frappe.get_doc("Fee Assignment", row.parent)
	assignment.refresh_payment_status()
	assignment.db_update()
	for instalment in assignment.instalments:
		instalment.db_update()

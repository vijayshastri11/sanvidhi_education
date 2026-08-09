# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class CertificateVerificationLog(Document):
	"""Append-only audit trail of every public certificate verification hit."""

	def on_trash(self):
		import frappe

		if "System Manager" not in frappe.get_roles():
			frappe.throw("Verification logs cannot be deleted.")

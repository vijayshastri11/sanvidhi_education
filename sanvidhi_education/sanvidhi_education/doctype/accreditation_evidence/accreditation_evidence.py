# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime


class AccreditationEvidence(Document):
	def validate(self):
		if self.status == "Verified" and not self.verified_by:
			self.verified_by = frappe.session.user
			self.verified_on = now_datetime()
		if self.status != "Verified":
			self.verified_by = None
			self.verified_on = None
		if not (self.attachment or self.reference_name or self.notes):
			frappe.throw(
				"Attach a file, link a document, or describe the evidence before saving."
			)
		if self.reference_doctype and self.reference_name:
			if not frappe.db.exists(self.reference_doctype, self.reference_name):
				frappe.throw(f"{self.reference_doctype} {self.reference_name} does not exist.")

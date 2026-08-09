# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint


class DocumentVerification(Document):
	def before_insert(self):
		self.pull_checklist()

	def validate(self):
		self.set_result()

	def on_submit(self):
		status = {
			"Cleared": "Verified",
			"Deficient": "Under Verification",
			"Rejected": "Rejected",
			"Pending": "Under Verification",
		}.get(self.verification_result, "Under Verification")
		frappe.db.set_value(
			"Admission Application", self.admission_application, "application_status", status
		)
		if self.verification_result == "Cleared":
			self.mark_documents_verified()

	def pull_checklist(self):
		if self.checklist or not self.admission_application:
			return
		rows = frappe.get_all(
			"Application Document",
			filters={"parent": self.admission_application},
			fields=["document_name", "is_mandatory"],
			order_by="idx",
		)
		for row in rows:
			self.append(
				"checklist",
				{
					"document_name": row.document_name,
					"is_mandatory": row.is_mandatory,
					"status": "Not Submitted",
				},
			)

	def set_result(self):
		mandatory = [r for r in self.checklist if cint(r.is_mandatory)]
		if not mandatory:
			return
		if all(r.status in ("Original Seen", "Copy Submitted") for r in mandatory):
			self.verification_result = "Cleared"
		elif any(r.status == "Deficient" for r in mandatory):
			self.verification_result = "Deficient"

	def mark_documents_verified(self):
		for row in self.checklist:
			name = frappe.db.get_value(
				"Application Document",
				{"parent": self.admission_application, "document_name": row.document_name},
				"name",
			)
			if name and row.status in ("Original Seen", "Copy Submitted"):
				frappe.db.set_value(
					"Application Document",
					name,
					{"verified": 1, "verified_by": self.verified_by},
				)

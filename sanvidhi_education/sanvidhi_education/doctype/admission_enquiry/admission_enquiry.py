# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class AdmissionEnquiry(Document):
	def validate(self):
		if self.status in ("Applied", "Admitted") and not self.admission_application:
			frappe.msgprint(
				"Status set to '%s' but no Admission Application is linked." % self.status,
				indicator="orange",
				alert=True,
			)

	@frappe.whitelist()
	def make_application(self):
		app = frappe.new_doc("Admission Application")
		app.admission_cycle = self.admission_cycle
		app.campaign = self.campaign
		app.admission_enquiry = self.name
		parts = (self.enquirer_name or "").split(" ", 1)
		app.first_name = parts[0]
		app.last_name = parts[1] if len(parts) > 1 else ""
		app.mobile = self.mobile
		app.email = self.email
		app.city = self.city
		app.state = self.state
		return app

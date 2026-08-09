# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt, getdate


class AdmissionCampaign(Document):
	def validate(self):
		if self.end_date and getdate(self.end_date) < getdate(self.start_date):
			frappe.throw("End Date cannot be before Start Date.")
		self.refresh_metrics()

	def refresh_metrics(self):
		self.enquiries_generated = frappe.db.count(
			"Admission Enquiry", {"admission_campaign": self.name}
		)
		self.applications_received = frappe.db.count(
			"Admission Application", {"admission_campaign": self.name, "docstatus": 1}
		)
		self.admissions_closed = frappe.db.count(
			"Admission Confirmation", {"admission_campaign": self.name, "docstatus": 1}
		)
		if flt(self.budget) and self.admissions_closed:
			self.cost_per_admission = flt(flt(self.budget) / self.admissions_closed, 2)

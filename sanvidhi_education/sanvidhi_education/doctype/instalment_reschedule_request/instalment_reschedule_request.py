# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, getdate


class InstalmentRescheduleRequest(Document):
	def validate(self):
		self.pull_current_due_date()
		if self.requested_due_date and self.current_due_date:
			if getdate(self.requested_due_date) <= getdate(self.current_due_date):
				frappe.throw("The requested date must be later than the current due date.")

	def on_update_after_submit(self):
		if self.workflow_state == "Approved":
			self.apply()

	def pull_current_due_date(self):
		if not (self.fee_assignment and self.instalment_number):
			return
		self.current_due_date = frappe.db.get_value(
			"Fee Assignment Instalment",
			{
				"parent": self.fee_assignment,
				"instalment_number": cint(self.instalment_number),
			},
			"due_date",
		)

	def apply(self):
		row = frappe.db.get_value(
			"Fee Assignment Instalment",
			{
				"parent": self.fee_assignment,
				"instalment_number": cint(self.instalment_number),
			},
			"name",
		)
		if not row:
			frappe.throw("Instalment row not found on the Fee Assignment.")

		updates = {
			"due_date": self.approved_due_date or self.requested_due_date,
			"status": "Rescheduled",
		}
		if cint(self.waive_late_fee):
			updates["late_fee"] = 0
		frappe.db.set_value("Fee Assignment Instalment", row, updates)
		frappe.msgprint("Instalment due date updated.", alert=True, indicator="green")

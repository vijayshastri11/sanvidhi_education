# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt, today


class FeeRefundRequest(Document):
	def validate(self):
		self.pull_paid_amount()
		self.compute_refund()

	def before_submit(self):
		if flt(self.net_refund_amount) <= 0:
			frappe.throw("Net refund must be greater than zero.")
		if self.no_dues_certificate:
			status = frappe.db.get_value("No Dues Certificate", self.no_dues_certificate, "status")
			if status != "Cleared":
				frappe.throw("The linked No Dues Certificate is not cleared.")

	def pull_paid_amount(self):
		if self.fee_assignment:
			self.total_paid = flt(
				frappe.db.get_value("Fee Assignment", self.fee_assignment, "total_paid")
			)

	def compute_refund(self):
		deduction = flt(self.deduction_amount)
		if flt(self.deduction_percentage) and not deduction:
			deduction = flt(flt(self.total_paid) * flt(self.deduction_percentage) / 100.0, 2)
			self.deduction_amount = deduction
		self.net_refund_amount = flt(
			flt(self.total_paid)
			- deduction
			+ flt(self.caution_money_refundable)
			- flt(self.dues_recoverable),
			2,
		)

	@frappe.whitelist()
	def make_payment_entry(self):
		"""Draft Payment Entry paying the refund out to the student."""
		if self.payment_entry:
			frappe.throw("A Payment Entry already exists for this refund.")

		entry = frappe.new_doc("Payment Entry")
		entry.payment_type = "Pay"
		entry.company = self.company
		entry.posting_date = today()
		entry.paid_amount = flt(self.net_refund_amount)
		entry.received_amount = flt(self.net_refund_amount)
		entry.reference_no = self.name
		entry.reference_date = today()
		entry.remarks = f"Fee refund to {self.student_name} vide {self.name}"
		entry.flags.ignore_mandatory = True
		return entry

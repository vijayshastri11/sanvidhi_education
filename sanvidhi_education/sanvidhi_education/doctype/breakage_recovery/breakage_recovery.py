# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt, today


class BreakageRecovery(Document):
	def validate(self):
		self.set_amounts()
		if self.liability == "Student" and not self.student:
			frappe.throw("Select the student when the liability rests with a student.")

	def on_submit(self):
		if self.recovery_mode == "Add to Fee Assignment":
			self.add_to_fee_assignment()
		elif self.recovery_mode == "Cash Receipt":
			self.create_journal_entry()

	def set_amounts(self):
		total = 0.0
		for row in self.items:
			if not flt(row.rate):
				row.rate = flt(frappe.db.get_value("Item", row.item_code, "valuation_rate"))
			row.amount = flt(flt(row.quantity) * flt(row.rate), 2)
			total += row.amount
		self.total_recovery_amount = flt(total, 2)

	# --------------------------------------------------------------- actions
	def add_to_fee_assignment(self):
		assignment = self.fee_assignment or frappe.db.get_value(
			"Fee Assignment", {"student": self.student, "docstatus": 1}, "name",
			order_by="creation desc"
		)
		if not assignment:
			frappe.msgprint(
				"No Fee Assignment found - recover the amount manually.", indicator="orange"
			)
			return

		frappe.get_doc(
			{
				"doctype": "Comment",
				"comment_type": "Comment",
				"reference_doctype": "Fee Assignment",
				"reference_name": assignment,
				"content": (
					f"Lab breakage recovery of {self.total_recovery_amount} raised vide "
					f"{self.name}."
				),
			}
		).insert(ignore_permissions=True)
		self.db_set("fee_assignment", assignment)
		self.create_journal_entry()

	def create_journal_entry(self):
		if self.journal_entry or not flt(self.total_recovery_amount):
			return
		if not self.income_account:
			frappe.msgprint(
				"Set a Recovery Income Account to post the accounting entry.", alert=True
			)
			return

		receivable = frappe.get_cached_value(
			"Company", self.company, "default_receivable_account"
		)
		if not receivable:
			frappe.msgprint("No default receivable account on the company.", alert=True)
			return

		entry = frappe.new_doc("Journal Entry")
		entry.voucher_type = "Journal Entry"
		entry.company = self.company
		entry.posting_date = self.incident_date or today()
		entry.user_remark = f"Lab breakage recovery vide {self.name}"
		entry.append(
			"accounts",
			{
				"account": receivable,
				"debit_in_account_currency": flt(self.total_recovery_amount),
				"cost_center": frappe.db.get_value(
					"Laboratory", self.laboratory, "cost_center"
				),
			},
		)
		entry.append(
			"accounts",
			{
				"account": self.income_account,
				"credit_in_account_currency": flt(self.total_recovery_amount),
				"cost_center": frappe.db.get_value(
					"Laboratory", self.laboratory, "cost_center"
				),
			},
		)
		entry.flags.ignore_mandatory = True
		entry.insert(ignore_permissions=True)
		self.db_set("journal_entry", entry.name)

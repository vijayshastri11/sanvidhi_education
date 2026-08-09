# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt


class ConcessionScheme(Document):
	def validate(self):
		if self.concession_basis == "Percentage of Total Fee" and not flt(self.percentage):
			frappe.throw("Set the concession percentage.")
		if self.concession_basis == "Fixed Amount" and not flt(self.fixed_amount):
			frappe.throw("Set the fixed concession amount.")
		if self.concession_basis == "Head-wise Percentage" and not self.applicable_heads:
			frappe.throw("Add at least one fee head with its concession percentage.")
		for row in self.applicable_heads:
			if flt(row.percentage) > 100:
				frappe.throw(f"Row {row.idx}: concession cannot exceed 100%.")
		if not self.expense_account:
			frappe.msgprint(
				"Without a concession expense account the relief will not be visible "
				"separately in the ledger.",
				indicator="orange",
				alert=True,
			)

	def beneficiaries(self, academic_year=None):
		filters = {"concession_scheme": self.name, "docstatus": 1}
		if academic_year:
			filters["academic_year"] = academic_year
		return frappe.db.count("Fee Assignment", filters)

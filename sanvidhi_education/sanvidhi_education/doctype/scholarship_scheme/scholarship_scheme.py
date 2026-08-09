# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt


class ScholarshipScheme(Document):
	def validate(self):
		if self.funding_body in ("Central Government", "State Government") and not self.portal:
			frappe.msgprint(
				"Record the portal (NSP, MahaDBT and so on) so claim reconciliation can be "
				"traced.",
				indicator="orange",
				alert=True,
			)
		if flt(self.budget_amount) and flt(self.amount_per_student):
			self.estimated_beneficiaries = int(
				flt(self.budget_amount) / flt(self.amount_per_student)
			)

	@frappe.whitelist()
	def utilisation(self, academic_year=None):
		filters = {"scholarship_scheme": self.name, "docstatus": 1}
		if academic_year:
			filters["academic_year"] = academic_year
		claimed = flt(
			frappe.db.get_value(
				"Scholarship Claim", filters, "sum(total_claimed)", as_dict=False
			)
		)
		return {"claimed": claimed, "budget": flt(self.budget_amount)}

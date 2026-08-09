# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class ProgramOutcome(Document):
	def validate(self):
		duplicate = frappe.db.exists(
			"Program Outcome",
			{
				"name": ("!=", self.name),
				"po_code": self.po_code,
				"program": self.program or "",
				"outcome_type": self.outcome_type,
			},
		)
		if duplicate:
			frappe.throw(f"{self.po_code} already exists for this programme.")
		if self.outcome_type == "Programme Specific Outcome" and not self.program:
			frappe.throw("A Programme Specific Outcome must be tied to a programme.")

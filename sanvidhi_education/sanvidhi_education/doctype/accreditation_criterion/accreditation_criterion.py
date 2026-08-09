# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class AccreditationCriterion(Document):
	def validate(self):
		duplicate = frappe.db.exists(
			"Accreditation Criterion",
			{
				"name": ("!=", self.name),
				"framework": self.framework,
				"criterion_number": self.criterion_number,
			},
		)
		if duplicate:
			frappe.throw(
				f"Criterion {self.criterion_number} already exists for {self.framework}."
			)

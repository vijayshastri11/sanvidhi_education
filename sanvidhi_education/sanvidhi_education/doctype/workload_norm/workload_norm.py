# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt


class WorkloadNorm(Document):
	def validate(self):
		if flt(self.min_hours_per_week) > flt(self.max_hours_per_week):
			frappe.throw("Minimum hours per week cannot exceed the maximum.")
		if flt(self.practical_weightage) <= 0:
			self.practical_weightage = 0.5
		duplicate = frappe.db.exists(
			"Workload Norm",
			{
				"name": ("!=", self.name),
				"designation": self.designation,
				"company": self.company or "",
			},
		)
		if duplicate:
			frappe.throw(f"A norm for {self.designation} already exists for this institute.")

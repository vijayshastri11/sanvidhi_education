# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt


class APIScoringScheme(Document):
	def validate(self):
		codes = [r.category_code for r in self.categories]
		if len(codes) != len(set(codes)):
			frappe.throw("Category codes must be unique.")
		self.total_max_score = flt(sum(flt(r.max_score) for r in self.categories), 2)
		if flt(self.total_max_score) > flt(self.max_total_score):
			frappe.msgprint(
				f"Category maximums add up to {self.total_max_score}, above the scheme "
				f"maximum of {self.max_total_score}.",
				indicator="orange",
			)
		if cint(self.is_default):
			frappe.db.sql(
				"update `tabAPI Scoring Scheme` set is_default = 0 where name != %s", (self.name,)
			)

	def band_for(self, score):
		score = flt(score)
		if score >= flt(self.outstanding_threshold):
			return "Outstanding"
		if score >= flt(self.very_good_threshold):
			return "Very Good"
		if score >= flt(self.good_threshold):
			return "Good"
		if score >= flt(self.satisfactory_threshold):
			return "Satisfactory"
		return "Needs Improvement"

# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt

from sanvidhi_education.utils.academics import setting


class CourseOutcome(Document):
	def validate(self):
		duplicate = frappe.db.exists(
			"Course Outcome",
			{"name": ("!=", self.name), "course": self.course, "co_code": self.co_code},
		)
		if duplicate:
			frappe.throw(f"{self.co_code} is already defined for {self.course}.")
		if not flt(self.threshold_percentage):
			self.threshold_percentage = flt(setting("co_threshold_percentage", 50))
		if not flt(self.target_attainment_level):
			self.target_attainment_level = flt(setting("co_target_attainment_level", 2))
		if flt(self.target_attainment_level) > 3:
			frappe.throw("The NBA attainment scale runs from 0 to 3.")

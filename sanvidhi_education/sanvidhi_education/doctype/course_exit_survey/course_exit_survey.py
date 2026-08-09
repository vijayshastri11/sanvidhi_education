# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt


class CourseExitSurvey(Document):
	def validate(self):
		self.response_rate = (
			flt(cint(self.students_responded) * 100.0 / cint(self.students_enrolled), 2)
			if cint(self.students_enrolled)
			else 0
		)
		for row in self.items:
			# 1-5 Likert average mapped onto the NBA 0-3 attainment scale
			row.attainment_level = flt(max(flt(row.average_rating) - 2.0, 0) * 3.0 / 3.0, 2)
			row.attainment_level = min(row.attainment_level, 3.0)

	@frappe.whitelist()
	def add_course_outcomes(self):
		cos = frappe.get_all(
			"Course Outcome",
			filters={"course": self.course, "is_active": 1},
			fields=["name", "co_code"],
			order_by="co_code",
		)
		existing = {r.course_outcome for r in self.items}
		for co in cos:
			if co.name in existing:
				continue
			self.append("items", {"course_outcome": co.name, "co_code": co.co_code})
		return len(self.items)

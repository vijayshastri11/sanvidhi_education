# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt


class StudentFeedbackScore(Document):
	def validate(self):
		self.response_rate = (
			flt(cint(self.responses_received) * 100.0 / cint(self.students_enrolled), 2)
			if cint(self.students_enrolled)
			else 0
		)
		details = [
			flt(self.subject_knowledge),
			flt(self.communication),
			flt(self.punctuality),
			flt(self.syllabus_coverage),
			flt(self.student_engagement),
			flt(self.doubt_clearing),
		]
		filled = [d for d in details if d]
		if filled and not flt(self.average_score):
			self.average_score = flt(sum(filled) / len(filled), 2)

		self.normalised_score = flt(flt(self.average_score) * 20.0, 2)
		self.grade_band = self.band()

	def band(self):
		score = flt(self.average_score)
		if score >= 4.5:
			return "Excellent"
		if score >= 4.0:
			return "Very Good"
		if score >= 3.5:
			return "Good"
		if score >= 3.0:
			return "Average"
		return "Needs Improvement"

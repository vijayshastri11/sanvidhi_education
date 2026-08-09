# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt

from sanvidhi_education.utils.academics import attainment_level, setting


class COAttainment(Document):
	def validate(self):
		if flt(self.direct_weightage) + flt(self.indirect_weightage) != 100:
			frappe.throw("Direct and indirect weightage must add up to 100%.")
		self.set_summary()

	# ----------------------------------------------------------- computation
	@frappe.whitelist()
	def compute_attainment(self):
		"""Direct attainment from every submitted Marks Entry that carries a CO
		weight, blended with the indirect attainment from the course exit survey."""
		outcomes = frappe.get_all(
			"Course Outcome",
			filters={"course": self.course, "is_active": 1},
			fields=["name", "co_code", "threshold_percentage", "target_percentage",
			        "target_attainment_level"],
			order_by="co_code",
		)
		if not outcomes:
			frappe.throw(f"No active Course Outcomes defined for {self.course}.")

		entries = self.get_marks_entries()
		if not entries:
			frappe.throw("No submitted Marks Entry with CO weights found for this course.")

		indirect = self.get_indirect_levels()
		students = set()
		self.attainment = []

		for co in outcomes:
			threshold = flt(co.threshold_percentage) or flt(setting("co_threshold_percentage", 50))
			target_pct = flt(co.target_percentage) or 60
			above = assessed = 0

			for entry in entries:
				weight = entry["co_weights"].get(co.name)
				if not weight:
					continue
				for mark in entry["marks"]:
					if mark.attendance_status != "Present":
						continue
					students.add(mark.student)
					assessed += 1
					if flt(mark.percentage) >= threshold:
						above += 1

			direct_pct = flt(above * 100.0 / assessed, 2) if assessed else 0
			direct_level = attainment_level(direct_pct, target_pct)
			indirect_level = flt(indirect.get(co.name, 0))
			final = flt(
				(direct_level * flt(self.direct_weightage)
				 + indirect_level * flt(self.indirect_weightage)) / 100.0,
				2,
			)
			target_level = flt(co.target_attainment_level) or flt(
				setting("co_target_attainment_level", 2)
			)

			self.append(
				"attainment",
				{
					"course_outcome": co.name,
					"co_code": co.co_code,
					"students_above_threshold": above,
					"students_assessed": assessed,
					"direct_percentage": direct_pct,
					"direct_attainment": direct_level,
					"indirect_attainment": indirect_level,
					"final_attainment": final,
					"target_level": target_level,
					"target_met": 1 if final >= target_level else 0,
				},
			)

		self.students_considered = len(students)
		self.set_summary()
		return len(self.attainment)

	def get_marks_entries(self):
		filters = {"course": self.course, "docstatus": 1, "map_to_course_outcomes": 1}
		names = frappe.get_all("Marks Entry", filters=filters, pluck="name")
		if self.student_group:
			names = [
				n
				for n in names
				if frappe.db.get_value("Marks Entry", n, "student_group") == self.student_group
			]

		entries = []
		for name in names:
			doc = frappe.get_doc("Marks Entry", name)
			weights = {r.course_outcome: flt(r.weight_percentage) for r in doc.co_weights}
			if not weights:
				continue
			entries.append({"doc": doc, "co_weights": weights, "marks": doc.marks})
		return entries

	def get_indirect_levels(self):
		if not self.course_exit_survey:
			return {}
		survey = frappe.get_doc("Course Exit Survey", self.course_exit_survey)
		return {r.course_outcome: flt(r.attainment_level) for r in survey.items}

	def set_summary(self):
		levels = [flt(r.final_attainment) for r in self.attainment]
		self.average_attainment = flt(sum(levels) / len(levels), 2) if levels else 0
		self.target_met_count = sum(1 for r in self.attainment if cint(r.target_met))

# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt

from sanvidhi_education.utils.academics import get_class_awarded, get_grade, get_grade_scheme


class StudentResult(Document):
	def validate(self):
		self.compute()

	def on_submit(self):
		self.update_backlog_flags()

	# ----------------------------------------------------------- computation
	def compute(self):
		scheme = get_grade_scheme(self.grade_scheme)
		self.grade_scheme = scheme.name

		total_credits = credits_earned = grade_points = 0.0
		total_marks = max_marks = 0.0
		backlogs = 0

		for row in self.courses:
			row.total_marks = flt(row.internal_marks) + flt(row.external_marks)
			percentage = flt(row.total_marks)
			row.grade, row.grade_point, is_pass = get_grade(percentage, scheme)

			if row.course_status == "Absent":
				row.grade_point, is_pass = 0.0, 0
			row.credit_points = flt(flt(row.credits) * flt(row.grade_point), 2)

			total_credits += flt(row.credits)
			grade_points += row.credit_points
			total_marks += flt(row.total_marks)
			max_marks += 100.0

			if is_pass:
				credits_earned += flt(row.credits)
				if row.course_status not in ("Backlog Cleared", "Exempted"):
					row.course_status = "Pass"
			else:
				backlogs += 1
				if row.course_status != "Absent":
					row.course_status = "Fail"

		self.total_credits = flt(total_credits, 2)
		self.credits_earned = flt(credits_earned, 2)
		self.total_grade_points = flt(grade_points, 3)
		self.sgpa = flt(grade_points / total_credits, 3) if total_credits else 0
		self.percentage = flt(total_marks * 100.0 / max_marks, 2) if max_marks else 0
		self.backlog_count = backlogs

		self.set_cgpa(scheme)
		self.set_status(scheme)

	def set_cgpa(self, scheme):
		rows = frappe.get_all(
			"Student Result",
			filters={
				"student": self.student,
				"docstatus": 1,
				"name": ("!=", self.name or ""),
			},
			fields=["total_grade_points", "total_credits"],
		)
		credits = flt(self.total_credits) + sum(flt(r.total_credits) for r in rows)
		points = flt(self.total_grade_points) + sum(flt(r.total_grade_points) for r in rows)
		self.cgpa = flt(points / credits, 3) if credits else 0

	def set_status(self, scheme):
		if all(c.course_status == "Absent" for c in self.courses) and self.courses:
			self.result_status = "Absent"
		elif self.withheld_reason:
			self.result_status = "Withheld"
		elif cint(self.backlog_count) == 0:
			self.result_status = "Pass"
		elif cint(self.backlog_count) <= 2:
			self.result_status = "ATKT / Backlog"
		else:
			self.result_status = "Fail"

		self.class_awarded = (
			get_class_awarded(self.cgpa, scheme) if self.result_status == "Pass" else ""
		)

	def update_backlog_flags(self):
		"""Mark earlier failed attempts as cleared when a backlog is passed."""
		for row in self.courses:
			if row.course_status != "Pass" or cint(row.attempt_number) <= 1:
				continue
			previous = frappe.db.sql(
				"""select c.name from `tabStudent Result Course` c
				inner join `tabStudent Result` r on r.name = c.parent
				where r.student = %s and r.docstatus = 1 and c.course = %s
				  and c.course_status = 'Fail'""",
				(self.student, row.course),
			)
			for (name,) in previous:
				frappe.db.set_value("Student Result Course", name, "course_status", "Backlog Cleared")

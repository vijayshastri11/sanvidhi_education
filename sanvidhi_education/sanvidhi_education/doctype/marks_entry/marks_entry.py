# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt

from sanvidhi_education.utils.academics import get_grade, get_grade_scheme


class MarksEntry(Document):
	def validate(self):
		self.validate_marks()
		self.validate_co_weights()
		self.apply_grades()
		self.compute_statistics()

	def on_submit(self):
		self.update_answer_scripts()

	# ------------------------------------------------------------ validation
	def validate_marks(self):
		if flt(self.max_marks) <= 0:
			frappe.throw("Maximum Marks must be greater than zero.")
		seen = set()
		for row in self.marks:
			if row.student in seen:
				frappe.throw(f"Student {row.student} appears more than once.")
			seen.add(row.student)
			if row.attendance_status != "Present":
				row.marks_obtained = 0
			if flt(row.marks_obtained) < 0:
				frappe.throw(f"Row {row.idx}: marks cannot be negative.")
			if flt(row.marks_obtained) > flt(self.max_marks):
				frappe.throw(
					f"Row {row.idx}: {row.marks_obtained} exceeds the maximum of {self.max_marks}."
				)

	def validate_co_weights(self):
		if not cint(self.map_to_course_outcomes):
			return
		if not self.co_weights:
			frappe.msgprint(
				"No course outcomes mapped - this component will not feed CO attainment.",
				alert=True,
				indicator="orange",
			)
			return
		for row in self.co_weights:
			course = frappe.db.get_value("Course Outcome", row.course_outcome, "course")
			if course != self.course:
				frappe.throw(
					f"Row {row.idx}: {row.course_outcome} does not belong to {self.course}."
				)

	# ----------------------------------------------------------- computation
	def apply_grades(self):
		scheme = None
		scheme_name = frappe.db.get_value(
			"Examination Event", self.examination_event, "grade_scheme"
		)
		try:
			scheme = get_grade_scheme(scheme_name)
		except Exception:
			scheme = None

		for row in self.marks:
			row.percentage = flt(flt(row.marks_obtained) * 100.0 / flt(self.max_marks), 2)
			if scheme:
				row.grade = get_grade(row.percentage, scheme)[0]

	def compute_statistics(self):
		present = [r for r in self.marks if r.attendance_status == "Present"]
		self.students_appeared = len(present)
		if not present:
			self.students_passed = 0
			self.pass_percentage = 0
			self.average_marks = self.highest_marks = self.lowest_marks = 0
			return

		scores = [flt(r.marks_obtained) for r in present]
		self.average_marks = flt(sum(scores) / len(scores), 2)
		self.highest_marks = max(scores)
		self.lowest_marks = min(scores)

		passing = flt(self.max_marks) * 0.4
		self.students_passed = sum(1 for s in scores if s >= passing)
		self.pass_percentage = flt(self.students_passed * 100.0 / len(present), 2)

	def update_answer_scripts(self):
		"""Post final marks back to blind-valuation answer scripts."""
		if not frappe.db.get_value(
			"Examination Event", self.examination_event, "dummy_numbering"
		):
			return
		for row in self.marks:
			script = frappe.db.get_value(
				"Answer Script",
				{
					"examination_event": self.examination_event,
					"course": self.course,
					"student": row.student,
				},
				"name",
			)
			if script:
				frappe.db.set_value(
					"Answer Script",
					script,
					{"final_marks": row.marks_obtained, "status": "Valued"},
				)

	# --------------------------------------------------------------- actions
	@frappe.whitelist()
	def fetch_students(self):
		if not self.student_group:
			frappe.throw("Select a Student Group first.")
		students = frappe.get_all(
			"Student Group Student",
			filters={"parent": self.student_group, "active": 1},
			fields=["student", "student_name", "group_roll_number"],
			order_by="group_roll_number asc",
		)
		existing = {r.student for r in self.marks}
		for row in students:
			if row.student in existing:
				continue
			self.append(
				"marks",
				{
					"student": row.student,
					"student_name": row.student_name,
					"roll_number": row.group_roll_number,
					"attendance_status": "Present",
				},
			)
		return len(self.marks)

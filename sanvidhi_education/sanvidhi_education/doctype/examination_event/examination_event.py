# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import getdate


class ExaminationEvent(Document):
	def validate(self):
		if getdate(self.to_date) < getdate(self.from_date):
			frappe.throw("To Date cannot be before From Date.")
		self.validate_schedule()

	def validate_schedule(self):
		seen = set()
		for row in self.schedule:
			if row.course in seen:
				frappe.throw(f"Course {row.course} is scheduled more than once.")
			seen.add(row.course)
			if row.exam_date and not (
				getdate(self.from_date) <= getdate(row.exam_date) <= getdate(self.to_date)
			):
				frappe.throw(
					f"Row {row.idx}: {row.exam_date} falls outside the examination window."
				)

	@frappe.whitelist()
	def generate_hall_tickets(self, student_group=None):
		"""Create a draft Hall Ticket for every eligible student in the group."""
		filters = {"docstatus": 1}
		if student_group:
			students = frappe.get_all(
				"Student Group Student",
				filters={"parent": student_group, "active": 1},
				pluck="student",
			)
		elif self.program:
			students = frappe.get_all(
				"Program Enrollment",
				filters={"program": self.program, "academic_year": self.academic_year,
				         "docstatus": 1},
				pluck="student",
			)
		else:
			frappe.throw("Select a Student Group, or set a Programme on the event.")

		created = 0
		for student in set(students):
			if frappe.db.exists(
				"Hall Ticket",
				{"examination_event": self.name, "student": student, "docstatus": ("<", 2)},
			):
				continue
			ticket = frappe.new_doc("Hall Ticket")
			ticket.examination_event = self.name
			ticket.student = student
			ticket.program = self.program
			ticket.flags.ignore_mandatory = True
			ticket.insert(ignore_permissions=True)
			created += 1

		frappe.msgprint(f"{created} hall ticket(s) created in draft.", alert=True)
		return created

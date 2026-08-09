# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt

from sanvidhi_education.utils.academics import next_number


class AnswerScript(Document):
	def validate(self):
		self.compute_final_marks()

	def compute_final_marks(self):
		first = flt(self.first_valuation_marks)
		second = flt(self.second_valuation_marks)
		if self.second_valuation_marks in (None, ""):
			self.final_marks = first
			self.valuation_variance = 0
			return

		self.valuation_variance = abs(first - second)
		event = frappe.db.get_value(
			"Examination Event",
			self.examination_event,
			["double_valuation", "moderation_percentage"],
			as_dict=True,
		)
		limit = flt(event.moderation_percentage) if event else 5
		if self.valuation_variance <= limit:
			self.final_marks = flt((first + second) / 2.0, 2)
		else:
			self.final_marks = max(first, second)
			frappe.msgprint(
				f"Valuation variance of {self.valuation_variance} exceeds the moderation "
				f"limit of {limit}. A third valuation is recommended.",
				indicator="orange",
				alert=True,
			)


@frappe.whitelist()
def generate_dummy_numbers(examination_event, course):
	"""Create one blind-valuation Answer Script per eligible student."""
	event = frappe.db.get_value(
		"Examination Event", examination_event, ["dummy_numbering", "academic_year"], as_dict=True
	)
	if not event or not cint(event.dummy_numbering):
		frappe.throw("Dummy numbering is not enabled on this examination event.")

	tickets = frappe.get_all(
		"Hall Ticket",
		filters={
			"examination_event": examination_event,
			"docstatus": 1,
			"eligibility_status": ("in", ["Eligible", "Condonation Required"]),
		},
		fields=["student", "seat_number"],
	)
	prefix = f"{frappe.scrub(course).upper()[:6]}-"
	created = 0
	for ticket in tickets:
		if frappe.db.exists(
			"Answer Script",
			{"examination_event": examination_event, "course": course, "student": ticket.student},
		):
			continue
		script = frappe.new_doc("Answer Script")
		script.examination_event = examination_event
		script.course = course
		script.student = ticket.student
		script.seat_number = ticket.seat_number
		script.dummy_number = next_number("Answer Script", "dummy_number", prefix)
		script.status = "Generated"
		script.insert(ignore_permissions=True)
		created += 1

	return created

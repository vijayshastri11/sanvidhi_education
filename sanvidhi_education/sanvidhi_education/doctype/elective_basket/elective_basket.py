# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint


class ElectiveBasket(Document):
	def validate(self):
		if not self.courses:
			frappe.throw("Add at least one course to the basket.")
		if cint(self.choices_allowed) > len(self.courses):
			frappe.throw("Choices to be filled cannot exceed the number of courses offered.")
		self.refresh_seat_counts()

	def refresh_seat_counts(self):
		for row in self.courses:
			row.filled_seats = frappe.db.count(
				"Elective Choice",
				{"elective_basket": self.name, "allotted_course": row.course, "docstatus": 1},
			)
			row.is_running = 1 if cint(row.filled_seats) >= cint(self.min_students_to_run) else 0

	@frappe.whitelist()
	def allot_choices(self):
		"""Preference-order allotment respecting per-course seat limits."""
		choices = frappe.get_all(
			"Elective Choice",
			filters={"elective_basket": self.name, "docstatus": 1, "status": "Submitted"},
			fields=["name", "student", "creation"],
			order_by="creation asc",
		)
		capacity = {r.course: cint(r.max_seats) or 10**6 for r in self.courses}
		filled = {r.course: 0 for r in self.courses}
		allotted = 0

		for choice in choices:
			doc = frappe.get_doc("Elective Choice", choice.name)
			for pref in sorted(doc.preferences, key=lambda p: cint(p.preference_order)):
				if filled.get(pref.course, 0) < capacity.get(pref.course, 0):
					filled[pref.course] = filled.get(pref.course, 0) + 1
					doc.db_set("allotted_course", pref.course)
					doc.db_set("status", "Allotted")
					frappe.db.set_value("Elective Preference", pref.name, "allotted", 1)
					doc.create_course_enrollment()
					allotted += 1
					break

		self.refresh_seat_counts()
		self.save(ignore_permissions=True)
		return allotted

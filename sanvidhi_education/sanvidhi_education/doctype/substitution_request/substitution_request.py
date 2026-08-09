# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import getdate, today


class SubstitutionRequest(Document):
	def validate(self):
		if self.original_instructor == self.substitute_instructor:
			frappe.throw("The substitute must be a different instructor.")
		if getdate(self.substitution_date) < getdate(today()) and self.docstatus == 0:
			frappe.msgprint("This substitution is dated in the past.", alert=True)
		self.check_substitute_availability()

	def on_submit(self):
		if self.workflow_state == "Requested":
			self.db_set("workflow_state", "HOD Approved")
		self.update_course_schedule()

	def check_substitute_availability(self):
		"""The substitute must not already be teaching in the same slot."""
		if not (self.substitute_instructor and self.time_slot):
			return
		day = getdate(self.substitution_date).strftime("%A")
		plans = frappe.get_all(
			"Timetable Plan", filters={"docstatus": 1, "status": "Published"}, pluck="name"
		)
		if not plans:
			return
		busy = frappe.db.exists(
			"Timetable Slot",
			{
				"parent": ("in", plans),
				"day": day,
				"time_slot": self.time_slot,
				"instructor": self.substitute_instructor,
			},
		)
		if busy:
			frappe.throw(
				f"{self.substitute_instructor} already has a class on {day} in slot "
				f"{self.time_slot}."
			)

	def update_course_schedule(self):
		if self.course_schedule and frappe.db.exists("Course Schedule", self.course_schedule):
			frappe.db.set_value(
				"Course Schedule", self.course_schedule, "instructor", self.substitute_instructor
			)

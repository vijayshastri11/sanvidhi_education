# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, getdate, today


class ElectiveChoice(Document):
	def validate(self):
		self.validate_window()
		self.validate_preferences()

	def on_submit(self):
		if self.status == "Draft":
			self.db_set("status", "Submitted")

	def validate_window(self):
		basket = frappe.db.get_value(
			"Elective Basket", self.elective_basket, ["is_open", "selection_last_date",
			"choices_allowed"], as_dict=True
		)
		if not basket:
			return
		if not cint(basket.is_open) and self.docstatus == 0:
			frappe.throw("This elective basket is not open for selection.")
		if basket.selection_last_date and getdate(today()) > getdate(basket.selection_last_date):
			frappe.throw("The last date for elective selection has passed.")

	def validate_preferences(self):
		if not self.preferences:
			frappe.throw("Add at least one preference.")
		seen_order, seen_course = set(), set()
		valid = set(
			frappe.get_all(
				"Elective Basket Course",
				filters={"parent": self.elective_basket},
				pluck="course",
			)
		)
		for row in self.preferences:
			if row.preference_order in seen_order:
				frappe.throw(f"Duplicate preference order {row.preference_order}.")
			if row.course in seen_course:
				frappe.throw(f"Course {row.course} listed more than once.")
			if row.course not in valid:
				frappe.throw(f"{row.course} is not part of this elective basket.")
			seen_order.add(row.preference_order)
			seen_course.add(row.course)

	def create_course_enrollment(self):
		"""Push the allotted elective into ERPNext Education Course Enrollment."""
		if self.course_enrollment or not self.allotted_course:
			return
		if not frappe.db.exists("DocType", "Course Enrollment"):
			return
		enrollment_name = frappe.db.get_value(
			"Program Enrollment", {"student": self.student, "docstatus": 1}, "name",
			order_by="creation desc"
		)
		doc = frappe.new_doc("Course Enrollment")
		doc.student = self.student
		doc.course = self.allotted_course
		doc.program_enrollment = enrollment_name
		doc.enrollment_date = today()
		doc.flags.ignore_mandatory = True
		try:
			doc.insert(ignore_permissions=True)
			self.db_set("course_enrollment", doc.name)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "Elective Course Enrollment failed")

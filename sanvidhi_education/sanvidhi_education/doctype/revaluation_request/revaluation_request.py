# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt


class RevaluationRequest(Document):
	def validate(self):
		self.fetch_original_marks()
		self.marks_difference = flt(self.revised_marks) - flt(self.original_marks)
		self.result_changed = 1 if self.marks_difference else 0

	def before_submit(self):
		if self.fee_amount and self.fee_status == "Unpaid":
			frappe.throw("Collect the revaluation fee before submitting the request.")

	def on_submit(self):
		if self.status == "Requested":
			self.db_set("status", "Under Revaluation")

	def fetch_original_marks(self):
		if self.original_marks:
			return
		marks = frappe.db.sql(
			"""select d.marks_obtained from `tabMarks Entry Detail` d
			inner join `tabMarks Entry` m on m.name = d.parent
			where m.docstatus = 1 and m.examination_event = %s and m.course = %s
			  and d.student = %s and m.assessment_component = 'End Semester' limit 1""",
			(self.examination_event, self.course, self.student),
		)
		if marks:
			self.original_marks = flt(marks[0][0])

	@frappe.whitelist()
	def apply_revised_marks(self):
		"""Amend the submitted Marks Entry so the result can be reprocessed."""
		if self.status != "Completed":
			frappe.throw("Set the status to Completed before applying revised marks.")
		if not self.revised_marks:
			frappe.throw("Enter the revised marks first.")

		entry = frappe.db.get_value(
			"Marks Entry",
			{
				"examination_event": self.examination_event,
				"course": self.course,
				"assessment_component": "End Semester",
				"docstatus": 1,
			},
			"name",
		)
		if not entry:
			frappe.throw("No submitted End Semester Marks Entry found for this course.")

		row = frappe.db.get_value(
			"Marks Entry Detail", {"parent": entry, "student": self.student}, "name"
		)
		if not row:
			frappe.throw("This student is not present in the Marks Entry.")

		frappe.db.set_value("Marks Entry Detail", row, "marks_obtained", self.revised_marks)
		frappe.db.set_value(
			"Marks Entry Detail", row, "remarks", f"Revalued vide {self.name}"
		)
		frappe.msgprint(
			"Marks updated. Re-run Result Processing for this student to refresh the SGPA.",
			indicator="green",
		)

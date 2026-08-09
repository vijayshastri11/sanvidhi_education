# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class MalpracticeCase(Document):
	def validate(self):
		if self.status == "Decided" and not self.punishment:
			frappe.throw("Record the penalty before marking the case as decided.")

	def on_submit(self):
		self.apply_penalty()

	def apply_penalty(self):
		"""A decided case blocks the result for the affected paper or semester."""
		if self.status != "Decided" or not self.punishment:
			return
		if self.punishment in (
			"Paper Cancelled",
			"Semester Cancelled",
			"Debarred for One Year",
			"Rusticated",
		):
			results = frappe.get_all(
				"Student Result",
				filters={
					"student": self.student,
					"academic_term": self.term(),
					"docstatus": ("<", 2),
				},
				pluck="name",
			)
			for name in results:
				frappe.db.set_value(
					"Student Result",
					name,
					{
						"result_withheld": 1,
						"withheld_reason": f"Malpractice case {self.name}: {self.punishment}",
					},
				)
			if results:
				frappe.msgprint(
					f"{len(results)} result record(s) withheld for this student.", alert=True
				)

	def term(self):
		return frappe.db.get_value(
			"Examination Event", self.examination_event, "academic_term"
		)

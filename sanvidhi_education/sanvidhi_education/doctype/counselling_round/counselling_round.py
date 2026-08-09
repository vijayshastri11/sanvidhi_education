# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import getdate


class CounsellingRound(Document):
	def validate(self):
		if self.from_date and self.to_date and getdate(self.to_date) < getdate(self.from_date):
			frappe.throw("To Date cannot be before From Date.")
		duplicate = frappe.db.exists(
			"Counselling Round",
			{
				"name": ("!=", self.name),
				"admission_cycle": self.admission_cycle,
				"round_number": self.round_number,
			},
		)
		if duplicate:
			frappe.throw(
				f"Round {self.round_number} already exists for this admission cycle."
			)
		if self.status == "Open":
			others = frappe.get_all(
				"Counselling Round",
				filters={
					"name": ("!=", self.name or ""),
					"admission_cycle": self.admission_cycle,
					"status": "Open",
				},
				pluck="name",
			)
			if others:
				frappe.msgprint(
					f"Round(s) {', '.join(others)} are also open for this cycle.",
					indicator="orange",
					alert=True,
				)

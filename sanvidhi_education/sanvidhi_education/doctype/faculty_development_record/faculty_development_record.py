# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import date_diff, getdate


class FacultyDevelopmentRecord(Document):
	def validate(self):
		if getdate(self.to_date) < getdate(self.from_date):
			frappe.throw("To Date cannot be before From Date.")
		self.duration_days = date_diff(self.to_date, self.from_date) + 1
		if not self.employee and self.instructor:
			self.employee = frappe.db.get_value("Instructor", self.instructor, "employee")
		if not self.api_score:
			self.api_score = self.default_score()

	def default_score(self):
		"""Indicative UGC-style weighting by duration and role."""
		days = self.duration_days or 0
		base = 0
		if days >= 21:
			base = 10
		elif days >= 14:
			base = 8
		elif days >= 7:
			base = 5
		elif days >= 2:
			base = 3
		else:
			base = 1
		if self.role_in_program in ("Resource Person", "Coordinator", "Organiser"):
			base += 2
		return base

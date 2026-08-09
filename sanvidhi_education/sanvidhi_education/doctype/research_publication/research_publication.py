# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt

INDEXING_SCORE = {
	"SCI": 15,
	"SCIE": 15,
	"Web of Science": 12,
	"SCOPUS": 10,
	"UGC CARE": 8,
	"ESCI": 8,
	"Other Peer Reviewed": 5,
	"Not Indexed": 2,
}


class ResearchPublication(Document):
	def validate(self):
		if not self.employee and self.instructor:
			self.employee = frappe.db.get_value("Instructor", self.instructor, "employee")
		if not self.department and self.employee:
			self.department = frappe.db.get_value("Employee", self.employee, "department")
		if not flt(self.api_score):
			self.api_score = self.default_score()

	def default_score(self):
		base = INDEXING_SCORE.get(self.indexing, 2)
		if self.publication_type in ("Book", "Monograph"):
			base = max(base, 12)
		elif self.publication_type == "Book Chapter":
			base = max(base, 6)
		elif self.publication_type == "Patent Granted":
			base = max(base, 15)
		elif self.publication_type == "Patent Filed":
			base = max(base, 7)
		if self.author_position == "First Author" or self.is_corresponding_author:
			base = flt(base)
		else:
			base = flt(base) * 0.6
		return flt(base, 2)

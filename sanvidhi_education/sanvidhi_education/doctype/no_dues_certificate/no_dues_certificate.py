# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt, today

from sanvidhi_education.utils.academics import get_outstanding_dues, next_number

DEPARTMENTS = [
	"Accounts / Fees",
	"Library",
	"Hostel",
	"Transport",
	"Laboratory",
	"Sports",
	"Training & Placement",
	"Department Office",
	"Examination",
	"IT / Systems",
]


class NoDuesCertificate(Document):
	def before_insert(self):
		self.build_checklist()

	def validate(self):
		self.pull_fee_dues()
		self.set_summary()

	def before_submit(self):
		if self.status != "Cleared":
			frappe.throw("All departments must clear the student before the certificate is issued.")

	def on_submit(self):
		if not self.certificate_number:
			self.db_set(
				"certificate_number", next_number("No Dues Certificate", "certificate_number", "NDC")
			)
		self.db_set("issued_on", self.issued_on or today())

	# ------------------------------------------------------------- internals
	def build_checklist(self):
		if self.clearances:
			return
		for department in DEPARTMENTS:
			self.append("clearances", {"department_name": department, "status": "Pending"})

	def pull_fee_dues(self):
		row = next(
			(r for r in self.clearances if r.department_name == "Accounts / Fees"), None
		)
		if not row or row.status == "Cleared":
			return
		dues = get_outstanding_dues(self.student, self.academic_year)
		row.dues_amount = dues
		row.status = "Cleared" if flt(dues) <= 0 else "Dues Outstanding"

	def set_summary(self):
		self.total_dues = flt(sum(flt(r.dues_amount) for r in self.clearances), 2)
		self.cleared_departments = sum(1 for r in self.clearances if r.status == "Cleared")
		self.pending_departments = len(self.clearances) - cint(self.cleared_departments)

		if not self.clearances:
			self.status = "Pending"
		elif cint(self.pending_departments) == 0:
			self.status = "Cleared"
		elif cint(self.cleared_departments):
			self.status = "Partially Cleared"
		else:
			self.status = "Pending"

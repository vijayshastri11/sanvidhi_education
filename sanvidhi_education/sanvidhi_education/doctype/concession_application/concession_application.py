# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt, today


class ConcessionApplication(Document):
	def validate(self):
		self.check_eligibility()
		self.check_duplicate()

	def before_submit(self):
		if self.workflow_state == "Draft":
			self.workflow_state = "Submitted"

	def on_submit(self):
		if self.workflow_state == "Approved":
			self.apply_to_fee_assignment()

	def on_update_after_submit(self):
		if self.workflow_state == "Approved" and not self.fee_assignment:
			self.apply_to_fee_assignment()

	# ------------------------------------------------------------ validation
	def check_eligibility(self):
		scheme = frappe.db.get_value(
			"Concession Scheme",
			self.concession_scheme,
			["max_family_income", "max_beneficiaries", "is_active", "scheme_name"],
			as_dict=True,
		)
		if not scheme:
			return
		if not cint(scheme.is_active):
			frappe.throw(f"{scheme.scheme_name} is not active.")
		if flt(scheme.max_family_income) and flt(self.annual_family_income) > flt(
			scheme.max_family_income
		):
			frappe.throw(
				f"Family income exceeds the ceiling of {scheme.max_family_income} for this scheme."
			)
		if cint(scheme.max_beneficiaries):
			count = frappe.db.count(
				"Concession Application",
				{
					"concession_scheme": self.concession_scheme,
					"academic_year": self.academic_year,
					"workflow_state": "Approved",
					"docstatus": 1,
					"name": ("!=", self.name or ""),
				},
			)
			if count >= cint(scheme.max_beneficiaries):
				frappe.msgprint(
					f"The beneficiary limit of {scheme.max_beneficiaries} is already reached.",
					indicator="orange",
					title="Quota exhausted",
				)

	def check_duplicate(self):
		existing = frappe.db.exists(
			"Concession Application",
			{
				"student": self.student,
				"academic_year": self.academic_year,
				"docstatus": 1,
				"workflow_state": ("in", ["Submitted", "Verified", "Approved"]),
				"name": ("!=", self.name or ""),
			},
		)
		if existing:
			frappe.throw(
				f"{self.student} already has an active concession application ({existing}) "
				f"for {self.academic_year}."
			)

	# --------------------------------------------------------------- actions
	def compute_sanctioned_amount(self):
		assignment = self.find_fee_assignment()
		if not assignment:
			return 0
		scheme = frappe.get_doc("Concession Scheme", self.concession_scheme)
		gross = flt(frappe.db.get_value("Fee Assignment", assignment, "gross_fee"))
		if scheme.concession_basis == "Fixed Amount":
			return flt(scheme.fixed_amount)
		return flt(gross * flt(scheme.percentage) / 100.0, 2)

	def find_fee_assignment(self):
		return frappe.db.get_value(
			"Fee Assignment",
			{"student": self.student, "academic_year": self.academic_year, "docstatus": 0},
			"name",
		) or frappe.db.get_value(
			"Fee Assignment",
			{"student": self.student, "academic_year": self.academic_year, "docstatus": 1},
			"name",
		)

	def apply_to_fee_assignment(self):
		assignment = self.find_fee_assignment()
		if not assignment:
			frappe.msgprint(
				"No Fee Assignment found for this student and year - link it manually.",
				indicator="orange",
			)
			return

		doc = frappe.get_doc("Fee Assignment", assignment)
		if doc.docstatus == 1:
			frappe.msgprint(
				f"Fee Assignment {assignment} is already submitted. Amend it to apply the "
				f"concession.",
				indicator="orange",
			)
			return

		doc.concession_scheme = self.concession_scheme
		doc.concession_application = self.name
		doc.save(ignore_permissions=True)
		self.db_set("fee_assignment", assignment)
		self.db_set("approval_date", self.approval_date or today())

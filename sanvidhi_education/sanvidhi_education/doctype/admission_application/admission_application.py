# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt, getdate, today


class AdmissionApplication(Document):
	def validate(self):
		self.set_applicant_name()
		self.validate_dates()
		self.validate_preferences()
		self.set_best_percentile()
		self.set_document_flag()

	def before_insert(self):
		self.pull_required_documents()

	def on_submit(self):
		if self.application_status == "Draft":
			self.db_set("application_status", "Submitted")
		self.create_student_applicant()
		self.update_enquiry()

	def on_cancel(self):
		self.db_set("application_status", "Withdrawn")

	# ------------------------------------------------------------ validation
	def set_applicant_name(self):
		self.applicant_name = " ".join(
			p for p in (self.first_name, self.middle_name, self.last_name) if p
		).strip()

	def validate_dates(self):
		if self.date_of_birth and getdate(self.date_of_birth) >= getdate(today()):
			frappe.throw("Date of Birth must be in the past.")
		cycle = frappe.db.get_value(
			"Admission Cycle",
			self.admission_cycle,
			["application_start_date", "application_end_date", "status"],
			as_dict=True,
		)
		if cycle and self.application_date:
			if getdate(self.application_date) > getdate(cycle.application_end_date):
				frappe.msgprint(
					"This application is dated after the admission cycle closed.",
					indicator="orange",
					alert=True,
				)

	def validate_preferences(self):
		orders, programs = set(), set()
		for row in self.program_preferences:
			if row.preference_order in orders:
				frappe.throw(f"Duplicate preference order {row.preference_order}.")
			if row.program in programs:
				frappe.throw(f"Programme {row.program} is listed more than once.")
			orders.add(row.preference_order)
			programs.add(row.program)

	def set_best_percentile(self):
		self.best_entrance_percentile = max(
			[flt(r.percentile) for r in self.entrance_scores] or [0]
		)

	def set_document_flag(self):
		mandatory = [d for d in self.documents if cint(d.is_mandatory)]
		self.documents_verified = 1 if mandatory and all(cint(d.verified) for d in mandatory) else 0

	def pull_required_documents(self):
		if self.documents or not self.admission_cycle:
			return
		required = frappe.db.get_value("Admission Cycle", self.admission_cycle, "required_documents")
		for name in [d.strip() for d in (required or "").splitlines() if d.strip()]:
			self.append("documents", {"document_name": name, "is_mandatory": 1})

	# --------------------------------------------------------------- actions
	def create_student_applicant(self):
		"""Mirror into ERPNext Education's Student Applicant so the native
		admission screens and reports keep working."""
		if self.student_applicant or not frappe.db.exists("DocType", "Student Applicant"):
			return
		applicant = frappe.new_doc("Student Applicant")
		applicant.first_name = self.first_name
		applicant.middle_name = self.middle_name
		applicant.last_name = self.last_name
		applicant.student_email_id = self.email
		applicant.student_mobile_number = self.mobile
		applicant.date_of_birth = self.date_of_birth
		applicant.gender = self.gender
		applicant.application_date = self.application_date
		if self.program_preferences:
			applicant.program = self.program_preferences[0].program
		if frappe.get_meta("Student Applicant").has_field("academic_year"):
			applicant.academic_year = frappe.db.get_value(
				"Admission Cycle", self.admission_cycle, "academic_year"
			)
		applicant.flags.ignore_mandatory = True
		applicant.insert(ignore_permissions=True)
		self.db_set("student_applicant", applicant.name)

	def update_enquiry(self):
		if self.admission_enquiry:
			frappe.db.set_value(
				"Admission Enquiry",
				self.admission_enquiry,
				{"status": "Applied", "admission_application": self.name},
			)

	@frappe.whitelist()
	def make_application_fee_invoice(self):
		if self.sales_invoice:
			frappe.throw("An invoice already exists for this application.")
		item = frappe.db.get_value("Admission Cycle", self.admission_cycle, "application_fee_item")
		if not item:
			frappe.throw("Set an Application Fee Item on the Admission Cycle first.")
		si = frappe.new_doc("Sales Invoice")
		si.due_date = today()
		si.append("items", {"item_code": item, "qty": 1, "rate": flt(self.application_fee)})
		si.flags.ignore_mandatory = True
		return si

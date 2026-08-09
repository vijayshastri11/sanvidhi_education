# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import add_days, cint, flt, today

from sanvidhi_education.utils.academics import get_outstanding_dues


class CertificateRequest(Document):
	def validate(self):
		self.set_student_details()
		self.set_sla()
		self.check_dues()
		self.check_duplicate()

	def before_submit(self):
		if self.workflow_state == "Draft":
			self.workflow_state = "Submitted"

	def on_update_after_submit(self):
		if self.workflow_state == "Approved" and not self.issued_certificate:
			self.issue()

	# ------------------------------------------------------------- internals
	def set_student_details(self):
		if not self.student:
			return
		enrollment = frappe.db.get_value(
			"Program Enrollment",
			{"student": self.student, "docstatus": 1},
			["program", "student_batch_name"],
			order_by="creation desc",
			as_dict=True,
		)
		if enrollment and not self.program:
			self.program = enrollment.program

	def set_sla(self):
		days = cint(frappe.db.get_value("Certificate Type", self.certificate_type, "sla_days"))
		if days and self.request_date:
			self.due_on = add_days(self.request_date, days)

	def check_dues(self):
		settings = frappe.db.get_value(
			"Certificate Type",
			self.certificate_type,
			["requires_no_dues", "fee_amount"],
			as_dict=True,
		)
		if not settings:
			return
		self.outstanding_dues = get_outstanding_dues(self.student)
		if cint(settings.requires_no_dues):
			if not self.no_dues_certificate and flt(self.outstanding_dues) > 0:
				frappe.msgprint(
					f"This certificate needs a No Dues Certificate. Outstanding dues: "
					f"{self.outstanding_dues}.",
					indicator="orange",
					title="No dues pending",
				)
		if flt(settings.fee_amount) and self.fee_status == "Not Applicable":
			self.fee_status = "Unpaid"

	def check_duplicate(self):
		if not cint(
			frappe.db.get_value("Certificate Type", self.certificate_type, "one_per_student")
		):
			return
		existing = frappe.db.exists(
			"Certificate Request",
			{
				"student": self.student,
				"certificate_type": self.certificate_type,
				"docstatus": 1,
				"workflow_state": ("in", ["Submitted", "Under Verification", "Approved", "Issued"]),
				"name": ("!=", self.name or ""),
			},
		)
		if existing:
			frappe.throw(f"An active request ({existing}) already exists for this certificate.")

	# --------------------------------------------------------------- actions
	@frappe.whitelist()
	def issue(self):
		"""Create the Issued Certificate and mark this request as issued."""
		if self.issued_certificate:
			frappe.throw(f"Already issued as {self.issued_certificate}.")

		certificate_type = frappe.get_doc("Certificate Type", self.certificate_type)
		if cint(certificate_type.requires_no_dues):
			cleared = self.no_dues_certificate and frappe.db.get_value(
				"No Dues Certificate", self.no_dues_certificate, "status"
			) == "Cleared"
			if not cleared:
				frappe.throw("A cleared No Dues Certificate is required before issuing.")
		if flt(certificate_type.fee_amount) and self.fee_status == "Unpaid":
			frappe.throw("Collect the certificate fee before issuing.")

		certificate = frappe.new_doc("Issued Certificate")
		certificate.certificate_request = self.name
		certificate.certificate_type = self.certificate_type
		certificate.student = self.student
		certificate.program = self.program
		certificate.roll_number = self.roll_number
		certificate.issue_date = today()
		certificate.flags.ignore_mandatory = True
		certificate.insert(ignore_permissions=True)
		certificate.submit()

		self.db_set("issued_certificate", certificate.name)
		self.db_set("workflow_state", "Issued")
		frappe.msgprint(
			f"Certificate {certificate.certificate_number} issued.",
			indicator="green",
			alert=True,
		)
		return certificate.name

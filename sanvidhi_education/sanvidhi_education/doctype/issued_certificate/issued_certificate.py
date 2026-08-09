# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import add_days, cint, get_url

from sanvidhi_education.utils.academics import next_number, setting


class IssuedCertificate(Document):
	def before_insert(self):
		self.set_numbers()

	def validate(self):
		self.set_validity()
		self.render_body()

	def on_submit(self):
		if self.certificate_request:
			frappe.db.set_value(
				"Certificate Request", self.certificate_request, "workflow_state", "Issued"
			)

	# ------------------------------------------------------------- internals
	def set_numbers(self):
		if not self.certificate_number:
			prefix = setting("certificate_number_prefix", "CERT") or "CERT"
			code = frappe.db.get_value(
				"Certificate Type", self.certificate_type, "certificate_code"
			)
			self.certificate_number = next_number(
				"Issued Certificate", "certificate_number", f"{prefix}/{code}/", width=5
			)
		if not self.verification_code:
			self.verification_code = frappe.generate_hash(length=16).upper()

	def set_validity(self):
		days = cint(frappe.db.get_value("Certificate Type", self.certificate_type, "validity_days"))
		if days and self.issue_date and not self.valid_till:
			self.valid_till = add_days(self.issue_date, days)
		base = setting("verification_base_url", "/verify-certificate")
		self.verification_url = f"{get_url()}{base}?code={self.verification_code}"

	def render_body(self):
		if self.certificate_body:
			return
		template = frappe.db.get_value(
			"Certificate Type", self.certificate_type, "body_template"
		)
		if not template:
			return
		context = {
			"student": frappe.get_doc("Student", self.student).as_dict(),
			"certificate": self.as_dict(),
			"institute": frappe.defaults.get_user_default("Company"),
		}
		try:
			self.certificate_body = frappe.render_template(template, context)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "Certificate template render failed")


@frappe.whitelist(allow_guest=True)
def verify(code):
	"""Public verification endpoint used by the QR code on every certificate."""
	if not code:
		return {"result": "Not Found"}

	name = frappe.db.get_value("Issued Certificate", {"verification_code": code}, "name")
	if not name:
		log(None, code, "Not Found")
		return {"result": "Not Found"}

	doc = frappe.get_doc("Issued Certificate", name)
	result = "Valid"
	if cint(doc.is_revoked):
		result = "Revoked"
	elif doc.valid_till and frappe.utils.getdate(doc.valid_till) < frappe.utils.getdate():
		result = "Expired"

	log(name, code, result)
	frappe.db.set_value(
		"Issued Certificate",
		name,
		{
			"verification_count": cint(doc.verification_count) + 1,
			"last_verified_on": frappe.utils.now_datetime(),
		},
		update_modified=False,
	)

	return {
		"result": result,
		"certificate_number": doc.certificate_number,
		"certificate_type": doc.certificate_type,
		"student_name": doc.student_name,
		"program": doc.program,
		"issue_date": str(doc.issue_date),
		"valid_till": str(doc.valid_till or ""),
	}


def log(certificate, code, result):
	try:
		frappe.get_doc(
			{
				"doctype": "Certificate Verification Log",
				"issued_certificate": certificate,
				"verification_code": code,
				"verified_on": frappe.utils.now_datetime(),
				"ip_address": frappe.local.request_ip,
				"user_agent": frappe.get_request_header("User-Agent"),
				"result": result,
			}
		).insert(ignore_permissions=True)
		frappe.db.commit()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Certificate verification log failed")

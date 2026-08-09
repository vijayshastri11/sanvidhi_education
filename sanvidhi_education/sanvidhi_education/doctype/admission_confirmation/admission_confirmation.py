# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint


class AdmissionConfirmation(Document):
	def validate(self):
		self.validate_application()

	def on_submit(self):
		self.create_student()
		self.create_program_enrollment()
		if cint(self.create_fee_assignment):
			self.make_fee_assignment()
		frappe.db.set_value(
			"Admission Application", self.admission_application, "application_status", "Admitted"
		)
		frappe.get_doc("Admission Cycle", self.admission_cycle).update_seat_counts()

	def on_cancel(self):
		frappe.db.set_value(
			"Admission Application", self.admission_application, "application_status", "Allotted"
		)

	# ------------------------------------------------------------ validation
	def validate_application(self):
		app = frappe.db.get_value(
			"Admission Application",
			self.admission_application,
			["docstatus", "application_status", "documents_verified", "allotted_program"],
			as_dict=True,
		)
		if not app:
			frappe.throw("Admission Application not found.")
		if app.docstatus != 1:
			frappe.throw("The Admission Application must be submitted first.")
		if not cint(app.documents_verified):
			frappe.msgprint(
				"Documents for this applicant are not fully verified.",
				title="Verification pending",
				indicator="orange",
			)
		if app.allotted_program and self.program != app.allotted_program:
			frappe.throw(
				f"Programme differs from the allotted programme ({app.allotted_program})."
			)

	# --------------------------------------------------------------- actions
	def create_student(self):
		if self.student:
			return
		app = frappe.get_doc("Admission Application", self.admission_application)
		student = frappe.new_doc("Student")
		student.first_name = app.first_name
		student.middle_name = app.middle_name
		student.last_name = app.last_name
		student.date_of_birth = app.date_of_birth
		student.gender = app.gender
		student.student_email_id = app.email
		student.student_mobile_number = app.mobile
		student.joining_date = self.enrolment_date or self.confirmation_date
		if app.student_applicant and frappe.get_meta("Student").has_field("student_applicant"):
			student.student_applicant = app.student_applicant
		if frappe.get_meta("Student").has_field("blood_group") and app.blood_group:
			student.blood_group = app.blood_group
		student.flags.ignore_mandatory = True
		student.insert(ignore_permissions=True)
		self.db_set("student", student.name)

	def create_program_enrollment(self):
		if self.program_enrollment or not self.student:
			return
		enrollment = frappe.new_doc("Program Enrollment")
		enrollment.student = self.student
		enrollment.program = self.program
		enrollment.academic_year = self.academic_year
		enrollment.academic_term = self.academic_term
		enrollment.enrollment_date = self.enrolment_date or self.confirmation_date
		if self.student_batch_name and frappe.get_meta("Program Enrollment").has_field(
			"student_batch_name"
		):
			enrollment.student_batch_name = self.student_batch_name
		enrollment.flags.ignore_mandatory = True
		enrollment.insert(ignore_permissions=True)
		enrollment.submit()
		self.db_set("program_enrollment", enrollment.name)

	def make_fee_assignment(self):
		if self.fee_assignment or not self.fee_plan:
			return
		assignment = frappe.new_doc("Fee Assignment")
		assignment.student = self.student
		assignment.program = self.program
		assignment.academic_year = self.academic_year
		assignment.fee_plan = self.fee_plan
		assignment.program_enrollment = self.program_enrollment
		assignment.concession_scheme = self.concession_scheme
		assignment.company = frappe.db.get_value("Admission Cycle", self.admission_cycle, "company")
		assignment.flags.ignore_mandatory = True
		assignment.insert(ignore_permissions=True)
		self.db_set("fee_assignment", assignment.name)
		frappe.msgprint(
			f"Fee Assignment {assignment.name} created in draft.",
			alert=True,
			indicator="green",
		)

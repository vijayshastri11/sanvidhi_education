# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, getdate, today


class CampusNotice(Document):
	def validate(self):
		if self.valid_till and getdate(self.valid_till) < getdate(self.notice_date):
			frappe.throw("Valid Till cannot be before the notice date.")
		if self.status == "Published" and self.valid_till:
			if getdate(self.valid_till) < getdate(today()):
				self.status = "Expired"
		self.recipients_count = len(self.get_recipients())

	def on_update(self):
		if (
			self.status == "Published"
			and not cint(self.notification_sent)
			and (cint(self.send_email) or cint(self.send_sms))
		):
			self.notify()

	# ------------------------------------------------------------- audience
	def get_recipients(self):
		students = self.get_students()
		emails = set()

		if cint(self.for_students):
			for student in students:
				email = frappe.db.get_value("Student", student, "student_email_id")
				if email:
					emails.add(email)

		if cint(self.for_guardians) and students:
			guardians = frappe.get_all(
				"Student Guardian",
				filters={"parent": ("in", students)},
				pluck="guardian",
			)
			for guardian in set(guardians):
				email = frappe.db.get_value("Guardian", guardian, "email_address")
				if email:
					emails.add(email)

		if cint(self.for_faculty):
			filters = {"status": "Active"}
			if self.department:
				filters["department"] = self.department
			for employee in frappe.get_all("Employee", filters=filters, pluck="name"):
				email = frappe.db.get_value("Employee", employee, "company_email") or \
					frappe.db.get_value("Employee", employee, "personal_email")
				if email:
					emails.add(email)

		return sorted(emails)

	def get_students(self):
		if self.student_group:
			return frappe.get_all(
				"Student Group Student",
				filters={"parent": self.student_group, "active": 1},
				pluck="student",
			)
		filters = {"docstatus": 1}
		if self.program:
			filters["program"] = self.program
		if self.academic_year:
			filters["academic_year"] = self.academic_year
		return list(set(frappe.get_all("Program Enrollment", filters=filters, pluck="student")))

	def notify(self):
		recipients = self.get_recipients()
		if not recipients:
			return
		if cint(self.send_email):
			frappe.sendmail(
				recipients=recipients,
				subject=f"[{self.notice_type}] {self.title}",
				message=self.content,
				reference_doctype=self.doctype,
				reference_name=self.name,
				attachments=(
					[{"file_url": self.attachment}] if self.attachment else None
				),
				queue="long",
			)
		self.db_set("notification_sent", 1)
		self.db_set("recipients_count", len(recipients))

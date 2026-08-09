# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe

from sanvidhi_education.utils.academics import setting


def after_insert(doc, method=None):
	"""Give every new student a portal login and, optionally, an LMS account."""
	if not doc.student_email_id:
		return
	if not frappe.db.exists("User", doc.student_email_id):
		return

	user = frappe.get_doc("User", doc.student_email_id)
	if "Student" not in [r.role for r in user.roles]:
		user.append("roles", {"role": "Student"})
		user.flags.ignore_permissions = True
		user.save()

	if setting("lms_auto_enroll") and frappe.db.exists("DocType", "LMS Course"):
		frappe.enqueue(
			"sanvidhi_education.events.student.enroll_in_lms",
			student=doc.name,
			queue="short",
			enqueue_after_commit=True,
		)


def enroll_in_lms(student):
	"""Placeholder hand-off to Frappe Learning; enrolment happens per batch."""
	frappe.logger("sanvidhi_education").info(f"LMS auto-enrol queued for {student}")

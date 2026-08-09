# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt

from sanvidhi_education.utils.academics import (
	get_attendance_percentage,
	get_outstanding_dues,
	setting,
)


class HallTicket(Document):
	def validate(self):
		self.pull_papers()
		self.evaluate_eligibility()

	def before_submit(self):
		if self.eligibility_status.startswith("Blocked") and not self.override_reason:
			frappe.throw(
				"This student is blocked. Record an override reason before issuing the hall ticket."
			)
		if self.eligibility_status == "Condonation Required" and not cint(self.condonation_granted):
			frappe.throw("Attendance condonation has not been granted for this student.")

	def on_submit(self):
		if not self.qr_code:
			self.db_set("qr_code", frappe.generate_hash(length=12).upper())

	# ------------------------------------------------------------- internals
	def pull_papers(self):
		if self.papers or not self.examination_event:
			return
		event = frappe.get_doc("Examination Event", self.examination_event)
		for row in event.schedule:
			self.append(
				"papers",
				{
					"course": row.course,
					"course_name": row.course_name,
					"exam_date": row.exam_date,
					"from_time": row.from_time,
					"attempt_type": "Regular",
				},
			)

	def evaluate_eligibility(self):
		event = frappe.db.get_value(
			"Examination Event",
			self.examination_event,
			[
				"academic_year",
				"academic_term",
				"min_attendance_percentage",
				"allow_condonation",
				"condonation_min_percentage",
				"block_on_fee_dues",
				"max_dues_allowed",
			],
			as_dict=True,
		)
		if not event:
			return

		self.attendance_percentage = get_attendance_percentage(
			self.student, event.academic_year, event.academic_term
		)
		self.outstanding_dues = get_outstanding_dues(self.student, event.academic_year)

		min_attendance = flt(event.min_attendance_percentage) or flt(
			setting("min_attendance_percentage", 75)
		)
		floor = flt(event.condonation_min_percentage) or flt(
			setting("condonation_floor_percentage", 65)
		)
		max_dues = flt(event.max_dues_allowed) or flt(setting("max_dues_allowed", 0))

		status = "Eligible"
		if flt(self.attendance_percentage) < min_attendance:
			if cint(event.allow_condonation) and flt(self.attendance_percentage) >= floor:
				status = "Condonation Required"
			else:
				status = "Blocked - Attendance"

		if status == "Eligible" and cint(event.block_on_fee_dues):
			if flt(self.outstanding_dues) > max_dues:
				status = "Blocked - Fees"

		if cint(self.condonation_granted) and status == "Condonation Required":
			status = "Eligible"

		self.eligibility_status = status

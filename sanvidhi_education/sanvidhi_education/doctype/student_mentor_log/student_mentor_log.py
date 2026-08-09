# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt

from sanvidhi_education.utils.academics import get_attendance_percentage, get_outstanding_dues


class StudentMentorLog(Document):
	def validate(self):
		self.pull_snapshot()

	def pull_snapshot(self):
		if not self.student:
			return
		self.attendance_percentage = get_attendance_percentage(self.student, self.academic_year)
		self.fee_outstanding = get_outstanding_dues(self.student)

		result = frappe.db.get_value(
			"Student Result",
			{"student": self.student, "docstatus": 1},
			["sgpa", "backlog_count"],
			order_by="creation desc",
			as_dict=True,
		)
		if result:
			self.last_sgpa = flt(result.sgpa)
			self.backlog_count = result.backlog_count

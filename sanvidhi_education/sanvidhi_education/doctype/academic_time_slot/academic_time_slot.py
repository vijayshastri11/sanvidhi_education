# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import time_diff_in_seconds


class AcademicTimeSlot(Document):
	def validate(self):
		if self.from_time and self.to_time:
			seconds = time_diff_in_seconds(self.to_time, self.from_time)
			if seconds <= 0:
				frappe.throw("To Time must be after From Time.")
			self.duration_minutes = int(seconds / 60)

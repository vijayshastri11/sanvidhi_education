# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import add_months, cint, getdate


class LabEquipment(Document):
	def validate(self):
		self.set_next_calibration()
		self.sync_status()

	def set_next_calibration(self):
		if not cint(self.requires_calibration):
			self.next_calibration_date = None
			return
		if self.last_calibration_date and cint(self.calibration_frequency_months):
			self.next_calibration_date = add_months(
				getdate(self.last_calibration_date), cint(self.calibration_frequency_months)
			)

	def sync_status(self):
		if (
			cint(self.requires_calibration)
			and self.next_calibration_date
			and getdate(self.next_calibration_date) < getdate()
			and self.status == "Working"
		):
			self.status = "Calibration Due"

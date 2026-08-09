# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt


class ReservationCategory(Document):
	def validate(self):
		if flt(self.reservation_percentage) > 100:
			frappe.throw("Reservation percentage cannot exceed 100.")
		if flt(self.relaxation_percentage) > 100:
			frappe.throw("Relaxation percentage cannot exceed 100.")

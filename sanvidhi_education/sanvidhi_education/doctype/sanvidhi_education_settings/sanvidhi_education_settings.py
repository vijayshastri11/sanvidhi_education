# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt


class SanvidhiEducationSettings(Document):
	def validate(self):
		if flt(self.min_attendance_percentage) > 100:
			frappe.throw("Minimum attendance cannot exceed 100%.")
		if flt(self.condonation_floor_percentage) > flt(self.min_attendance_percentage):
			frappe.throw(
				"The condonation floor must be below the minimum attendance requirement."
			)
		if flt(self.co_target_attainment_level) > 3:
			frappe.throw("The NBA attainment scale runs from 0 to 3.")
		if (
			flt(self.direct_weightage) + flt(self.indirect_weightage)
			!= 100
		):
			frappe.throw("Direct and indirect attainment weightage must total 100%.")
		if cint(self.sync_with_lms) and not frappe.db.exists("DocType", "LMS Course"):
			frappe.throw("Frappe Learning is not installed, so LMS sync cannot be enabled.")

	def on_update(self):
		frappe.cache().delete_value("sanvidhi_education_settings")

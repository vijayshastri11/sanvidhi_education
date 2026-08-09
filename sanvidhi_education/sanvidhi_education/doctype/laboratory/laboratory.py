# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt


class Laboratory(Document):
	def validate(self):
		if cint(self.batch_size) > cint(self.capacity):
			frappe.throw("Practical batch size cannot exceed the lab capacity.")
		if self.warehouse:
			company = frappe.db.get_value("Warehouse", self.warehouse, "company")
			if company and company != self.company:
				frappe.throw(
					f"Warehouse {self.warehouse} belongs to {company}, not {self.company}."
				)

	@frappe.whitelist()
	def consumption_this_year(self):
		"""Total value issued from this lab in the current fiscal year."""
		return flt(
			frappe.db.sql(
				"""select sum(total_value) from `tabLab Consumable Issue`
				where laboratory = %s and docstatus = 1
				  and issue_date >= %s""",
				(self.name, frappe.defaults.get_user_default("year_start_date")),
			)[0][0]
		)

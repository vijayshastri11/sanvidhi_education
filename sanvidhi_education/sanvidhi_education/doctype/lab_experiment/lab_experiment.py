# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt


class LabExperiment(Document):
	def validate(self):
		total = 0.0
		for row in self.consumables:
			if not flt(row.rate):
				row.rate = flt(
					frappe.db.get_value("Item", row.item_code, "valuation_rate")
				) or flt(frappe.db.get_value("Item", row.item_code, "last_purchase_rate"))
			row.amount = flt(flt(row.quantity_per_batch) * flt(row.rate), 2)
			total += row.amount
		self.estimated_cost_per_batch = flt(total, 2)

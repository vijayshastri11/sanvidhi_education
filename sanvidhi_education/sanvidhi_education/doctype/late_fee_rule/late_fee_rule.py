# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt


class LateFeeRule(Document):
	def validate(self):
		if self.charge_type == "Slab" and not self.slabs:
			frappe.throw("Add at least one slab for a slab-based rule.")
		previous = None
		for row in sorted(self.slabs, key=lambda r: cint(r.from_day)):
			if cint(row.to_day) < cint(row.from_day):
				frappe.throw(f"Slab {row.idx}: To Day cannot be before From Day.")
			if previous and cint(row.from_day) <= cint(previous.to_day):
				frappe.throw("Slab day ranges must not overlap.")
			previous = row

	def compute(self, outstanding, days_overdue):
		"""Late fee for an outstanding amount that is `days_overdue` days late."""
		days = cint(days_overdue) - cint(self.grace_days)
		if days <= 0 or flt(outstanding) <= 0:
			return 0.0

		if self.charge_type == "Fixed per Day":
			amount = flt(self.amount) * days
		elif self.charge_type == "Fixed per Week":
			amount = flt(self.amount) * ((days + 6) // 7)
		elif self.charge_type == "Fixed per Month":
			amount = flt(self.amount) * ((days + 29) // 30)
		elif self.charge_type == "Percentage of Outstanding":
			amount = flt(outstanding) * flt(self.percentage) / 100.0
		else:
			amount = 0.0
			for row in self.slabs:
				if cint(row.from_day) <= days <= cint(row.to_day):
					amount = flt(row.amount)
					break

		if flt(self.maximum_late_fee):
			amount = min(amount, flt(self.maximum_late_fee))
		return flt(amount, 2)

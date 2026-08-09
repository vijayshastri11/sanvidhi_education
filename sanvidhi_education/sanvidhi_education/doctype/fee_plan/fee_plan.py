# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt


class FeePlan(Document):
	def validate(self):
		self.set_totals()
		self.validate_instalments()

	def set_totals(self):
		self.total_fee = flt(sum(flt(r.amount) for r in self.components), 2)
		self.total_instalment_amount = flt(sum(flt(r.amount) for r in self.instalments), 2)

	def validate_instalments(self):
		if not self.instalments:
			return

		numbers = [cint(r.instalment_number) for r in self.instalments]
		if len(numbers) != len(set(numbers)):
			frappe.throw("Instalment numbers must be unique.")

		if any(flt(r.percentage) for r in self.instalments):
			total_pct = sum(flt(r.percentage) for r in self.instalments)
			if abs(total_pct - 100) > 0.01:
				frappe.throw(f"Instalment percentages add up to {total_pct}%, not 100%.")
			for row in self.instalments:
				row.amount = flt(flt(self.total_fee) * flt(row.percentage) / 100.0, 2)
			self.set_totals()

		if abs(flt(self.total_instalment_amount) - flt(self.total_fee)) > 1:
			frappe.throw(
				f"Instalments total {self.total_instalment_amount} but the fee plan totals "
				f"{self.total_fee}."
			)

	def on_update(self):
		if self.status == "Approved":
			self.supersede_older_versions()

	def supersede_older_versions(self):
		others = frappe.get_all(
			"Fee Plan",
			filters={
				"name": ("!=", self.name),
				"program": self.program,
				"academic_year": self.academic_year,
				"year_of_study": self.year_of_study,
				"reservation_category": self.reservation_category or "",
				"status": "Approved",
			},
			pluck="name",
		)
		for name in others:
			frappe.db.set_value("Fee Plan", name, "status", "Superseded")

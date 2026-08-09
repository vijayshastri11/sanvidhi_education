# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, getdate


class AdmissionCycle(Document):
	def validate(self):
		if getdate(self.application_end_date) < getdate(self.application_start_date):
			frappe.throw("Application close date cannot be before the open date.")
		self.validate_seat_matrix()
		self.set_totals()

	def validate_seat_matrix(self):
		seen = set()
		for row in self.seat_matrix:
			key = (row.program, row.reservation_category, cint(row.lateral_entry))
			if key in seen:
				frappe.throw(
					f"Row {row.idx}: duplicate seat matrix entry for {row.program} / "
					f"{row.reservation_category}."
				)
			seen.add(key)
			if cint(row.sanctioned_seats) < 0:
				frappe.throw(f"Row {row.idx}: sanctioned seats cannot be negative.")
			row.vacant_seats = cint(row.sanctioned_seats) - cint(row.allotted_seats)

	def set_totals(self):
		self.total_sanctioned_seats = sum(cint(r.sanctioned_seats) for r in self.seat_matrix)
		self.total_allotted_seats = sum(cint(r.allotted_seats) for r in self.seat_matrix)

	def update_seat_counts(self):
		"""Recount allotted / confirmed seats from live documents."""
		for row in self.seat_matrix:
			row.allotted_seats = frappe.db.count(
				"Seat Allotment Entry",
				{
					"program": row.program,
					"reservation_category": row.reservation_category,
					"docstatus": 1,
					"reporting_status": ("!=", "Cancelled"),
				},
			)
			row.confirmed_seats = frappe.db.count(
				"Admission Confirmation",
				{
					"admission_cycle": self.name,
					"program": row.program,
					"reservation_category": row.reservation_category,
					"docstatus": 1,
				},
			)
			row.vacant_seats = cint(row.sanctioned_seats) - cint(row.allotted_seats)
		self.set_totals()
		self.save(ignore_permissions=True)

	@frappe.whitelist()
	def get_required_documents(self):
		return [d.strip() for d in (self.required_documents or "").splitlines() if d.strip()]

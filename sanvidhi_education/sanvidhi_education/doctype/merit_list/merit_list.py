# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt


class MeritList(Document):
	def validate(self):
		self.rank_entries()
		self.total_candidates = len(self.entries)

	def on_submit(self):
		for row in self.entries:
			frappe.db.set_value(
				"Admission Application", row.admission_application, "merit_rank", row.rank
			)

	# ---------------------------------------------------------------- ranking
	def rank_entries(self):
		for row in self.entries:
			row.score = flt(self.compute_score(row.admission_application), 4)

		ordered = sorted(
			self.entries,
			key=lambda r: (-flt(r.score), r.tie_breaker or "", r.admission_application),
		)
		self.entries = ordered
		for index, row in enumerate(self.entries, start=1):
			row.rank = index
			row.idx = index

	def compute_score(self, application):
		app = frappe.db.get_value(
			"Admission Application",
			application,
			["best_entrance_percentile", "hsc_percentage"],
			as_dict=True,
		)
		if not app:
			return 0

		if self.ranking_basis == "Entrance Percentile":
			return flt(app.best_entrance_percentile)
		if self.ranking_basis == "Qualifying Percentage":
			return flt(app.hsc_percentage)
		if self.ranking_basis == "Entrance Marks":
			marks = frappe.db.get_value(
				"Entrance Score",
				{"parent": application, "parenttype": "Admission Application"},
				"max(marks_obtained)",
			)
			return flt(marks)
		return self.evaluate_composite(app)

	def evaluate_composite(self, app):
		"""Evaluate the composite formula in a sandbox with only known names."""
		if not self.composite_formula:
			frappe.throw("Composite Formula is required for a composite merit list.")
		context = {
			"percentile": flt(app.best_entrance_percentile),
			"hsc_percentage": flt(app.hsc_percentage),
		}
		try:
			return flt(frappe.safe_eval(self.composite_formula, None, context))
		except Exception as exc:
			frappe.throw(f"Could not evaluate the composite formula: {exc}")

	@frappe.whitelist()
	def fetch_applications(self):
		"""Pull every verified application for this cycle / programme / category."""
		filters = {
			"admission_cycle": self.admission_cycle,
			"docstatus": 1,
			"application_status": ("in", ["Submitted", "Under Verification", "Verified"]),
		}
		if self.reservation_category:
			filters["reservation_category"] = self.reservation_category

		applications = frappe.get_all(
			"Admission Application",
			filters=filters,
			fields=["name", "applicant_name", "reservation_category", "date_of_birth"],
		)
		self.entries = []
		for app in applications:
			if not self.has_preference(app.name):
				continue
			self.append(
				"entries",
				{
					"admission_application": app.name,
					"applicant_name": app.applicant_name,
					"reservation_category": app.reservation_category,
					"tie_breaker": str(app.date_of_birth or ""),
				},
			)
		self.rank_entries()
		return len(self.entries)

	def has_preference(self, application):
		return bool(
			frappe.db.exists(
				"Application Program Preference",
				{"parent": application, "program": self.program},
			)
		)

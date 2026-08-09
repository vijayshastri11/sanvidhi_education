# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint


class SeatAllotment(Document):
	def validate(self):
		self.validate_capacity()
		self.set_totals()

	def on_submit(self):
		for row in self.entries:
			frappe.db.set_value(
				"Admission Application",
				row.admission_application,
				{"application_status": "Allotted", "allotted_program": row.program},
			)
			self.mark_preference(row)
		self.refresh_cycle()

	def on_cancel(self):
		for row in self.entries:
			frappe.db.set_value(
				"Admission Application",
				row.admission_application,
				{"application_status": "Verified", "allotted_program": None},
			)
		self.refresh_cycle()

	# ------------------------------------------------------------- internals
	def validate_capacity(self):
		counts = {}
		for row in self.entries:
			key = (row.program, row.reservation_category)
			counts[key] = counts.get(key, 0) + 1

		for (program, category), count in counts.items():
			matrix = frappe.db.get_value(
				"Seat Matrix Entry",
				{
					"parent": self.admission_cycle,
					"program": program,
					"reservation_category": category,
				},
				["sanctioned_seats", "allotted_seats"],
				as_dict=True,
			)
			if not matrix:
				frappe.throw(
					f"No seat matrix row for {program} / {category} in {self.admission_cycle}."
				)
			available = cint(matrix.sanctioned_seats) - cint(matrix.allotted_seats)
			if count > available:
				frappe.msgprint(
					f"{program} / {category}: allotting {count} against {available} vacant seats.",
					title="Seat matrix exceeded",
					indicator="red",
				)

	def set_totals(self):
		self.total_allotted = len(self.entries)
		self.total_reported = sum(1 for r in self.entries if r.reporting_status == "Reported")

	def mark_preference(self, row):
		name = frappe.db.get_value(
			"Application Program Preference",
			{"parent": row.admission_application, "program": row.program},
			"name",
		)
		if name:
			frappe.db.set_value("Application Program Preference", name, "allotted", 1)

	def refresh_cycle(self):
		if self.admission_cycle:
			frappe.get_doc("Admission Cycle", self.admission_cycle).update_seat_counts()

	# ---------------------------------------------------------------- actions
	@frappe.whitelist()
	def pull_from_merit_list(self):
		if not self.merit_list:
			frappe.throw("Select a Merit List first.")
		merit = frappe.get_doc("Merit List", self.merit_list)
		vacancy = self.get_vacancy(merit.program, merit.reservation_category)
		self.entries = []
		for row in sorted(merit.entries, key=lambda r: cint(r.rank)):
			if len(self.entries) >= vacancy:
				break
			self.append(
				"entries",
				{
					"admission_application": row.admission_application,
					"applicant_name": row.applicant_name,
					"program": merit.program,
					"reservation_category": row.reservation_category or merit.reservation_category,
					"reporting_status": "Allotted",
				},
			)
		self.set_totals()
		return len(self.entries)

	def get_vacancy(self, program, category):
		matrix = frappe.db.get_value(
			"Seat Matrix Entry",
			{
				"parent": self.admission_cycle,
				"program": program,
				"reservation_category": category,
			},
			["sanctioned_seats", "allotted_seats"],
			as_dict=True,
		)
		if not matrix:
			return 0
		return max(cint(matrix.sanctioned_seats) - cint(matrix.allotted_seats), 0)

	@frappe.whitelist()
	def import_cap_file(self):
		"""Read the attached CSV and build allotment rows.

		Expected header: application, program, category, cap_seat_id
		"""
		import csv
		import io

		if not self.import_file:
			frappe.throw("Attach a CAP allotment file first.")

		content = frappe.get_doc("File", {"file_url": self.import_file}).get_content()
		if isinstance(content, bytes):
			content = content.decode("utf-8", errors="ignore")

		self.entries = []
		for line in csv.DictReader(io.StringIO(content)):
			application = (line.get("application") or "").strip()
			if not application:
				continue
			if not frappe.db.exists("Admission Application", application):
				frappe.msgprint(f"Skipped unknown application {application}.", alert=True)
				continue
			self.append(
				"entries",
				{
					"admission_application": application,
					"applicant_name": frappe.db.get_value(
						"Admission Application", application, "applicant_name"
					),
					"program": (line.get("program") or "").strip(),
					"reservation_category": (line.get("category") or "").strip(),
					"cap_seat_id": (line.get("cap_seat_id") or "").strip(),
					"reporting_status": "Allotted",
				},
			)
		self.set_totals()
		return len(self.entries)

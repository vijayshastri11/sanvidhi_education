# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt


class FacultyWorkload(Document):
	def validate(self):
		self.set_employee()
		self.compute()

	def set_employee(self):
		if not self.employee and self.instructor:
			self.employee = frappe.db.get_value("Instructor", self.instructor, "employee")

	def compute(self):
		teaching = practical = mentoring = total = 0.0
		for row in self.details:
			row.weighted_hours = flt(flt(row.periods_per_week) * flt(row.weightage), 2)
			total += row.weighted_hours
			if row.session_type in ("Lecture", "Tutorial"):
				teaching += flt(row.periods_per_week)
			elif row.session_type == "Practical":
				practical += flt(row.periods_per_week)
			elif row.session_type == "Mentoring":
				mentoring += flt(row.periods_per_week)

		self.teaching_hours = flt(teaching, 2)
		self.practical_hours = flt(practical, 2)
		self.mentoring_hours = flt(mentoring, 2)
		self.total_weighted_hours = flt(total, 2)
		self.set_norm_status()

	def set_norm_status(self):
		norm = self.workload_norm or self.guess_norm()
		if not norm:
			self.norm_status = "No norm configured"
			return
		self.workload_norm = norm
		limits = frappe.db.get_value(
			"Workload Norm", norm, ["min_hours_per_week", "max_hours_per_week"], as_dict=True
		)
		if flt(self.total_weighted_hours) < flt(limits.min_hours_per_week):
			self.norm_status = f"Under-loaded (min {flt(limits.min_hours_per_week)} hrs)"
		elif flt(self.total_weighted_hours) > flt(limits.max_hours_per_week):
			self.norm_status = f"Over-loaded (max {flt(limits.max_hours_per_week)} hrs)"
		else:
			self.norm_status = "Within norm"

	def guess_norm(self):
		if not self.designation:
			return None
		return frappe.db.get_value("Workload Norm", {"designation": self.designation}, "name")

	@frappe.whitelist()
	def pull_from_timetable(self):
		"""Rebuild the detail table from every published timetable plan."""
		plans = frappe.get_all(
			"Timetable Plan",
			filters={
				"docstatus": 1,
				"academic_year": self.academic_year,
				"status": ("in", ["Published", "Revised"]),
			},
			pluck="name",
		)
		if self.academic_term:
			plans = [
				p
				for p in plans
				if frappe.db.get_value("Timetable Plan", p, "academic_term") == self.academic_term
			]

		self.details = []
		if not plans:
			self.compute()
			return 0

		rows = frappe.get_all(
			"Timetable Slot",
			filters={"parent": ("in", plans), "instructor": self.instructor},
			fields=["parent", "course", "session_type", "weightage"],
		)
		grouped = {}
		for row in rows:
			group = frappe.db.get_value("Timetable Plan", row.parent, "student_group")
			key = (row.course, group, row.session_type)
			grouped.setdefault(key, {"periods": 0, "weightage": flt(row.weightage) or 1})
			grouped[key]["periods"] += 1

		for (course, group, session_type), data in grouped.items():
			self.append(
				"details",
				{
					"course": course,
					"student_group": group,
					"session_type": session_type,
					"periods_per_week": data["periods"],
					"weightage": data["weightage"],
				},
			)
		self.compute()
		return len(self.details)

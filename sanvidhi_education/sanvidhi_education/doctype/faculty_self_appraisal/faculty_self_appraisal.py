# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt


class FacultySelfAppraisal(Document):
	def validate(self):
		self.set_employee()
		self.summarise_teaching()
		self.summarise_scores()

	def set_employee(self):
		if not self.employee and self.instructor:
			self.employee = frappe.db.get_value("Instructor", self.instructor, "employee")
		if not self.department and self.employee:
			self.department = frappe.db.get_value("Employee", self.employee, "department")

	# ---------------------------------------------------------------- totals
	def summarise_teaching(self):
		hours = results = feedback = 0.0
		result_rows = feedback_rows = 0
		for row in self.teaching:
			hours += flt(row.periods_per_week)
			if flt(row.result_percentage):
				results += flt(row.result_percentage)
				result_rows += 1
			if flt(row.feedback_score):
				feedback += flt(row.feedback_score)
				feedback_rows += 1

		self.total_teaching_hours = flt(hours, 2)
		self.average_result_percentage = flt(results / result_rows, 2) if result_rows else 0
		self.average_feedback_score = flt(feedback / feedback_rows, 2) if feedback_rows else 0

	def summarise_scores(self):
		self.self_claimed_score = flt(sum(flt(r.claimed_score) for r in self.api_scores), 2)
		self.verified_score = flt(sum(flt(r.verified_score) for r in self.api_scores), 2)
		if not self.api_scoring_scheme:
			return
		scheme = frappe.get_doc("API Scoring Scheme", self.api_scoring_scheme)
		maximum = flt(scheme.max_total_score) or 100
		self.score_percentage = flt(flt(self.verified_score) * 100.0 / maximum, 2)
		self.performance_band = scheme.band_for(self.verified_score)

	# --------------------------------------------------------------- actions
	@frappe.whitelist()
	def pull_records(self):
		"""Fill teaching, activities and category scores from live ERP data."""
		self.pull_teaching()
		self.pull_activities()
		self.build_api_scores()
		self.summarise_teaching()
		self.summarise_scores()
		return {
			"teaching": len(self.teaching),
			"activities": len(self.activities),
			"categories": len(self.api_scores),
		}

	def pull_teaching(self):
		workloads = frappe.get_all(
			"Faculty Workload",
			filters={
				"instructor": self.instructor,
				"academic_year": self.academic_year,
				"docstatus": ("<", 2),
			},
			pluck="name",
		)
		self.teaching = []
		for name in workloads:
			workload = frappe.get_doc("Faculty Workload", name)
			for row in workload.details:
				if row.session_type == "Mentoring":
					continue
				self.append(
					"teaching",
					{
						"course": row.course,
						"student_group": row.student_group,
						"academic_term": workload.academic_term,
						"periods_per_week": row.periods_per_week,
						"result_percentage": self.result_percentage(row.course),
						"feedback_score": self.feedback_score(row.course),
					},
				)

	def result_percentage(self, course):
		value = frappe.db.sql(
			"""select avg(m.pass_percentage) from `tabMarks Entry` m
			where m.docstatus = 1 and m.course = %s and m.instructor = %s""",
			(course, self.instructor),
		)
		return flt(value[0][0]) if value and value[0][0] else 0

	def feedback_score(self, course):
		return flt(
			frappe.db.get_value(
				"Student Feedback Score",
				{
					"instructor": self.instructor,
					"course": course,
					"academic_year": self.academic_year,
				},
				"average_score",
			)
		)

	def pull_activities(self):
		self.activities = []

		publications = frappe.get_all(
			"Research Publication",
			filters={"instructor": self.instructor},
			fields=["name", "title", "publication_type", "api_score", "indexing"],
		)
		for row in publications:
			self.append(
				"activities",
				{
					"activity_group": "Research",
					"activity": f"{row.publication_type}: {row.title}",
					"count": 1,
					"claimed_score": flt(row.api_score) or self.publication_score(row.indexing),
					"reference_doctype": "Research Publication",
					"reference_name": row.name,
				},
			)

		fdps = frappe.get_all(
			"Faculty Development Record",
			filters={
				"instructor": self.instructor,
				"status": ("in", ["Attended", "Certificate Received"]),
			},
			fields=["name", "program_title", "activity_type", "api_score", "duration_days"],
		)
		for row in fdps:
			self.append(
				"activities",
				{
					"activity_group": "Professional Development",
					"activity": f"{row.activity_type}: {row.program_title}",
					"count": 1,
					"claimed_score": flt(row.api_score),
					"reference_doctype": "Faculty Development Record",
					"reference_name": row.name,
				},
			)

	def publication_score(self, indexing):
		return {
			"SCI": 15,
			"SCIE": 15,
			"SCOPUS": 10,
			"Web of Science": 12,
			"UGC CARE": 8,
			"ESCI": 8,
		}.get(indexing, 5)

	def build_api_scores(self):
		if not self.api_scoring_scheme:
			frappe.throw("Select an API Scoring Scheme first.")
		scheme = frappe.get_doc("API Scoring Scheme", self.api_scoring_scheme)

		claimed_by_group = {}
		for row in self.activities:
			claimed_by_group[row.activity_group] = claimed_by_group.get(
				row.activity_group, 0
			) + flt(row.claimed_score)
		claimed_by_group["Teaching"] = self.teaching_score()

		self.api_scores = []
		for category in scheme.categories:
			claimed = flt(claimed_by_group.get(category.activity_group, 0))
			# each category can only carry its share of the group's claim
			claimed = min(claimed, flt(category.max_score))
			self.append(
				"api_scores",
				{
					"category_code": category.category_code,
					"category_name": category.category_name,
					"max_score": category.max_score,
					"claimed_score": flt(claimed, 2),
					"verified_score": flt(claimed, 2),
				},
			)
			claimed_by_group[category.activity_group] = max(
				flt(claimed_by_group.get(category.activity_group, 0)) - claimed, 0
			)

	def teaching_score(self):
		"""Indicative: syllabus coverage, result and feedback each carry a third."""
		if not self.teaching:
			return 0
		coverage = flt(
			sum(flt(r.syllabus_coverage) for r in self.teaching) / len(self.teaching)
		)
		result = flt(self.average_result_percentage)
		feedback = flt(self.average_feedback_score) * 20.0
		return flt((coverage + result + feedback) / 3.0 * 0.5, 2)

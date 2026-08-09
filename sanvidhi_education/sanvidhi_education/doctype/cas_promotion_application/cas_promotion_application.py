# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, date_diff, flt, getdate, today


class CASPromotionApplication(Document):
	def validate(self):
		self.compute_service()
		self.summarise_appraisals()
		self.set_eligibility()

	def compute_service(self):
		reference = self.date_of_last_promotion or self.date_of_joining
		if reference:
			self.years_in_present_grade = flt(
				date_diff(self.application_date or today(), getdate(reference)) / 365.25, 2
			)

	def summarise_appraisals(self):
		scores = [flt(r.verified_score) for r in self.appraisals if flt(r.verified_score)]
		self.average_api_score = flt(sum(scores) / len(scores), 2) if scores else 0
		self.publications_count = frappe.db.count(
			"Research Publication", {"instructor": self.instructor}
		)
		self.fdp_days = flt(
			frappe.db.sql(
				"""select sum(duration_days) from `tabFaculty Development Record`
				where instructor = %s and status in ('Attended', 'Certificate Received')""",
				(self.instructor,),
			)[0][0]
		)

	def set_eligibility(self):
		self.eligible = (
			1
			if flt(self.years_in_present_grade) >= flt(self.required_years)
			and flt(self.average_api_score) > 0
			else 0
		)

	def before_submit(self):
		if not cint(self.eligible):
			frappe.throw(
				"This applicant does not meet the minimum service or appraisal requirement."
			)

	@frappe.whitelist()
	def pull_appraisals(self):
		rows = frappe.get_all(
			"Faculty Self Appraisal",
			filters={"instructor": self.instructor, "docstatus": 1},
			fields=["name", "academic_year", "verified_score", "performance_band"],
			order_by="academic_year desc",
			limit=int(self.required_years or 4) + 1,
		)
		self.appraisals = []
		for row in rows:
			self.append(
				"appraisals",
				{
					"faculty_self_appraisal": row.name,
					"academic_year": row.academic_year,
					"verified_score": row.verified_score,
					"performance_band": row.performance_band,
				},
			)
		self.summarise_appraisals()
		self.set_eligibility()
		return len(self.appraisals)

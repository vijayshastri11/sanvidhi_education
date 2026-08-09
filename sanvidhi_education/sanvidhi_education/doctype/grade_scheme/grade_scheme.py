# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt


class GradeScheme(Document):
	def validate(self):
		self.validate_bands()
		self.validate_default()

	def validate_bands(self):
		if not self.grades:
			frappe.throw("Add at least one grade row.")
		rows = sorted(self.grades, key=lambda r: flt(r.from_percentage))
		previous = None
		for row in rows:
			if flt(row.to_percentage) < flt(row.from_percentage):
				frappe.throw(f"Grade {row.grade}: To % cannot be less than From %.")
			if flt(row.grade_point) > flt(self.max_grade_point):
				frappe.throw(
					f"Grade {row.grade}: grade point exceeds the scheme maximum of "
					f"{self.max_grade_point}."
				)
			if previous and flt(row.from_percentage) <= flt(previous.to_percentage) - 0.01:
				frappe.throw(
					f"Grade bands overlap between {previous.grade} and {row.grade}."
				)
			previous = row

	def validate_default(self):
		if cint(self.is_default):
			frappe.db.sql(
				"update `tabGrade Scheme` set is_default = 0 where name != %s", (self.name,)
			)

	@frappe.whitelist()
	def grade_for(self, percentage):
		from sanvidhi_education.utils.academics import get_grade

		grade, point, is_pass = get_grade(percentage, self)
		return {"grade": grade, "grade_point": point, "is_pass": is_pass}

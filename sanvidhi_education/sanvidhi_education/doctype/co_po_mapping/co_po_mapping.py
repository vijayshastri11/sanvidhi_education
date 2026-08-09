# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt


class COPOMapping(Document):
	def validate(self):
		self.validate_rows()
		self.set_average()

	def validate_rows(self):
		seen = set()
		for row in self.mapping:
			key = (row.course_outcome, row.program_outcome)
			if key in seen:
				frappe.throw(
					f"Row {row.idx}: {row.course_outcome} is mapped to "
					f"{row.program_outcome} more than once."
				)
			seen.add(key)
			if cint(row.correlation) not in (0, 1, 2, 3):
				frappe.throw("Correlation must be 0, 1, 2 or 3.")
			course = frappe.db.get_value("Course Outcome", row.course_outcome, "course")
			if course != self.course:
				frappe.throw(
					f"Row {row.idx}: {row.course_outcome} does not belong to {self.course}."
				)

	def set_average(self):
		values = [cint(r.correlation) for r in self.mapping if cint(r.correlation)]
		self.average_correlation = flt(sum(values) / len(values), 2) if values else 0

	@frappe.whitelist()
	def build_matrix(self):
		"""Seed the matrix with every CO of the course against every PO of the
		programme, leaving the correlation at zero for the coordinator to fill."""
		cos = frappe.get_all(
			"Course Outcome",
			filters={"course": self.course, "is_active": 1},
			fields=["name", "co_code"],
			order_by="co_code",
		)
		pos = frappe.get_all(
			"Program Outcome",
			filters=[
				["is_active", "=", 1],
				["program", "in", [self.program, ""]],
			],
			fields=["name", "po_code"],
			order_by="outcome_type, po_code",
		)
		if not cos or not pos:
			frappe.throw("Define Course Outcomes and Programme Outcomes first.")

		existing = {(r.course_outcome, r.program_outcome) for r in self.mapping}
		for co in cos:
			for po in pos:
				if (co.name, po.name) in existing:
					continue
				self.append(
					"mapping",
					{
						"course_outcome": co.name,
						"co_code": co.co_code,
						"program_outcome": po.name,
						"po_code": po.po_code,
						"correlation": "0",
					},
				)
		return len(self.mapping)

# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt


class POAttainment(Document):
	def validate(self):
		levels = [flt(r.attainment_level) for r in self.attainment]
		self.average_po_attainment = flt(sum(levels) / len(levels), 2) if levels else 0

	@frappe.whitelist()
	def compute_attainment(self):
		"""PO attainment = sum(CO attainment x CO-PO correlation) / sum(correlation)
		across every course of the programme in the selected academic year."""
		co_levels = self.get_co_levels()
		if not co_levels:
			frappe.throw("No submitted CO Attainment records found for this programme and year.")

		pos = frappe.get_all(
			"Program Outcome",
			filters=[["is_active", "=", 1], ["program", "in", [self.program, ""]]],
			fields=["name", "po_code"],
			order_by="outcome_type, po_code",
		)
		mappings = self.get_mappings()

		self.attainment = []
		for po in pos:
			weighted = correlation_sum = 0.0
			for (co, mapped_po), correlation in mappings.items():
				if mapped_po != po.name or co not in co_levels:
					continue
				weighted += flt(co_levels[co]) * cint(correlation)
				correlation_sum += cint(correlation)

			level = flt(weighted / correlation_sum, 2) if correlation_sum else 0
			target = 2.0
			self.append(
				"attainment",
				{
					"program_outcome": po.name,
					"po_code": po.po_code,
					"weighted_sum": flt(weighted, 3),
					"correlation_sum": flt(correlation_sum, 3),
					"attainment_level": level,
					"target_level": target,
					"target_met": 1 if level >= target else 0,
				},
			)

		self.courses_considered = len(co_levels)
		self.validate()
		return len(self.attainment)

	def get_co_levels(self):
		rows = frappe.db.sql(
			"""select d.course_outcome, avg(d.final_attainment) as level
			from `tabCO Attainment Detail` d
			inner join `tabCO Attainment` a on a.name = d.parent
			where a.docstatus = 1 and a.program = %s and a.academic_year = %s
			group by d.course_outcome""",
			(self.program, self.academic_year),
			as_dict=True,
		)
		return {r.course_outcome: flt(r.level) for r in rows}

	def get_mappings(self):
		rows = frappe.db.sql(
			"""select d.course_outcome, d.program_outcome, d.correlation
			from `tabCO PO Mapping Detail` d
			inner join `tabCO PO Mapping` m on m.name = d.parent
			where m.docstatus = 1 and m.program = %s""",
			(self.program,),
			as_dict=True,
		)
		return {(r.course_outcome, r.program_outcome): r.correlation for r in rows}

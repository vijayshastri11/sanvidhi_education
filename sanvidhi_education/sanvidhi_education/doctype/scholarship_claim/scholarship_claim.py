# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt, today


class ScholarshipClaim(Document):
	def validate(self):
		self.set_totals()
		self.validate_duplicates()

	def on_submit(self):
		self.create_accrual_entry()

	def set_totals(self):
		self.total_students = len(self.students)
		self.total_claimed = flt(sum(flt(r.claimed_amount) for r in self.students), 2)
		self.total_sanctioned = flt(sum(flt(r.sanctioned_amount) for r in self.students), 2)
		self.total_received = flt(sum(flt(r.received_amount) for r in self.students), 2)

	def validate_duplicates(self):
		seen = set()
		for row in self.students:
			if row.student in seen:
				frappe.throw(f"{row.student} appears more than once in this claim.")
			seen.add(row.student)

	# --------------------------------------------------------------- actions
	@frappe.whitelist()
	def fetch_eligible_students(self):
		"""Every student with an approved concession or matching category who has
		not already been claimed for under this scheme and year."""
		scheme = frappe.get_doc("Scholarship Scheme", self.scholarship_scheme)
		assignments = frappe.get_all(
			"Fee Assignment",
			filters={
				"academic_year": self.academic_year,
				"docstatus": 1,
				"scholarship_scheme": self.scholarship_scheme,
			},
			fields=["student", "student_name", "program"],
		)
		claimed = set(
			frappe.db.sql_list(
				"""select s.student from `tabScholarship Claim Student` s
				inner join `tabScholarship Claim` c on c.name = s.parent
				where c.docstatus = 1 and c.scholarship_scheme = %s and c.academic_year = %s""",
				(self.scholarship_scheme, self.academic_year),
			)
		)
		existing = {r.student for r in self.students}
		for row in assignments:
			if row.student in claimed or row.student in existing:
				continue
			self.append(
				"students",
				{
					"student": row.student,
					"student_name": row.student_name,
					"program": row.program,
					"claimed_amount": flt(scheme.amount_per_student),
					"status": "Claimed",
				},
			)
		self.set_totals()
		return len(self.students)

	def create_accrual_entry(self):
		"""Debit scholarship receivable, credit scholarship income."""
		if self.journal_entry:
			return
		scheme = frappe.db.get_value(
			"Scholarship Scheme",
			self.scholarship_scheme,
			["receivable_account", "income_account", "cost_center", "disbursement_mode"],
			as_dict=True,
		)
		if not scheme or not (scheme.receivable_account and scheme.income_account):
			frappe.msgprint(
				"Set the receivable and income accounts on the Scholarship Scheme to post "
				"the accrual automatically.",
				alert=True,
			)
			return
		if scheme.disbursement_mode == "Direct to Student (DBT)":
			return
		if not flt(self.total_claimed):
			return

		entry = frappe.new_doc("Journal Entry")
		entry.voucher_type = "Journal Entry"
		entry.company = self.company
		entry.posting_date = self.claim_date or today()
		entry.user_remark = f"Scholarship claim {self.name} - {self.scholarship_scheme}"
		entry.append(
			"accounts",
			{
				"account": scheme.receivable_account,
				"debit_in_account_currency": flt(self.total_claimed),
				"cost_center": scheme.cost_center,
			},
		)
		entry.append(
			"accounts",
			{
				"account": scheme.income_account,
				"credit_in_account_currency": flt(self.total_claimed),
				"cost_center": scheme.cost_center,
			},
		)
		entry.flags.ignore_mandatory = True
		entry.insert(ignore_permissions=True)
		self.db_set("journal_entry", entry.name)
		frappe.msgprint(f"Journal Entry {entry.name} created in draft.", alert=True)

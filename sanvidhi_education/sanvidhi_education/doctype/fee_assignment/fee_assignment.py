# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt, getdate, today


class FeeAssignment(Document):
	def validate(self):
		self.pull_plan()
		self.apply_concession()
		self.compute_totals()
		self.build_instalments()

	def on_submit(self):
		if cint(self.create_fees_on_submit):
			self.create_education_fees()

	def on_cancel(self):
		self.cancel_education_fees()

	# ------------------------------------------------------------- build-up
	def pull_plan(self):
		if self.components or not self.fee_plan:
			return
		plan = frappe.get_doc("Fee Plan", self.fee_plan)
		for row in plan.components:
			if row.component_type == "Optional":
				continue
			self.append(
				"components",
				{
					"fee_category": row.fee_category,
					"amount": row.amount,
					"component_type": row.component_type,
					"income_account": row.income_account,
					"is_opted": 1,
				},
			)
		if not self.cost_center:
			self.cost_center = plan.cost_center

	def apply_concession(self):
		scheme_name = self.concession_scheme
		if self.concession_application and not scheme_name:
			scheme_name = frappe.db.get_value(
				"Concession Application", self.concession_application, "concession_scheme"
			)
		for row in self.components:
			row.concession = 0

		if not scheme_name:
			self.concession_amount = 0
			self.set_net_amounts()
			return

		scheme = frappe.get_doc("Concession Scheme", scheme_name)
		eligible = [r for r in self.components if cint(r.is_opted)]

		if scheme.concession_basis == "Fixed Amount":
			self.distribute_fixed(eligible, flt(scheme.fixed_amount))
		elif scheme.concession_basis == "Percentage of Total Fee":
			for row in eligible:
				row.concession = flt(flt(row.amount) * flt(scheme.percentage) / 100.0, 2)
		else:
			rates = {r.fee_category: flt(r.percentage) for r in scheme.applicable_heads}
			for row in eligible:
				pct = rates.get(row.fee_category, 0)
				row.concession = flt(flt(row.amount) * pct / 100.0, 2)

		sanctioned = flt(
			frappe.db.get_value(
				"Concession Application", self.concession_application, "sanctioned_amount"
			)
			if self.concession_application
			else 0
		)
		if sanctioned:
			self.distribute_fixed(eligible, sanctioned)

		self.concession_amount = flt(sum(flt(r.concession) for r in self.components), 2)
		self.set_net_amounts()

	def distribute_fixed(self, rows, amount):
		total = sum(flt(r.amount) for r in rows) or 1
		for row in rows:
			row.concession = flt(amount * flt(row.amount) / total, 2)

	def set_net_amounts(self):
		for row in self.components:
			row.net_amount = flt(flt(row.amount) - flt(row.concession), 2)

	def compute_totals(self):
		self.gross_fee = flt(sum(flt(r.amount) for r in self.components if cint(r.is_opted)), 2)
		self.concession_amount = flt(
			sum(flt(r.concession) for r in self.components if cint(r.is_opted)), 2
		)
		self.total_relief = flt(
			flt(self.concession_amount) + flt(self.scholarship_amount) + flt(self.other_adjustment),
			2,
		)
		self.net_payable = flt(flt(self.gross_fee) - flt(self.total_relief), 2)
		if flt(self.net_payable) < 0:
			frappe.throw("Total relief exceeds the gross fee.")
		self.refresh_payment_status()

	def build_instalments(self):
		if self.instalments or not self.fee_plan:
			return
		plan = frappe.get_doc("Fee Plan", self.fee_plan)
		if not plan.instalments:
			self.append(
				"instalments",
				{
					"instalment_number": 1,
					"label": "Full Payment",
					"due_date": today(),
					"amount": self.net_payable,
					"status": "Unpaid",
				},
			)
			return

		net = flt(self.net_payable)
		gross = flt(self.gross_fee) or 1
		running = 0.0
		for index, row in enumerate(plan.instalments, start=1):
			share = flt(row.amount) / gross
			amount = flt(net * share, 2)
			if index == len(plan.instalments):
				amount = flt(net - running, 2)
			running += amount
			self.append(
				"instalments",
				{
					"instalment_number": row.instalment_number,
					"label": row.label,
					"due_date": row.due_date,
					"amount": amount,
					"outstanding": amount,
					"status": "Unpaid",
				},
			)

	def refresh_payment_status(self):
		paid = late = 0.0
		for row in self.instalments:
			row.outstanding = flt(flt(row.amount) - flt(row.paid_amount), 2)
			paid += flt(row.paid_amount)
			late += flt(row.late_fee)
			if flt(row.paid_amount) <= 0:
				row.status = (
					"Overdue"
					if row.due_date and getdate(row.due_date) < getdate(today())
					else "Unpaid"
				)
			elif flt(row.outstanding) > 0:
				row.status = "Partially Paid"
			else:
				row.status = "Paid"
		self.total_paid = flt(paid, 2)
		self.late_fee_charged = flt(late, 2)
		self.outstanding_amount = flt(flt(self.net_payable) + late - paid, 2)

	# ---------------------------------------------------------------- output
	def create_education_fees(self):
		"""One ERPNext Education 'Fees' document per instalment."""
		if not frappe.db.exists("DocType", "Fees"):
			frappe.msgprint(
				"ERPNext Education is not installed - Fees documents were not created.",
				alert=True,
			)
			return

		for row in self.instalments:
			if row.fees:
				continue
			fee = frappe.new_doc("Fees")
			fee.student = self.student
			fee.program = self.program
			fee.academic_year = self.academic_year
			fee.company = self.company
			fee.due_date = row.due_date
			fee.posting_date = today()
			fee.cost_center = self.cost_center
			ratio = flt(row.amount) / (flt(self.net_payable) or 1)
			for component in self.components:
				if not cint(component.is_opted):
					continue
				amount = flt(flt(component.net_amount) * ratio, 2)
				if amount <= 0:
					continue
				fee.append(
					"components",
					{"fees_category": component.fee_category, "amount": amount},
				)
			fee.flags.ignore_mandatory = True
			try:
				fee.insert(ignore_permissions=True)
				fee.submit()
				row.db_set("fees", fee.name)
			except Exception:
				frappe.log_error(
					frappe.get_traceback(), f"Fees creation failed for {self.name} #{row.idx}"
				)

	def cancel_education_fees(self):
		for row in self.instalments:
			if row.fees and frappe.db.exists("Fees", row.fees):
				doc = frappe.get_doc("Fees", row.fees)
				if doc.docstatus == 1:
					doc.cancel()

	# --------------------------------------------------------------- helpers
	@frappe.whitelist()
	def sync_payments(self):
		"""Refresh paid amounts from the linked Education Fees documents."""
		for row in self.instalments:
			if not row.fees:
				continue
			paid = flt(frappe.db.get_value("Fees", row.fees, "grand_total")) - flt(
				frappe.db.get_value("Fees", row.fees, "outstanding_amount")
			)
			row.paid_amount = flt(paid, 2)
		self.refresh_payment_status()
		self.db_update()
		for row in self.instalments:
			row.db_update()
		return self.outstanding_amount

	def apply_late_fee(self):
		rule_name = frappe.db.get_value("Fee Plan", self.fee_plan, "late_fee_rule")
		if not rule_name:
			return 0
		rule = frappe.get_doc("Late Fee Rule", rule_name)
		if not cint(rule.is_active):
			return 0

		charged = 0.0
		for row in self.instalments:
			if row.status not in ("Unpaid", "Partially Paid", "Overdue") or not row.due_date:
				continue
			days = (getdate(today()) - getdate(row.due_date)).days
			if days <= 0:
				continue
			fee = rule.compute(row.outstanding, days)
			if flt(fee) != flt(row.late_fee):
				row.db_set("late_fee", fee)
				charged += flt(fee)
		self.refresh_payment_status()
		self.db_update()
		return charged

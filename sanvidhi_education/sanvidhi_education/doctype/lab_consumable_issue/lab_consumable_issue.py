# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt, today


class LabConsumableIssue(Document):
	def validate(self):
		self.set_rates_and_stock()
		self.validate_availability()

	def on_submit(self):
		if cint(self.create_stock_entry):
			self.make_stock_entry()

	def on_cancel(self):
		if self.stock_entry and frappe.db.exists("Stock Entry", self.stock_entry):
			entry = frappe.get_doc("Stock Entry", self.stock_entry)
			if entry.docstatus == 1:
				entry.cancel()

	# ------------------------------------------------------------- internals
	def set_rates_and_stock(self):
		total = 0.0
		for row in self.items:
			row.available_qty = flt(
				frappe.db.get_value(
					"Bin", {"item_code": row.item_code, "warehouse": self.warehouse}, "actual_qty"
				)
			)
			if not flt(row.rate):
				row.rate = flt(frappe.db.get_value("Item", row.item_code, "valuation_rate"))
			row.amount = flt(flt(row.quantity) * flt(row.rate), 2)
			total += row.amount
		self.total_value = flt(total, 2)

	def validate_availability(self):
		for row in self.items:
			if flt(row.quantity) <= 0:
				frappe.throw(f"Row {row.idx}: quantity must be greater than zero.")
			if flt(row.quantity) > flt(row.available_qty):
				frappe.msgprint(
					f"Row {row.idx}: issuing {row.quantity} of {row.item_code} against "
					f"{row.available_qty} in stock at {self.warehouse}.",
					title="Insufficient stock",
					indicator="orange",
				)

	# --------------------------------------------------------------- actions
	def make_stock_entry(self):
		"""Material Issue against the lab cost centre - consumption hits the
		expense account, so the lab budget and the GL always agree."""
		if self.stock_entry:
			return

		entry = frappe.new_doc("Stock Entry")
		entry.stock_entry_type = "Material Issue"
		entry.purpose = "Material Issue"
		entry.company = self.company
		entry.posting_date = self.issue_date or today()
		entry.set_posting_time = 1
		for row in self.items:
			entry.append(
				"items",
				{
					"item_code": row.item_code,
					"qty": row.quantity,
					"uom": row.uom,
					"s_warehouse": self.warehouse,
					"cost_center": self.cost_center,
					"expense_account": self.expense_account,
					"batch_no": row.batch_no,
				},
			)
		entry.flags.ignore_mandatory = True
		try:
			entry.insert(ignore_permissions=True)
			entry.submit()
			self.db_set("stock_entry", entry.name)
		except Exception as exc:
			frappe.log_error(frappe.get_traceback(), f"Stock Entry failed for {self.name}")
			frappe.throw(f"Could not post the Stock Entry: {exc}")

# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt, today


class LabConsumableIndent(Document):
	def validate(self):
		self.set_stock_and_amounts()
		self.check_budget()

	def on_submit(self):
		if self.workflow_state == "Draft":
			self.db_set("workflow_state", "Submitted")

	def on_update_after_submit(self):
		if self.workflow_state in ("HOD Approved", "Budget Checked") and cint(
			self.create_material_request
		):
			if not self.material_request:
				self.make_material_request()

	# ------------------------------------------------------------- internals
	def set_stock_and_amounts(self):
		total = 0.0
		for row in self.items:
			if self.warehouse:
				row.current_stock = flt(
					frappe.db.get_value(
						"Bin",
						{"item_code": row.item_code, "warehouse": self.warehouse},
						"actual_qty",
					)
				)
			if not flt(row.estimated_rate):
				row.estimated_rate = flt(
					frappe.db.get_value("Item", row.item_code, "last_purchase_rate")
				) or flt(frappe.db.get_value("Item", row.item_code, "valuation_rate"))
			row.amount = flt(flt(row.quantity) * flt(row.estimated_rate), 2)
			total += row.amount
		self.total_estimated_value = flt(total, 2)

	def check_budget(self):
		"""Soft budget check against the lab's annual consumable budget."""
		if not self.laboratory:
			return
		budget = flt(
			frappe.db.get_value("Laboratory", self.laboratory, "annual_consumable_budget")
		)
		if not budget:
			self.budget_available = 0
			return

		spent = flt(
			frappe.db.sql(
				"""select sum(total_estimated_value) from `tabLab Consumable Indent`
				where laboratory = %s and docstatus = 1 and name != %s
				  and workflow_state not in ('Rejected', 'Closed')""",
				(self.laboratory, self.name or ""),
			)[0][0]
		)
		self.budget_available = flt(budget - spent, 2)
		if flt(self.total_estimated_value) > flt(self.budget_available):
			frappe.msgprint(
				f"This indent of {self.total_estimated_value} exceeds the remaining lab budget "
				f"of {self.budget_available}.",
				title="Budget exceeded",
				indicator="red",
			)

	# --------------------------------------------------------------- actions
	@frappe.whitelist()
	def make_material_request(self):
		"""Hand the indent over to the Buying module as a Material Request."""
		if self.material_request:
			frappe.throw(f"Material Request {self.material_request} already exists.")

		request = frappe.new_doc("Material Request")
		request.material_request_type = "Purchase"
		request.company = self.company
		request.transaction_date = today()
		request.schedule_date = self.required_by
		for row in self.items:
			request.append(
				"items",
				{
					"item_code": row.item_code,
					"qty": row.quantity,
					"uom": row.uom,
					"schedule_date": self.required_by,
					"warehouse": self.warehouse,
					"cost_center": self.cost_center,
					"description": row.description or row.item_name,
				},
			)
		request.flags.ignore_mandatory = True
		request.insert(ignore_permissions=True)
		self.db_set("material_request", request.name)
		self.db_set("workflow_state", "Material Requested")
		frappe.msgprint(
			f"Material Request {request.name} created in draft.", alert=True, indicator="green"
		)
		return request.name

	@frappe.whitelist()
	def sync_procurement_status(self):
		"""Pull ordered / received quantities back from the Buying documents."""
		if not self.material_request:
			return
		for row in self.items:
			ordered = flt(
				frappe.db.get_value(
					"Material Request Item",
					{"parent": self.material_request, "item_code": row.item_code},
					"ordered_qty",
				)
			)
			received = flt(
				frappe.db.get_value(
					"Material Request Item",
					{"parent": self.material_request, "item_code": row.item_code},
					"received_qty",
				)
			)
			row.db_set("ordered_quantity", ordered)
			row.db_set("received_quantity", received)

		if all(flt(r.received_quantity) >= flt(r.quantity) for r in self.items):
			self.db_set("workflow_state", "Received")
		elif any(flt(r.ordered_quantity) for r in self.items):
			self.db_set("workflow_state", "Ordered")

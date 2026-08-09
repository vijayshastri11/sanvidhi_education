# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt


class ExperimentSchedule(Document):
	def validate(self):
		if not self.experiments:
			frappe.throw("Add at least one experiment.")
		self.validate_lab_availability()

	def on_submit(self):
		if cint(self.auto_create_issue):
			self.create_consumable_issue()

	def validate_lab_availability(self):
		clash = frappe.db.exists(
			"Experiment Schedule",
			{
				"name": ("!=", self.name or ""),
				"laboratory": self.laboratory,
				"schedule_date": self.schedule_date,
				"time_slot": self.time_slot,
				"docstatus": 1,
				"status": ("!=", "Cancelled"),
			},
		)
		if clash and self.time_slot:
			frappe.throw(
				f"{self.laboratory} is already booked in this slot by {clash}."
			)

	def create_consumable_issue(self):
		if self.lab_consumable_issue:
			return

		requirements = {}
		for row in self.experiments:
			experiment = frappe.get_doc("Lab Experiment", row.lab_experiment)
			for item in experiment.consumables:
				qty = flt(item.quantity_per_batch) * (cint(row.batches) or 1)
				key = item.item_code
				requirements.setdefault(key, {"qty": 0, "uom": item.uom, "rate": flt(item.rate)})
				requirements[key]["qty"] += qty

		if not requirements:
			return

		issue = frappe.new_doc("Lab Consumable Issue")
		issue.laboratory = self.laboratory
		issue.issue_date = self.schedule_date
		issue.issued_to = self.instructor
		issue.student_group = self.student_group
		issue.experiment_schedule = self.name
		issue.issue_purpose = "Practical Session"
		issue.company = frappe.db.get_value("Laboratory", self.laboratory, "company")
		issue.warehouse = frappe.db.get_value("Laboratory", self.laboratory, "warehouse")
		for item_code, data in requirements.items():
			issue.append(
				"items",
				{
					"item_code": item_code,
					"quantity": data["qty"],
					"uom": data["uom"],
					"rate": data["rate"],
				},
			)
		issue.flags.ignore_mandatory = True
		issue.insert(ignore_permissions=True)
		self.db_set("lab_consumable_issue", issue.name)
		frappe.msgprint(
			f"Consumable Issue {issue.name} created in draft.", alert=True, indicator="green"
		)

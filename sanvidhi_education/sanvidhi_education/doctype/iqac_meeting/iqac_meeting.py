# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, getdate, today


class IQACMeeting(Document):
	def validate(self):
		self.open_actions = sum(1 for r in self.action_items if r.status != "Completed")
		self.overdue_actions = sum(
			1
			for r in self.action_items
			if r.status != "Completed"
			and r.target_date
			and getdate(r.target_date) < getdate(today())
		)

	def on_update(self):
		if self.status == "Minutes Approved":
			self.create_todos()

	def create_todos(self):
		for row in self.action_items:
			if row.status == "Completed" or not row.responsible:
				continue
			exists = frappe.db.exists(
				"ToDo",
				{
					"reference_type": self.doctype,
					"reference_name": self.name,
					"description": ("like", f"%{row.action_point[:60]}%"),
					"status": "Open",
				},
			)
			if exists:
				continue
			frappe.get_doc(
				{
					"doctype": "ToDo",
					"allocated_to": row.responsible,
					"date": row.target_date,
					"priority": "Medium",
					"reference_type": self.doctype,
					"reference_name": self.name,
					"description": f"IQAC action: {row.action_point}",
				}
			).insert(ignore_permissions=True)

# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class InvigilationDuty(Document):
	def validate(self):
		self.total_duties = len(self.duties)
		self.validate_double_booking()

	def validate_double_booking(self):
		seen = set()
		for row in self.duties:
			if row.instructor in seen:
				frappe.throw(
					f"{row.instructor} has been given more than one duty in this slot."
				)
			seen.add(row.instructor)

		if not self.duty_date or not self.time_slot:
			return
		for row in self.duties:
			clash = frappe.db.sql(
				"""select d.parent from `tabInvigilation Duty Detail` d
				inner join `tabInvigilation Duty` i on i.name = d.parent
				where i.docstatus = 1 and i.name != %s and i.duty_date = %s
				  and i.time_slot = %s and d.instructor = %s limit 1""",
				(self.name or "", self.duty_date, self.time_slot, row.instructor),
			)
			if clash:
				frappe.throw(
					f"{row.instructor} is already on duty in {clash[0][0]} for this slot."
				)

	@frappe.whitelist()
	def auto_assign(self):
		"""Assign free instructors to rooms from the seating plan for the date."""
		plan = frappe.db.get_value(
			"Seating Plan",
			{"examination_event": self.examination_event, "exam_date": self.duty_date,
			 "docstatus": 1},
			"name",
		)
		if not plan:
			frappe.throw("Submit a Seating Plan for this date first.")

		rooms = frappe.get_all(
			"Seating Plan Room", filters={"parent": plan}, pluck="room"
		)
		busy = self.get_busy_instructors()
		available = [
			i.name
			for i in frappe.get_all("Instructor", filters={"status": "Active"}, fields=["name"])
			if i.name not in busy
		]
		if not available:
			available = frappe.get_all("Instructor", pluck="name")

		self.duties = []
		for index, room in enumerate(rooms):
			if index >= len(available):
				frappe.msgprint("Ran out of available instructors.", indicator="orange")
				break
			instructor = available[index]
			self.append(
				"duties",
				{
					"instructor": instructor,
					"instructor_name": frappe.db.get_value(
						"Instructor", instructor, "instructor_name"
					),
					"room": room,
					"duty_type": "Invigilator",
				},
			)
		self.total_duties = len(self.duties)
		return len(self.duties)

	def get_busy_instructors(self):
		if not (self.duty_date and self.time_slot):
			return set()
		rows = frappe.db.sql(
			"""select d.instructor from `tabInvigilation Duty Detail` d
			inner join `tabInvigilation Duty` i on i.name = d.parent
			where i.docstatus = 1 and i.duty_date = %s and i.time_slot = %s""",
			(self.duty_date, self.time_slot),
		)
		return {r[0] for r in rows}

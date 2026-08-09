# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import random

import frappe
from frappe.model.document import Document
from frappe.utils import cint


class SeatingPlan(Document):
	def validate(self):
		self.total_students = len(self.allocation)
		self.total_rooms = len(self.rooms)
		self.validate_capacity()
		self.refresh_room_counts()

	def on_submit(self):
		for row in self.allocation:
			self.stamp_hall_ticket(row)

	def validate_capacity(self):
		capacity = sum(cint(r.capacity) for r in self.rooms)
		if self.allocation and len(self.allocation) > capacity:
			frappe.throw(
				f"{len(self.allocation)} students allocated but total room capacity is {capacity}."
			)
		seats = [(r.room, r.seat_number) for r in self.allocation]
		if len(seats) != len(set(seats)):
			frappe.throw("The same seat has been allotted to more than one student.")

	def refresh_room_counts(self):
		counts = {}
		for row in self.allocation:
			counts[row.room] = counts.get(row.room, 0) + 1
		for room in self.rooms:
			room.allotted = counts.get(room.room, 0)

	def stamp_hall_ticket(self, row):
		ticket = frappe.db.get_value(
			"Hall Ticket",
			{
				"examination_event": self.examination_event,
				"student": row.student,
				"docstatus": 1,
			},
			"name",
		)
		if not ticket:
			return
		frappe.db.set_value("Hall Ticket", ticket, "seat_number", row.seat_number)
		paper = frappe.db.get_value(
			"Hall Ticket Course", {"parent": ticket, "course": row.course}, "name"
		)
		if paper:
			frappe.db.set_value(
				"Hall Ticket Course", paper, {"room": row.room, "seat_number": row.seat_number}
			)

	@frappe.whitelist()
	def allocate(self):
		"""Fill the allocation table from eligible hall tickets."""
		if not self.rooms:
			frappe.throw("Add at least one room.")

		tickets = frappe.get_all(
			"Hall Ticket",
			filters={
				"examination_event": self.examination_event,
				"docstatus": 1,
				"eligibility_status": ("in", ["Eligible", "Condonation Required"]),
			},
			fields=["name", "student", "student_name", "program"],
			order_by="program asc, student asc",
		)
		if not tickets:
			frappe.throw("No submitted, eligible hall tickets found for this event.")

		if self.allocation_method == "Random":
			random.shuffle(tickets)
		elif self.allocation_method == "Alternate Programme":
			tickets = self.interleave_by_program(tickets)

		course = self.course_for_date()
		self.allocation = []
		index = 0
		for room in self.rooms:
			columns = cint(room.columns_count) or 1
			for seat in range(1, cint(room.capacity) + 1):
				if index >= len(tickets):
					break
				ticket = tickets[index]
				self.append(
					"allocation",
					{
						"student": ticket.student,
						"student_name": ticket.student_name,
						"course": course,
						"room": room.room,
						"seat_number": f"{room.room}-{str(seat).zfill(3)}",
						"row_no": ((seat - 1) // columns) + 1,
						"column_no": ((seat - 1) % columns) + 1,
					},
				)
				index += 1

		if index < len(tickets):
			frappe.msgprint(
				f"{len(tickets) - index} student(s) could not be seated - add more rooms.",
				indicator="red",
				title="Insufficient capacity",
			)
		self.validate()
		return len(self.allocation)

	def interleave_by_program(self, tickets):
		buckets = {}
		for ticket in tickets:
			buckets.setdefault(ticket.program or "-", []).append(ticket)
		ordered, keys = [], list(buckets.keys())
		while any(buckets[k] for k in keys):
			for key in keys:
				if buckets[key]:
					ordered.append(buckets[key].pop(0))
		return ordered

	def course_for_date(self):
		return frappe.db.get_value(
			"Exam Schedule Item",
			{"parent": self.examination_event, "exam_date": self.exam_date},
			"course",
		)

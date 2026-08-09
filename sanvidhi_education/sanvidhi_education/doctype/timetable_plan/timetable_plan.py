# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt, getdate

from sanvidhi_education.utils.academics import working_days

WEEKDAYS = {
	"Monday": 0,
	"Tuesday": 1,
	"Wednesday": 2,
	"Thursday": 3,
	"Friday": 4,
	"Saturday": 5,
	"Sunday": 6,
}


class TimetablePlan(Document):
	def validate(self):
		self.validate_dates()
		self.validate_internal_clashes()
		self.validate_external_clashes()
		self.set_totals()

	def on_submit(self):
		if cint(self.generate_course_schedule):
			created = self.create_course_schedules()
			self.db_set("schedules_created", created)
		self.db_set("status", "Published")
		self.refresh_workload()

	def on_cancel(self):
		self.db_set("status", "Archived")

	# ------------------------------------------------------------ validation
	def validate_dates(self):
		if self.effective_to and getdate(self.effective_to) < getdate(self.effective_from):
			frappe.throw("Effective To cannot be before Effective From.")

	def validate_internal_clashes(self):
		seen = {}
		for row in self.slots:
			key = (row.day, row.time_slot, row.batch_label or "")
			if key in seen:
				frappe.throw(
					f"Row {row.idx}: the group already has a session on {row.day} "
					f"in slot {row.time_slot}."
				)
			seen[key] = row.idx

	def validate_external_clashes(self):
		"""An instructor or a room cannot be double-booked in the same slot on
		the same day across any other published plan in the overlapping period."""
		for row in self.slots:
			if not row.time_slot:
				continue
			for field, label in (("instructor", "Instructor"), ("room", "Room")):
				value = row.get(field)
				if not value:
					continue
				clash = self.find_clash(row, field, value)
				if clash:
					frappe.throw(
						f"Row {row.idx}: {label} {value} is already booked on {row.day} "
						f"slot {row.time_slot} in Timetable Plan {clash}."
					)

	def find_clash(self, row, field, value):
		plans = frappe.get_all(
			"Timetable Plan",
			filters={
				"name": ("!=", self.name or ""),
				"docstatus": 1,
				"status": ("in", ["Published", "Revised"]),
				"academic_year": self.academic_year,
			},
			pluck="name",
		)
		if not plans:
			return None
		clash = frappe.get_all(
			"Timetable Slot",
			filters={
				"parent": ("in", plans),
				"day": row.day,
				"time_slot": row.time_slot,
				field: value,
			},
			fields=["parent"],
			limit=1,
		)
		return clash[0].parent if clash else None

	def set_totals(self):
		self.total_periods_per_week = len(
			[r for r in self.slots if r.session_type not in (None, "", "Free")]
		)

	# --------------------------------------------------------------- actions
	def create_course_schedules(self):
		"""Expand the weekly pattern into ERPNext Education Course Schedule rows."""
		if not frappe.db.exists("DocType", "Course Schedule"):
			frappe.msgprint(
				"ERPNext Education is not installed - Course Schedule rows were not created.",
				alert=True,
			)
			return 0

		holiday_list = self.holiday_list if cint(self.skip_holidays) else None
		end_date = self.effective_to or frappe.db.get_value(
			"Academic Year", self.academic_year, "year_end_date"
		)
		if not end_date:
			frappe.throw("Set Effective To, or an end date on the Academic Year.")

		created = 0
		for row in self.slots:
			if not row.course or row.session_type == "Free":
				continue
			weekday = WEEKDAYS.get(row.day)
			if weekday is None:
				continue
			for date in working_days(self.effective_from, end_date, weekday, holiday_list):
				if self.schedule_exists(row, date):
					continue
				schedule = frappe.new_doc("Course Schedule")
				schedule.student_group = self.student_group
				schedule.course = row.course
				schedule.instructor = row.instructor
				schedule.room = row.room
				schedule.schedule_date = date
				schedule.from_time = row.from_time
				schedule.to_time = row.to_time
				if frappe.get_meta("Course Schedule").has_field("title"):
					schedule.title = f"{row.course} - {self.student_group}"
				schedule.flags.ignore_validate = True
				schedule.flags.ignore_mandatory = True
				try:
					schedule.insert(ignore_permissions=True)
					created += 1
				except frappe.ValidationError:
					frappe.log_error(
						frappe.get_traceback(), f"Course Schedule clash on {date} for {row.course}"
					)
		return created

	def schedule_exists(self, row, date):
		return bool(
			frappe.db.exists(
				"Course Schedule",
				{
					"student_group": self.student_group,
					"course": row.course,
					"schedule_date": date,
					"from_time": row.from_time,
				},
			)
		)

	def refresh_workload(self):
		"""Rebuild the Faculty Workload draft for every instructor in the plan."""
		instructors = {r.instructor for r in self.slots if r.instructor}
		for instructor in instructors:
			existing = frappe.db.get_value(
				"Faculty Workload",
				{
					"instructor": instructor,
					"academic_year": self.academic_year,
					"academic_term": self.academic_term,
					"docstatus": 0,
				},
				"name",
			)
			doc = (
				frappe.get_doc("Faculty Workload", existing)
				if existing
				else frappe.new_doc("Faculty Workload")
			)
			doc.instructor = instructor
			doc.academic_year = self.academic_year
			doc.academic_term = self.academic_term
			doc.pull_from_timetable()
			doc.flags.ignore_mandatory = True
			doc.save(ignore_permissions=True)

	@frappe.whitelist()
	def get_grid(self):
		"""Return the weekly grid for the client-side timetable view."""
		grid = {}
		for row in self.slots:
			grid.setdefault(row.day, {})[row.time_slot] = {
				"course": row.course,
				"instructor": row.instructor,
				"room": row.room,
				"session_type": row.session_type,
				"batch": row.batch_label,
			}
		return grid

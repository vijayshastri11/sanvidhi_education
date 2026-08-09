# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt


class ResultProcessing(Document):
	def on_submit(self):
		self.process()

	# --------------------------------------------------------------- process
	def process(self):
		students = self.get_students()
		if not students:
			frappe.throw("No students found for this programme / group.")

		log, processed, passed, with_backlog, sgpa_sum = [], 0, 0, 0, 0.0

		for student in students:
			try:
				result = self.build_result(student)
				if not result:
					log.append(f"{student}: no marks found, skipped")
					continue
				processed += 1
				sgpa_sum += flt(result.sgpa)
				if result.result_status == "Pass":
					passed += 1
				if cint(result.backlog_count):
					with_backlog += 1
				log.append(f"{student}: SGPA {result.sgpa} - {result.result_status}")
			except Exception as exc:
				log.append(f"{student}: FAILED - {exc}")
				frappe.log_error(frappe.get_traceback(), f"Result processing failed for {student}")

		self.db_set(
			{
				"students_processed": processed,
				"students_passed": passed,
				"students_with_backlog": with_backlog,
				"pass_percentage": flt(passed * 100.0 / processed, 2) if processed else 0,
				"average_sgpa": flt(sgpa_sum / processed, 3) if processed else 0,
				"processing_log": "\n".join(log),
			}
		)
		frappe.msgprint(f"Processed {processed} student result(s).", indicator="green")

	def get_students(self):
		if self.student_group:
			return frappe.get_all(
				"Student Group Student",
				filters={"parent": self.student_group, "active": 1},
				pluck="student",
			)
		return frappe.get_all(
			"Program Enrollment",
			filters={
				"program": self.program,
				"academic_year": self.academic_year,
				"docstatus": 1,
			},
			pluck="student",
		)

	def build_result(self, student):
		marks = self.collect_marks(student)
		if not marks:
			return None

		existing = frappe.db.get_value(
			"Student Result",
			{
				"student": student,
				"academic_year": self.academic_year,
				"academic_term": self.academic_term,
				"semester": self.semester,
				"docstatus": 0,
			},
			"name",
		)
		doc = (
			frappe.get_doc("Student Result", existing)
			if existing
			else frappe.new_doc("Student Result")
		)
		doc.student = student
		doc.program = self.program
		doc.academic_year = self.academic_year
		doc.academic_term = self.academic_term
		doc.semester = self.semester
		doc.grade_scheme = self.grade_scheme
		doc.result_processing = self.name
		doc.roll_number = self.get_roll_number(student)
		doc.is_published = cint(self.declare_results)
		doc.courses = []

		for course, data in marks.items():
			doc.append(
				"courses",
				{
					"course": course,
					"course_name": frappe.db.get_value("Course", course, "course_name"),
					"credits": self.get_credits(course),
					"internal_marks": flt(data["internal"], 2),
					"external_marks": flt(data["external"], 2),
					"course_status": "Absent" if data["absent"] else "Pass",
					"attempt_number": data["attempt"],
				},
			)

		doc.flags.ignore_mandatory = True
		doc.save(ignore_permissions=True)
		doc.submit()
		return doc

	def collect_marks(self, student):
		"""Aggregate every submitted Marks Entry for this student in the term."""
		rows = frappe.db.sql(
			"""select m.course, m.assessment_component, m.max_marks, m.weightage_percentage,
			          d.marks_obtained, d.attendance_status
			from `tabMarks Entry Detail` d
			inner join `tabMarks Entry` m on m.name = d.parent
			where m.docstatus = 1 and d.student = %s and m.examination_event = %s""",
			(student, self.examination_event),
			as_dict=True,
		)
		if not rows and self.include_backlog_attempts:
			return {}

		marks = {}
		for row in rows:
			entry = marks.setdefault(
				row.course, {"internal": 0.0, "external": 0.0, "absent": True, "attempt": 1}
			)
			scaled = self.scale(row)
			if row.assessment_component == "End Semester":
				entry["external"] += scaled
			else:
				entry["internal"] += scaled
			if row.attendance_status == "Present":
				entry["absent"] = False
		return marks

	def scale(self, row):
		"""Scale raw marks to the component's weightage in the final 100."""
		if not flt(row.max_marks):
			return 0.0
		raw = flt(row.marks_obtained) * 100.0 / flt(row.max_marks)
		weight = flt(row.weightage_percentage)
		if not weight:
			weight = 40.0 if row.assessment_component == "End Semester" else 15.0
		return flt(raw * weight / 100.0, 2)

	def get_credits(self, course):
		for field in ("credit_hours", "credits", "course_credit"):
			if frappe.get_meta("Course").has_field(field):
				value = flt(frappe.db.get_value("Course", course, field))
				if value:
					return value
		return 3.0

	def get_roll_number(self, student):
		if not self.student_group:
			return None
		return frappe.db.get_value(
			"Student Group Student",
			{"parent": self.student_group, "student": student},
			"group_roll_number",
		)

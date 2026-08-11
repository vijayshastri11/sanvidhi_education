# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

"""Parent and student portal.

One route, /campus/<page>, so a guardian with several wards switches context
once and every page respects it. Access is decided by
`utils.permissions.visible_students`, never by a query string.
"""

import frappe
from frappe import _
from frappe.utils import cint, flt

from sanvidhi_education.utils.academics import get_attendance_percentage
from sanvidhi_education.utils.permissions import visible_students

no_cache = 1

PAGES = [
	("overview", "Overview"),
	("attendance", "Attendance"),
	("results", "Results"),
	("fees", "Fees"),
	("certificates", "Certificates"),
	("notices", "Notices"),
]


def get_context(context):
	if frappe.session.user == "Guest":
		frappe.throw(_("Please log in to view the campus portal."), frappe.PermissionError)

	students = visible_students()
	if not students:
		frappe.throw(
			_("This login is not linked to a student or guardian record."),
			frappe.PermissionError,
		)

	page = (frappe.form_dict.get("campus_page") or "overview").strip("/").split("/")[0]
	if page not in dict(PAGES):
		page = "overview"

	selected = frappe.form_dict.get("student")
	if selected not in students:
		selected = students[0]

	context.no_cache = 1
	context.pages = PAGES
	context.active_page = page
	context.students = [
		{"name": s, "student_name": frappe.db.get_value("Student", s, "student_name")}
		for s in students
	]
	context.student = selected
	context.student_name = frappe.db.get_value("Student", selected, "student_name")
	context.title = f"{context.student_name} — {dict(PAGES)[page]}"
	context.data = load(page, selected)
	return context


def load(page, student):
	return {
		"overview": overview,
		"attendance": attendance,
		"results": results,
		"fees": fees,
		"certificates": certificates,
		"notices": notices,
	}[page](student)


# ------------------------------------------------------------------- pages
def overview(student):
	enrollment = frappe.db.get_value(
		"Program Enrollment",
		{"student": student, "docstatus": 1},
		["program", "academic_year", "student_batch_name"],
		order_by="creation desc",
		as_dict=True,
	) or frappe._dict()

	result = frappe.db.get_value(
		"Student Result",
		{"student": student, "docstatus": 1, "is_published": 1},
		["sgpa", "cgpa", "semester", "backlog_count"],
		order_by="semester desc",
		as_dict=True,
	) or frappe._dict()

	assignment = frappe.db.get_value(
		"Fee Assignment",
		{"student": student, "docstatus": 1},
		["net_payable", "total_paid", "outstanding_amount"],
		order_by="creation desc",
		as_dict=True,
	) or frappe._dict()

	return {
		"enrollment": enrollment,
		"result": result,
		"fees": assignment,
		"attendance": get_attendance_percentage(student, enrollment.get("academic_year")),
		"open_requests": frappe.db.count(
			"Certificate Request",
			{
				"student": student,
				"workflow_state": ("not in", ["Issued", "Rejected", "Cancelled"]),
			},
		),
	}


def attendance(student):
	rows = frappe.db.sql(
		"""select sa.course_schedule, cs.course, sa.date, sa.status
		from `tabStudent Attendance` sa
		left join `tabCourse Schedule` cs on cs.name = sa.course_schedule
		where sa.student = %s and sa.docstatus = 1
		order by sa.date desc limit 60""",
		(student,),
		as_dict=True,
	)
	by_course = {}
	summary = frappe.db.sql(
		"""select cs.course, count(sa.name) as held,
		       sum(case when sa.status = 'Present' then 1 else 0 end) as present
		from `tabStudent Attendance` sa
		inner join `tabCourse Schedule` cs on cs.name = sa.course_schedule
		where sa.student = %s and sa.docstatus = 1
		group by cs.course""",
		(student,),
		as_dict=True,
	)
	for row in summary:
		row["percentage"] = flt(row.present * 100.0 / row.held, 1) if row.held else 0
		by_course[row.course] = row

	return {"recent": rows, "summary": list(by_course.values())}


def results(student):
	published = frappe.get_all(
		"Student Result",
		filters={"student": student, "docstatus": 1, "is_published": 1, "result_withheld": 0},
		fields=[
			"name", "semester", "academic_term", "sgpa", "cgpa", "percentage",
			"result_status", "class_awarded", "credits_earned", "total_credits",
		],
		order_by="semester",
	)
	for row in published:
		row["courses"] = frappe.get_all(
			"Student Result Course",
			filters={"parent": row.name},
			fields=["course", "course_name", "credits", "total_marks", "grade",
			        "grade_point", "course_status"],
			order_by="idx",
		)
	return {"results": published}


def fees(student):
	assignments = frappe.get_all(
		"Fee Assignment",
		filters={"student": student, "docstatus": 1},
		fields=[
			"name", "academic_year", "program", "gross_fee", "total_relief",
			"net_payable", "total_paid", "late_fee_charged", "outstanding_amount",
		],
		order_by="academic_year desc",
	)
	for row in assignments:
		row["instalments"] = frappe.get_all(
			"Fee Assignment Instalment",
			filters={"parent": row.name},
			fields=["instalment_number", "label", "due_date", "amount", "paid_amount",
			        "late_fee", "outstanding", "status", "fees"],
			order_by="instalment_number",
		)
	return {"assignments": assignments}


def certificates(student):
	return {
		"requests": frappe.get_all(
			"Certificate Request",
			filters={"student": student},
			fields=["name", "certificate_type", "request_date", "due_on", "workflow_state",
			        "issued_certificate"],
			order_by="request_date desc",
			limit_page_length=50,
		),
		"types": frappe.get_all(
			"Certificate Type",
			filters={"is_active": 1, "student_can_request": 1},
			fields=["name", "certificate_name", "sla_days", "fee_amount"],
			order_by="certificate_name",
		),
	}


def notices(student):
	enrollment = frappe.db.get_value(
		"Program Enrollment",
		{"student": student, "docstatus": 1},
		["program", "academic_year"],
		order_by="creation desc",
		as_dict=True,
	) or frappe._dict()

	return {
		"notices": frappe.get_all(
			"Campus Notice",
			filters=[
				["status", "=", "Published"],
				["for_students", "=", 1],
				["program", "in", [enrollment.get("program"), ""]],
			],
			fields=["name", "title", "notice_type", "notice_date", "content", "attachment"],
			order_by="notice_date desc",
			limit_page_length=30,
		)
	}


# ------------------------------------------------------------------ actions
@frappe.whitelist()
def request_certificate(student, certificate_type, purpose=None):
	"""Lets a student raise a request from the portal without desk access."""
	if student not in visible_students():
		frappe.throw(_("Not permitted"), frappe.PermissionError)

	certificate = frappe.db.get_value(
		"Certificate Type", certificate_type, ["is_active", "student_can_request"], as_dict=True
	)
	if not certificate or not (cint(certificate.is_active) and cint(certificate.student_can_request)):
		frappe.throw(_("This certificate cannot be requested online."))

	doc = frappe.new_doc("Certificate Request")
	doc.student = student
	doc.certificate_type = certificate_type
	doc.purpose = purpose
	doc.request_date = frappe.utils.today()
	doc.requested_via = "Portal"
	doc.flags.ignore_permissions = True
	doc.insert()
	return doc.name

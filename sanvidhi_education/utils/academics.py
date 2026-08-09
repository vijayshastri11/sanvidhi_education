# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

"""Shared helpers used across every module of the app.

Everything that reads from ERPNext / ERPNext Education lives here so that a
change in the upstream schema needs a fix in exactly one place.
"""

import frappe
from frappe.utils import cint, flt, getdate

SETTINGS = "Sanvidhi Education Settings"


def setting(fieldname, default=None):
	value = frappe.db.get_single_value(SETTINGS, fieldname)
	return value if value not in (None, "") else default


def app_installed(app):
	return app in frappe.get_installed_apps()


def doctype_exists(doctype):
	return bool(frappe.db.exists("DocType", doctype))


# --------------------------------------------------------------- attendance
def get_attendance_percentage(student, academic_year=None, academic_term=None,
                              course=None, from_date=None, to_date=None):
	"""Percentage from ERPNext Education Student Attendance."""
	filters = {"student": student, "docstatus": 1}
	if academic_year:
		filters["academic_year"] = academic_year
	if academic_term:
		filters["academic_term"] = academic_term
	if course:
		filters["course_schedule"] = ("!=", "")
	if from_date and to_date:
		filters["date"] = ("between", [from_date, to_date])

	try:
		total = frappe.db.count("Student Attendance", filters)
		if not total:
			return 0.0
		present_filters = dict(filters)
		present_filters["status"] = ("in", ["Present", "Half Day"])
		present = frappe.db.count("Student Attendance", present_filters)
	except Exception:
		# Education app not installed or table missing
		return 0.0

	return flt(present * 100.0 / total, 2)


# --------------------------------------------------------------------- fees
def get_outstanding_dues(student, academic_year=None):
	"""Outstanding across Fee Assignment instalments plus Education Fees."""
	filters = {"student": student, "docstatus": 1}
	if academic_year:
		filters["academic_year"] = academic_year

	outstanding = flt(
		frappe.db.get_value(
			"Fee Assignment", filters, "sum(outstanding_amount)"
		)
	)
	return flt(outstanding, 2)


def get_student_program(student):
	row = frappe.db.get_value(
		"Program Enrollment",
		{"student": student, "docstatus": 1},
		["program", "academic_year", "academic_term", "student_batch_name"],
		order_by="creation desc",
		as_dict=True,
	)
	return row or frappe._dict()


# ------------------------------------------------------------------ grading
def get_grade_scheme(name=None):
	name = name or setting("default_grade_scheme")
	if not name:
		name = frappe.db.get_value("Grade Scheme", {"is_default": 1}, "name")
	if not name:
		frappe.throw("No Grade Scheme configured. Set one in Sanvidhi Education Settings.")
	return frappe.get_cached_doc("Grade Scheme", name)


def get_grade(percentage, grade_scheme=None):
	"""Return (grade, grade_point, is_pass) for a percentage."""
	scheme = grade_scheme if hasattr(grade_scheme, "grades") else get_grade_scheme(grade_scheme)
	percentage = flt(percentage)
	for row in sorted(scheme.grades, key=lambda r: flt(r.from_percentage), reverse=True):
		if percentage >= flt(row.from_percentage) and percentage <= flt(row.to_percentage) + 0.0001:
			return row.grade, flt(row.grade_point), cint(row.is_pass)
	lowest = sorted(scheme.grades, key=lambda r: flt(r.from_percentage))
	if lowest:
		row = lowest[0]
		return row.grade, flt(row.grade_point), cint(row.is_pass)
	return "F", 0.0, 0


def get_class_awarded(cgpa, grade_scheme=None):
	scheme = grade_scheme if hasattr(grade_scheme, "grades") else get_grade_scheme(grade_scheme)
	cgpa = flt(cgpa)
	if cgpa >= flt(scheme.first_class_distinction_cgpa):
		return "First Class with Distinction"
	if cgpa >= flt(scheme.first_class_cgpa):
		return "First Class"
	if cgpa >= flt(scheme.second_class_cgpa):
		return "Second Class"
	if cgpa >= flt(scheme.pass_class_cgpa):
		return "Pass Class"
	return "Fail"


# ------------------------------------------------------------- attainment
def attainment_level(percentage_above_threshold, target_percentage=60):
	"""NBA style 0-3 attainment level from % of students crossing the threshold."""
	pct = flt(percentage_above_threshold)
	target = flt(target_percentage) or 60
	if pct >= target + 20:
		return 3.0
	if pct >= target + 10:
		return 2.0
	if pct >= target:
		return 1.0
	return 0.0


# ------------------------------------------------------------------- misc
def working_days(from_date, to_date, weekday, holiday_list=None):
	"""All dates between from_date and to_date falling on `weekday` (0=Monday)."""
	from datetime import timedelta

	holidays = set()
	if holiday_list:
		holidays = {
			getdate(d)
			for d in frappe.get_all(
				"Holiday", filters={"parent": holiday_list}, pluck="holiday_date"
			)
		}

	start, end = getdate(from_date), getdate(to_date)
	dates, current = [], start
	while current.weekday() != weekday:
		current += timedelta(days=1)
		if current > end:
			return dates
	while current <= end:
		if current not in holidays:
			dates.append(current)
		current += timedelta(days=7)
	return dates


def next_number(doctype, fieldname, prefix, width=4):
	"""Simple gapless-ish counter for certificate / dummy numbers."""
	last = frappe.db.sql(
		"""select `{field}` from `tab{dt}`
		where `{field}` like %s order by `{field}` desc limit 1""".format(
			field=fieldname, dt=doctype
		),
		(prefix + "%",),
	)
	seq = 1
	if last and last[0][0]:
		tail = str(last[0][0])[len(prefix):]
		if tail.isdigit():
			seq = int(tail) + 1
	return f"{prefix}{str(seq).zfill(width)}"

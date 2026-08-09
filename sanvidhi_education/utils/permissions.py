# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe

APP_ROLES = {
	"Sanvidhi Education Manager",
	"Admission Officer",
	"Timetable Coordinator",
	"Examination Officer",
	"IQAC Coordinator",
	"Fee Officer",
	"Lab Incharge",
	"Certificate Officer",
	"HOD",
	"Principal",
	"Instructor",
	"Academics User",
}


def has_app_permission():
	"""Controls visibility of the Sanvidhi Education tile on /apps."""
	if frappe.session.user == "Administrator":
		return True
	return bool(APP_ROLES & set(frappe.get_roles()))


STAFF_ROLES = APP_ROLES | {"System Manager", "Academics User"}


def is_staff(user=None):
	roles = set(frappe.get_roles(user or frappe.session.user))
	return bool(STAFF_ROLES & roles)


def student_for_user(user=None):
	"""The Student record tied to the logged-in portal user, if any."""
	user = user or frappe.session.user
	if user in ("Administrator", "Guest"):
		return None
	return frappe.db.get_value("Student", {"student_email_id": user}, "name")


def wards_for_user(user=None):
	"""Students a Guardian login is allowed to see."""
	user = user or frappe.session.user
	guardian = frappe.db.get_value("Guardian", {"user": user}, "name") or frappe.db.get_value(
		"Guardian", {"email_address": user}, "name"
	)
	if not guardian:
		return []
	return frappe.get_all("Student Guardian", filters={"guardian": guardian}, pluck="parent")


def visible_students(user=None):
	students = []
	own = student_for_user(user)
	if own:
		students.append(own)
	students += wards_for_user(user)
	return list(dict.fromkeys(students))


def student_query_condition(user=None, doctype=None):
	"""List-view filter: staff see everything, portal users see only their own."""
	user = user or frappe.session.user
	if is_staff(user):
		return ""

	students = visible_students(user)
	if not students:
		return "1 = 0"

	quoted = ", ".join(frappe.db.escape(s) for s in students)
	table = f"`tab{doctype}`" if doctype else ""
	column = f"{table}.student" if table else "student"
	return f"{column} in ({quoted})"


def student_has_permission(doc, user=None, permission_type=None):
	"""Document-level twin of student_query_condition."""
	user = user or frappe.session.user
	if is_staff(user):
		return True
	if permission_type not in (None, "read", "select"):
		return False
	return doc.get("student") in visible_students(user)

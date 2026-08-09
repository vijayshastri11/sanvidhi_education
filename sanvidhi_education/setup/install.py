# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe

from sanvidhi_education.setup.defaults import (
	ACADEMIC_TIME_SLOTS,
	CERTIFICATE_TYPES,
	CRITERIA,
	GRADE_SCHEME,
	PROGRAM_OUTCOMES,
	RESERVATION_CATEGORIES,
	ROLES,
)
from sanvidhi_education.setup.workflows import WORKFLOWS


def after_install():
	create_roles()
	seed_masters()
	install_workflows()
	set_defaults()
	frappe.db.commit()
	frappe.msgprint(
		"Sanvidhi Education installed. Open <b>Sanvidhi Education Settings</b> to set the "
		"current academic year and the attendance, fee and attainment thresholds.",
		title="Setup",
		indicator="green",
	)


def before_uninstall():
	"""Workflows block DocType deletion, so they go first."""
	for workflow in WORKFLOWS:
		name = workflow["workflow_name"]
		if frappe.db.exists("Workflow", name):
			frappe.delete_doc("Workflow", name, force=True, ignore_permissions=True)
	frappe.db.commit()


# ----------------------------------------------------------------------- roles
def create_roles():
	for role, desk_access in ROLES:
		if frappe.db.exists("Role", role):
			continue
		frappe.get_doc(
			{
				"doctype": "Role",
				"role_name": role,
				"desk_access": desk_access,
				"is_custom": 1,
			}
		).insert(ignore_permissions=True)


# --------------------------------------------------------------------- masters
def seed_masters():
	seed_reservation_categories()
	seed_time_slots()
	seed_grade_scheme()
	seed_program_outcomes()
	seed_criteria()
	seed_certificate_types()


def seed_reservation_categories():
	for row in RESERVATION_CATEGORIES:
		if frappe.db.exists("Reservation Category", row["category_code"]):
			continue
		insert("Reservation Category", row)


def seed_time_slots():
	for row in ACADEMIC_TIME_SLOTS:
		if frappe.db.exists("Academic Time Slot", row["slot_name"]):
			continue
		insert("Academic Time Slot", row)


def seed_grade_scheme():
	if frappe.db.exists("Grade Scheme", GRADE_SCHEME["scheme_name"]):
		return
	doc = frappe.new_doc("Grade Scheme")
	doc.update({k: v for k, v in GRADE_SCHEME.items() if k != "grades"})
	for grade in GRADE_SCHEME["grades"]:
		doc.append("grades", grade)
	doc.flags.ignore_permissions = True
	doc.insert()


def seed_program_outcomes():
	for row in PROGRAM_OUTCOMES:
		exists = frappe.db.exists(
			"Program Outcome", {"po_code": row["po_code"], "program": ""}
		)
		if exists:
			continue
		insert("Program Outcome", row)


def seed_criteria():
	for row in CRITERIA:
		exists = frappe.db.exists(
			"Accreditation Criterion",
			{"framework": row["framework"], "criterion_number": row["criterion_number"]},
		)
		if exists:
			continue
		insert("Accreditation Criterion", row)


def seed_certificate_types():
	for row in CERTIFICATE_TYPES:
		if frappe.db.exists("Certificate Type", row["certificate_name"]):
			continue
		insert("Certificate Type", row)


def insert(doctype, values):
	doc = frappe.new_doc(doctype)
	doc.update(values)
	doc.flags.ignore_permissions = True
	doc.flags.ignore_mandatory = True
	doc.insert()
	return doc


# ------------------------------------------------------------------ workflows
def install_workflows():
	for definition in WORKFLOWS:
		ensure_states_and_actions(definition)
		build_workflow(definition)


def ensure_states_and_actions(definition):
	for state in definition["states"]:
		if not frappe.db.exists("Workflow State", state["state"]):
			frappe.get_doc(
				{
					"doctype": "Workflow State",
					"workflow_state_name": state["state"],
					"style": state.get("style", ""),
				}
			).insert(ignore_permissions=True)

	for transition in definition["transitions"]:
		if not frappe.db.exists("Workflow Action Master", transition["action"]):
			frappe.get_doc(
				{
					"doctype": "Workflow Action Master",
					"workflow_action_name": transition["action"],
				}
			).insert(ignore_permissions=True)


def build_workflow(definition):
	name = definition["workflow_name"]
	if frappe.db.exists("Workflow", name):
		doc = frappe.get_doc("Workflow", name)
		doc.states = []
		doc.transitions = []
	else:
		doc = frappe.new_doc("Workflow")
		doc.workflow_name = name

	doc.document_type = definition["document_type"]
	doc.workflow_state_field = definition.get("workflow_state_field", "workflow_state")
	doc.is_active = 1
	doc.send_email_alert = definition.get("send_email_alert", 0)
	doc.override_status = definition.get("override_status", 0)

	for state in definition["states"]:
		doc.append("states", state)
	for transition in definition["transitions"]:
		doc.append("transitions", transition)

	doc.flags.ignore_permissions = True
	doc.save()


# ------------------------------------------------------------------- defaults
def set_defaults():
	settings = frappe.get_single("Sanvidhi Education Settings")
	if not settings.default_company:
		settings.default_company = frappe.defaults.get_global_default("company")
	if not settings.default_grade_scheme and frappe.db.exists(
		"Grade Scheme", GRADE_SCHEME["scheme_name"]
	):
		settings.default_grade_scheme = GRADE_SCHEME["scheme_name"]
	settings.flags.ignore_permissions = True
	settings.flags.ignore_mandatory = True
	settings.save()

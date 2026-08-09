# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

"""Scheduled jobs. Every one of these is idempotent and safe to re-run."""

import frappe
from frappe.utils import add_days, cint, flt, getdate, today

from sanvidhi_education.utils.academics import get_attendance_percentage, setting


def apply_late_fees():
	if not cint(setting("auto_apply_late_fee", 0)):
		return

	assignments = frappe.get_all(
		"Fee Assignment",
		filters={"docstatus": 1, "outstanding_amount": (">", 0)},
		pluck="name",
	)
	for name in assignments:
		try:
			frappe.get_doc("Fee Assignment", name).apply_late_fee()
		except Exception:
			frappe.log_error(frappe.get_traceback(), f"Late fee run failed for {name}")
	frappe.db.commit()


def send_fee_reminders():
	days = cint(setting("fee_reminder_days_before", 7))
	if not days:
		return

	target = add_days(today(), days)
	rows = frappe.db.sql(
		"""select a.name, a.student, a.student_name, i.label, i.due_date, i.outstanding
		from `tabFee Assignment Instalment` i
		inner join `tabFee Assignment` a on a.name = i.parent
		where a.docstatus = 1 and i.outstanding > 0 and i.due_date = %s""",
		(target,),
		as_dict=True,
	)

	for row in rows:
		recipients = guardian_emails(row.student)
		if not recipients:
			continue
		frappe.sendmail(
			recipients=recipients,
			subject=f"Fee instalment due on {row.due_date}",
			message=(
				f"<p>Dear Parent / Guardian,</p>"
				f"<p>The instalment <b>{row.label}</b> of "
				f"<b>{frappe.utils.fmt_money(row.outstanding)}</b> for {row.student_name} "
				f"falls due on <b>{row.due_date}</b>.</p>"
				f"<p>Please ignore this note if payment has already been made.</p>"
			),
			reference_doctype="Fee Assignment",
			reference_name=row.name,
			queue="long",
		)
	frappe.db.commit()


def send_attendance_alerts():
	if not cint(setting("send_attendance_alerts", 0)):
		return

	threshold = flt(setting("attendance_alert_threshold", 75))
	academic_year = setting("current_academic_year")
	if not academic_year:
		return

	students = frappe.get_all(
		"Program Enrollment",
		filters={"academic_year": academic_year, "docstatus": 1},
		fields=["student", "student_name"],
	)
	for row in students:
		percentage = get_attendance_percentage(row.student, academic_year)
		if not percentage or percentage >= threshold:
			continue
		recipients = guardian_emails(row.student)
		if not recipients:
			continue
		frappe.sendmail(
			recipients=recipients,
			subject=f"Attendance shortfall — {row.student_name}",
			message=(
				f"<p>Attendance for {row.student_name} currently stands at "
				f"<b>{percentage}%</b>, below the required {threshold}%.</p>"
				f"<p>A shortfall may affect examination eligibility.</p>"
			),
			queue="long",
		)
	frappe.db.commit()


def equipment_calibration_reminders():
	horizon = add_days(today(), 15)
	rows = frappe.get_all(
		"Lab Equipment",
		filters={
			"requires_calibration": 1,
			"status": ("not in", ["Condemned", "Disposed"]),
			"next_calibration_date": ("<=", horizon),
		},
		fields=["name", "equipment_name", "laboratory", "next_calibration_date", "custodian"],
	)
	by_lab = {}
	for row in rows:
		by_lab.setdefault(row.laboratory, []).append(row)

	for laboratory, items in by_lab.items():
		incharge = frappe.db.get_value("Laboratory", laboratory, "lab_incharge")
		email = frappe.db.get_value("Employee", incharge, "company_email") if incharge else None
		if not email:
			continue
		lines = "".join(
			f"<li>{i.equipment_name} — due {i.next_calibration_date}</li>" for i in items
		)
		frappe.sendmail(
			recipients=[email],
			subject=f"Calibration due in {laboratory}",
			message=f"<p>The following equipment needs attention:</p><ul>{lines}</ul>",
			queue="long",
		)
	frappe.db.commit()


def certificate_sla_escalation():
	overdue = frappe.get_all(
		"Certificate Request",
		filters={
			"docstatus": ("<", 2),
			"workflow_state": ("not in", ["Issued", "Rejected", "Cancelled"]),
			"due_on": ("<", today()),
		},
		fields=["name", "student_name", "certificate_type", "due_on", "owner"],
	)
	if not overdue:
		return

	officers = frappe.get_all(
		"Has Role", filters={"role": "Certificate Officer", "parenttype": "User"}, pluck="parent"
	)
	recipients = [e for e in officers if frappe.db.get_value("User", e, "enabled")]
	if not recipients:
		return

	lines = "".join(
		f"<li>{r.name} — {r.certificate_type} for {r.student_name}, due {r.due_on}</li>"
		for r in overdue
	)
	frappe.sendmail(
		recipients=recipients,
		subject=f"{len(overdue)} certificate request(s) past SLA",
		message=f"<ul>{lines}</ul>",
		queue="long",
	)


def expire_campus_notices():
	frappe.db.sql(
		"""update `tabCampus Notice` set status = 'Expired'
		where status = 'Published' and valid_till is not null and valid_till < %s""",
		(today(),),
	)
	frappe.db.commit()


def refresh_faculty_workload():
	academic_year = setting("current_academic_year")
	if not academic_year:
		return
	names = frappe.get_all(
		"Faculty Workload",
		filters={"academic_year": academic_year, "docstatus": 0},
		pluck="name",
	)
	for name in names:
		try:
			doc = frappe.get_doc("Faculty Workload", name)
			doc.pull_from_timetable()
			doc.save(ignore_permissions=True)
		except Exception:
			frappe.log_error(frappe.get_traceback(), f"Workload refresh failed for {name}")
	frappe.db.commit()


def sync_fee_payments():
	names = frappe.get_all(
		"Fee Assignment",
		filters={"docstatus": 1, "outstanding_amount": (">", 0)},
		pluck="name",
	)
	for name in names:
		try:
			frappe.get_doc("Fee Assignment", name).sync_payments()
		except Exception:
			frappe.log_error(frappe.get_traceback(), f"Payment sync failed for {name}")
	frappe.db.commit()


# ------------------------------------------------------------------- helpers
def guardian_emails(student):
	emails = set()
	student_email = frappe.db.get_value("Student", student, "student_email_id")
	if student_email:
		emails.add(student_email)
	guardians = frappe.get_all(
		"Student Guardian", filters={"parent": student}, pluck="guardian"
	)
	for guardian in guardians:
		email = frappe.db.get_value("Guardian", guardian, "email_address")
		if email:
			emails.add(email)
	return sorted(emails)

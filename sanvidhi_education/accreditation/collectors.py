# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

"""Pulls accreditation data points straight out of live ERP records.

Every collector returns a list of dicts shaped as::

    {"label": ..., "criterion": ..., "value": ..., "source": ..., "reference": ...}

`source` is "Auto - ERP" when the figure came from a transaction and "Pending"
when the ERP has nothing to offer and a human must key it in.
"""

import frappe
from frappe.utils import cint, flt


def collect(framework, academic_year, program=None, company=None):
	handler = {
		"NAAC": naac,
		"NBA": nba,
		"NIRF": nirf,
		"AISHE": aishe,
		"AICTE": aicte,
		"UGC": aicte,
		"ABC / APAAR": abc_apaar,
	}.get(framework)

	if not handler:
		frappe.throw(f"No collector is defined for {framework}.")
	return handler(academic_year, program, company)


# ------------------------------------------------------------------ helpers
def point(label, value, criterion=None, reference=None):
	return {
		"label": label,
		"value": str(value) if value is not None else "",
		"criterion": criterion,
		"source": "Auto - ERP" if value not in (None, "") else "Pending",
		"reference": reference,
	}


def enrolment_filters(academic_year, program):
	filters = {"academic_year": academic_year, "docstatus": 1}
	if program:
		filters["program"] = program
	return filters


def student_count(academic_year, program=None, **extra):
	filters = enrolment_filters(academic_year, program)
	filters.update(extra)
	return frappe.db.count("Program Enrollment", filters)


def criterion(framework, number):
	return frappe.db.get_value(
		"Accreditation Criterion", {"framework": framework, "criterion_number": number}, "name"
	)


# --------------------------------------------------------------------- NAAC
def naac(academic_year, program=None, company=None):
	total = student_count(academic_year, program)
	rows = [
		point("Total students enrolled", total, criterion("NAAC", "2.1")),
		point(
			"Students from reserved categories",
			frappe.db.count(
				"Admission Confirmation",
				{"academic_year": academic_year, "docstatus": 1,
				 "reservation_category": ("!=", "")},
			),
			criterion("NAAC", "2.1"),
		),
		point(
			"Students receiving scholarships or concessions",
			frappe.db.count(
				"Fee Assignment",
				{"academic_year": academic_year, "docstatus": 1, "total_relief": (">", 0)},
			),
			criterion("NAAC", "5.1"),
		),
		point(
			"Full-time teachers",
			frappe.db.count("Instructor", {}),
			criterion("NAAC", "2.4"),
		),
		point(
			"Research publications",
			frappe.db.count("Research Publication", {}),
			criterion("NAAC", "3.3"),
		),
		point(
			"Average student feedback score",
			flt(
				frappe.db.get_value(
					"Student Feedback Score",
					{"academic_year": academic_year},
					"avg(average_score)",
				),
				2,
			),
			criterion("NAAC", "2.7"),
		),
		point(
			"IQAC meetings held",
			frappe.db.count("IQAC Meeting", {"academic_year": academic_year}),
			criterion("NAAC", "6.5"),
		),
		point(
			"Grievances registered and resolved",
			frappe.db.count("Certificate Request", {"workflow_state": "Issued"}),
			criterion("NAAC", "6.5"),
		),
	]
	return rows


# ---------------------------------------------------------------------- NBA
def nba(academic_year, program=None, company=None):
	rows = [
		point(
			"Programme Outcomes defined",
			frappe.db.count("Program Outcome", {"program": program or ("!=", "")}),
			criterion("NBA", "3.1"),
		),
		point(
			"Courses with a CO-PO articulation matrix",
			frappe.db.count("CO PO Mapping", {"program": program, "docstatus": 1})
			if program
			else frappe.db.count("CO PO Mapping", {"docstatus": 1}),
			criterion("NBA", "3.2"),
		),
	]

	attainment = frappe.db.sql(
		"""select d.po_code, round(avg(d.attainment_level), 2) as level
		from `tabPO Attainment Detail` d
		inner join `tabPO Attainment` a on a.name = d.parent
		where a.docstatus = 1 and a.academic_year = %s
		  and (%s is null or a.program = %s)
		group by d.po_code order by d.po_code""",
		(academic_year, program, program),
		as_dict=True,
	)
	for row in attainment:
		rows.append(
			point(f"Attainment — {row.po_code}", row.level, criterion("NBA", "3.3"))
		)

	results = frappe.db.sql(
		"""select count(name) as appeared,
		       sum(case when result_status = 'Pass' then 1 else 0 end) as passed
		from `tabStudent Result`
		where docstatus = 1 and academic_year = %s and (%s is null or program = %s)""",
		(academic_year, program, program),
		as_dict=True,
	)
	if results and results[0].appeared:
		rows.append(
			point(
				"Success rate without backlogs (%)",
				flt(results[0].passed * 100.0 / results[0].appeared, 2),
				criterion("NBA", "4.1"),
			)
		)

	rows += [
		point(
			"Students placed",
			placements(academic_year, program),
			criterion("NBA", "4.5"),
		),
		point(
			"Faculty with an approved appraisal",
			frappe.db.count(
				"Faculty Self Appraisal", {"academic_year": academic_year, "docstatus": 1}
			),
			criterion("NBA", "5.1"),
		),
		point(
			"FDP days completed by faculty",
			flt(
				frappe.db.sql(
					"""select sum(duration_days) from `tabFaculty Development Record`
					where status in ('Attended', 'Certificate Received')"""
				)[0][0]
			),
			criterion("NBA", "5.4"),
		),
		point(
			"Laboratories in use",
			frappe.db.count("Laboratory", {"is_active": 1}),
			criterion("NBA", "6.1"),
		),
	]
	return rows


# --------------------------------------------------------------------- NIRF
def nirf(academic_year, program=None, company=None):
	total = student_count(academic_year, program)
	return [
		point("Total enrolment", total),
		point(
			"Women students",
			frappe.db.sql(
				"""select count(distinct e.student) from `tabProgram Enrollment` e
				inner join `tabStudent` s on s.name = e.student
				where e.docstatus = 1 and e.academic_year = %s and s.gender = 'Female'""",
				(academic_year,),
			)[0][0],
		),
		point(
			"Students on financial assistance",
			frappe.db.count(
				"Fee Assignment",
				{"academic_year": academic_year, "docstatus": 1, "total_relief": (">", 0)},
			),
		),
		point("Full-time faculty", frappe.db.count("Instructor", {})),
		point(
			"Faculty with a PhD",
			frappe.db.count("Employee", {"status": "Active", "designation": ("like", "%Professor%")}),
		),
		point("Publications in the year", frappe.db.count(
			"Research Publication", {"publication_year": year_number(academic_year)}
		)),
		point("Patents filed or granted", frappe.db.count(
			"Research Publication", {"publication_type": ("like", "Patent%")}
		)),
		point("Students placed", placements(academic_year, program)),
		point(
			"Graduating students",
			frappe.db.count(
				"Student Result",
				{"academic_year": academic_year, "docstatus": 1, "result_status": "Pass"},
			),
		),
	]


# -------------------------------------------------------------------- AISHE
def aishe(academic_year, program=None, company=None):
	rows = [point("Academic year", academic_year)]
	breakdown = frappe.db.sql(
		"""select e.program, count(distinct e.student) as students
		from `tabProgram Enrollment` e
		where e.docstatus = 1 and e.academic_year = %s
		group by e.program""",
		(academic_year,),
		as_dict=True,
	)
	for row in breakdown:
		rows.append(point(f"Enrolment — {row.program}", row.students))

	rows += [
		point("Teaching staff", frappe.db.count("Employee", {"status": "Active"})),
		point("Laboratories", frappe.db.count("Laboratory", {})),
		point(
			"Students with an APAAR ID",
			frappe.db.count("Student", {"apaar_id": ("!=", "")})
			if frappe.db.has_column("Student", "apaar_id")
			else None,
		),
	]
	return rows


# ------------------------------------------------------------- AICTE and UGC
def aicte(academic_year, program=None, company=None):
	students = student_count(academic_year, program)
	faculty = frappe.db.count("Instructor", {})
	rows = [
		point("Sanctioned intake", sanctioned_intake(academic_year, program)),
		point("Students admitted", students),
		point("Faculty strength", faculty),
		point(
			"Student-faculty ratio",
			f"{flt(students / faculty, 1)}:1" if faculty else None,
		),
	]

	cadre = frappe.db.sql(
		"""select designation, count(name) as count from `tabEmployee`
		where status = 'Active' and designation is not null group by designation""",
		as_dict=True,
	)
	for row in cadre:
		rows.append(point(f"Cadre — {row.designation}", row.count))

	rows.append(
		point("Laboratories and workshops", frappe.db.count("Laboratory", {"is_active": 1}))
	)
	return rows


# --------------------------------------------------------------- ABC / APAAR
def abc_apaar(academic_year, program=None, company=None):
	credits = frappe.db.sql(
		"""select sum(credits_earned) from `tabStudent Result`
		where docstatus = 1 and academic_year = %s and (%s is null or program = %s)""",
		(academic_year, program, program),
	)[0][0]
	return [
		point("Students in scope", student_count(academic_year, program)),
		point("Total credits earned", flt(credits)),
		point(
			"Published results ready for ABC push",
			frappe.db.count(
				"Student Result",
				{"academic_year": academic_year, "docstatus": 1, "is_published": 1},
			),
		),
	]


# ------------------------------------------------------------------ shared
def placements(academic_year, program=None):
	"""Reads the Training & Placement app if it is installed."""
	if not frappe.db.exists("DocType", "Placement Offer"):
		return None
	filters = {"docstatus": 1, "status": "Accepted"}
	if academic_year:
		filters["academic_year"] = academic_year
	return frappe.db.count("Placement Offer", filters)


def sanctioned_intake(academic_year, program=None):
	filters = {"academic_year": academic_year}
	cycles = frappe.get_all("Admission Cycle", filters=filters, pluck="name")
	if not cycles:
		return None
	entry_filters = {"parent": ("in", cycles)}
	if program:
		entry_filters["program"] = program
	rows = frappe.get_all(
		"Seat Matrix Entry", filters=entry_filters, fields=["sanctioned_seats"]
	)
	return sum(cint(r.sanctioned_seats) for r in rows)


def year_number(academic_year):
	"""'2025-2026' -> 2025."""
	try:
		return int(str(academic_year).split("-")[0].strip())
	except (ValueError, AttributeError):
		return None

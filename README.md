# Sanvidhi Education

Campus operations for engineering institutes, built as a single Frappe app that sits
**on top of** ERPNext, ERPNext Education and Frappe Learning rather than replacing any
of them.

Nine functional areas ship inside one Frappe module — `Sanvidhi Education` — so the
institute installs one app, sees one sidebar entry, and upgrades one thing.

| # | Area | What it covers |
|---|------|----------------|
| 1 | Admission & Counselling | Enquiry to enrolment, CAP/state counselling seat import, merit lists, category reservation, document verification |
| 2 | Timetable & Workload | Clash-free scheduling, AICTE/UGC workload norms, elective baskets, substitution register |
| 3 | Examination & Results | Hall tickets, seating plans, invigilation duty, blind valuation, SGPA/CGPA, revaluation, transcripts |
| 4 | CO-PO & Accreditation | Articulation matrix, direct and indirect attainment, NAAC/NBA/NIRF/AISHE/AICTE data packs, IQAC |
| 5 | Fee, Concession & Scholarship | Versioned fee plans, instalments, TFW/EWS, NSP reconciliation, refunds, no-dues |
| 6 | Laboratory & Consumables | Experiment scheduling, indent → Buying, issue → Stock, breakage recovery, calibration |
| 7 | Faculty Appraisal & API | UGC CAS/API scoring, FDP records, student feedback, promotion workflow |
| 8 | Certificates & Document Desk | Bonafide, TC, migration and the rest, with QR-verified issuance and SLA tracking |
| 9 | Parent & Student Portal | Attendance, results, fees, certificates and notices on one login |

---

## Design principles

**Nothing in core is patched.** No ERPNext or Education DocType is overridden. Every
extension happens through this app's own DocTypes, hooks, Custom Fields and Property
Setters, so `bench update` stays safe.

**One ledger.** Fees, concessions, scholarships, lab consumption and breakage recovery
all post through standard ERPNext documents — `Fees`, `Journal Entry`, `Stock Entry`,
`Material Request`. The fee register and the trial balance cannot diverge because
there is only one set of books.

**Concessions are an expense, not a discount.** Relief posts to a concession expense
account rather than netting off revenue, which keeps gross fee, relief and net
receivable separately auditable — the way NAAC and statutory audit want to see it.

**Attainment is computed, not typed.** CO attainment is derived from CO weights on
submitted Marks Entry documents blended with the course exit survey; PO attainment
rolls that up through the correlation matrix. Nobody keys an attainment number by hand.

---

## How it integrates

| This app | Hands off to |
|----------|--------------|
| Admission Application (on submit) | `Student Applicant` |
| Admission Confirmation | `Student` → `Program Enrollment` → Fee Assignment |
| Timetable Plan | `Course Schedule` rows expanded from the weekly pattern |
| Elective Choice (on allotment) | `Course Enrollment` |
| Fee Assignment (on submit) | one `Fees` document per instalment |
| Lab Consumable Indent | `Material Request` → `Purchase Order` → `Purchase Receipt` |
| Lab Consumable Issue | `Stock Entry` (Material Issue) against the lab cost centre |
| Breakage Recovery | `Journal Entry` |
| Scholarship Claim | `Journal Entry` (receivable / income accrual) |
| Lab Equipment | `Asset` |
| Elective courses | `LMS Course` (optional, when Frappe Learning is installed) |

Payments made against `Fees` — including gateway webhooks — flow back onto the Fee
Assignment automatically through a `Payment Entry` hook, so the defaulter report never
lags the cash book.

---

## Installation

```bash
# from the bench directory
bench get-app sanvidhi_education <your-git-url>
bench --site <site> install-app sanvidhi_education
bench --site <site> migrate
bench build --app sanvidhi_education
```

ERPNext is a hard dependency and installation will refuse without it. ERPNext
Education is a soft dependency: without it the app still installs, but the
student, programme, fee and attendance hand-offs stay dormant.

**Requirements:** Frappe v15+, ERPNext v15+, Python 3.10+, MariaDB 10.6+.

### After installing

1. Open **Sanvidhi Education Settings** and set the current academic year and term,
   the attendance and condonation thresholds, the fee reminder window, and the
   direct/indirect attainment weightage.
2. Review the seeded masters (see below) and edit them to match your institute.
3. Assign roles. The app ships eleven of its own; see *Roles* below.
4. Configure the seven approval workflows if your approver roles differ from the
   defaults.

---

## What gets seeded at install

Installation is idempotent — re-running it never duplicates anything.

- **12 reservation categories** — OPEN, SC, ST, OBC, VJNT, SBC, EWS, TFW, PWD, DEF,
  MGMT, NRI, with indicative percentages and cut-off relaxation
- **10 academic time slots** — a conventional eight-period day with breaks and a
  mentoring slot
- **A 10-point absolute grade scheme** — O through F with class-award CGPA bands
- **All 12 NBA graduate attributes** as Programme Outcomes
- **33 accreditation criteria** across NAAC, NBA and NIRF with their weightages
- **11 certificate types** with SLA days and no-dues requirements
- **7 approval workflows** with their states and actions

All of it is editable afterwards. These are starting points, not hard-coded rules.

---

## Roles

| Role | Owns |
|------|------|
| Sanvidhi Education Manager | Everything in the module; final approver on concessions |
| Admission Officer | Enquiries through to confirmation |
| Timetable Coordinator | Plans, elective allotment, substitutions |
| Examination Officer | Events, hall tickets, seating, results |
| IQAC Coordinator | Outcomes, attainment, evidence, data packs |
| Fee Officer | Plans, assignments, concessions, refunds, no-dues |
| Lab Incharge | Experiments, indents, issues, calibration |
| Certificate Officer | The document desk |
| HOD | Departmental approvals |
| Principal | Final authority on CAS, refunds and concessions |
| Academics User | Read-only across the module |

Portal access is separate and row-level: a student sees only their own records, a
guardian only their wards. This is enforced in both `permission_query_conditions`
and `has_permission`, so it holds in list views, reports and the API alike.

---

## Reports

Twenty script reports with filters, charts and conditional formatting:

*Admission Funnel · Seat Matrix Utilisation · Faculty Workload Summary · Timetable
Clash Audit · Result Analysis · Backlog Register · Exam Eligibility Status · CO
Attainment Matrix · PO Attainment Trend · Accreditation Readiness · Fee Collection vs
Demand · Fee Defaulter Ageing · Concession and Scholarship Register · Lab Consumable
Consumption · Lab Indent Status · Equipment Calibration Due · Faculty API Score
Summary · Faculty Development Register · Certificate Desk SLA · Student 360 Snapshot*

## Print formats

Hall Ticket, Grade Card, Certificate (QR-verified) and No Dues Certificate — all Jinja,
all overridable.

---

## Scheduled jobs

| Job | Frequency | Does |
|-----|-----------|------|
| `apply_late_fees` | Daily | Applies the slab or percentage rule to overdue instalments |
| `send_fee_reminders` | Daily | Emails guardians ahead of the due date |
| `send_attendance_alerts` | Daily | Flags students below the shortage threshold |
| `equipment_calibration_reminders` | Daily | Warns lab incharges 15 days out |
| `certificate_sla_escalation` | Daily | Escalates requests past their SLA |
| `expire_campus_notices` | Daily | Retires notices past their validity |
| `refresh_faculty_workload` | Weekly | Re-pulls draft workload from published timetables |
| `sync_fee_payments` | Weekly | Reconciles Fee Assignment against Education Fees |

Every job is idempotent and safe to re-run.

---

## Portal

- `/campus/overview` — attendance, SGPA, CGPA and fee position at a glance
- `/campus/attendance` — course-wise percentages and recent sessions
- `/campus/results` — published semester results with the full course breakdown
- `/campus/fees` — demand, relief, instalments and outstanding
- `/campus/certificates` — raise a request and track it
- `/campus/notices` — circulars filtered to the student's programme
- `/verify-certificate` — public, no login, the target of every certificate QR code

A guardian with more than one ward gets a switcher; context follows them across pages.

---

## Repository layout

```
sanvidhi_education/
├── pyproject.toml
├── license.txt
├── README.md
└── sanvidhi_education/
    ├── hooks.py
    ├── modules.txt
    ├── patches.txt
    ├── tasks.py                    scheduled jobs
    ├── accreditation/
    │   └── collectors.py           NAAC / NBA / NIRF / AISHE / AICTE / ABC extraction
    ├── events/                     doc_events into Student, Fees, Payment Entry, Buying
    ├── overrides/dashboards.py     connections on Student, Instructor, Course
    ├── patches/v1_0/
    ├── public/                     css, js, logo
    ├── setup/
    │   ├── install.py
    │   ├── defaults.py             seed masters
    │   └── workflows.py            seven approval chains
    ├── utils/
    │   ├── academics.py            shared reads against ERPNext Education
    │   ├── permissions.py          role gate and row-level portal scoping
    │   └── print_helpers.py        Jinja helpers
    ├── www/                        campus portal, certificate verification
    └── sanvidhi_education/         the module itself
        ├── doctype/                114 DocTypes
        ├── report/                 20 script reports
        ├── print_format/           4 print formats
        ├── number_card/            4 KPI cards
        └── workspace/              sidebar workspace
```

**114 DocTypes** — 68 masters and transactions, 45 child tables, 1 single settings
doctype; 36 of them submittable.

---

## Development

The DocType JSONs are generated from compact specs rather than hand-written, which is
what keeps naming, permissions and field ordering consistent across 114 doctypes. The
generator (`build.py` plus `spec/*.py`) is kept outside the app; regenerate and commit
the output, don't edit the JSON by hand for structural changes.

Formatting follows Frappe house style — tabs, double quotes, 110-column lines. Run
`ruff check` and `ruff format` before committing; the configuration is in
`pyproject.toml`.

---

## Licence

GNU General Public License v3. Copyright © 2026 Sanvidhi Tech Pvt. Ltd., Pune.

All custom code is delivered to the institute's own Git repository. The institute owns
it outright.

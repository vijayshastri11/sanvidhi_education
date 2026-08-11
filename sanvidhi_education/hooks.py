app_name = "sanvidhi_education"
app_title = "Sanvidhi Education"
app_publisher = "Sanvidhi Tech Pvt. Ltd."
app_description = (
	"Campus operations for engineering institutes on ERPNext — admissions and counselling, "
	"timetable and workload, examinations and results, CO-PO and accreditation, fees and "
	"scholarships, laboratory and consumables, faculty appraisal, certificates and the "
	"parent-student portal."
)
app_email = "support@sanvidhitech.com"
app_license = "gpl-3.0"
app_logo_url = "/assets/sanvidhi_education/images/logo.svg"

# Where the workspace lives. Frappe uses this for the brand link and for the desk
# landing route, so it must match the add_to_apps_screen route below exactly.
app_home = "/desk/sanvidhi-education"

required_apps = ["erpnext"]

# ----------------------------------------------------------------- apps screen
# frappe/apps.py::get_apps() skips any installed app that does not declare this
# hook. Without it there is no tile on /apps and no icon on the desk.
add_to_apps_screen = [
	{
		"name": "sanvidhi_education",
		"logo": "/assets/sanvidhi_education/images/logo.svg",
		"title": "Sanvidhi Education",
		"route": "/desk/sanvidhi-education",
		"has_permission": "sanvidhi_education.utils.permissions.has_app_permission",
	}
]

# -------------------------------------------------------------------- assets
app_include_css = "/assets/sanvidhi_education/css/sanvidhi_education.css"
app_include_js = "/assets/sanvidhi_education/js/sanvidhi_education.js"

# The portal stylesheet is pulled in by the portal templates themselves rather
# than through web_include_css, so it never loads on the login page, the website
# home page or any other app's portal.

# --------------------------------------------------------------------- portal
# The wildcard is deliberately NOT named app_path — that name is reserved by
# Frappe's desk router and shadowing it breaks routing at the site root.
website_route_rules = [
	{"from_route": "/campus/<path:campus_page>", "to_route": "campus"},
]

# --------------------------------------------------------------- installation
after_install = "sanvidhi_education.setup.install.after_install"
before_uninstall = "sanvidhi_education.setup.install.before_uninstall"

# ------------------------------------------------------------------- fixtures
fixtures = [
	{
		"dt": "Role",
		"filters": [
			[
				"name",
				"in",
				[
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
					"Academics User",
				],
			]
		],
	},
	{
		"dt": "Workflow",
		"filters": [
			[
				"document_type",
				"in",
				[
					"Concession Application",
					"Lab Consumable Indent",
					"Certificate Request",
					"CAS Promotion Application",
					"Substitution Request",
					"Fee Refund Request",
					"Instalment Reschedule Request",
				],
			]
		],
	},
	{"dt": "Custom Field", "filters": [["module", "=", "Sanvidhi Education"]]},
	{"dt": "Property Setter", "filters": [["module", "=", "Sanvidhi Education"]]},
]

# ----------------------------------------------------------------- doc events
doc_events = {
	"Student": {
		"after_insert": "sanvidhi_education.events.student.after_insert",
	},
	"Fees": {
		"on_submit": "sanvidhi_education.events.fees.on_submit",
		"on_cancel": "sanvidhi_education.events.fees.on_cancel",
	},
	"Payment Entry": {
		"on_submit": "sanvidhi_education.events.fees.on_payment",
		"on_cancel": "sanvidhi_education.events.fees.on_payment",
	},
	"Material Request": {
		"on_submit": "sanvidhi_education.events.buying.on_material_request",
	},
	"Purchase Order": {
		"on_submit": "sanvidhi_education.events.buying.on_purchase_order",
	},
	"Purchase Receipt": {
		"on_submit": "sanvidhi_education.events.buying.on_purchase_receipt",
	},
}

# ------------------------------------------------------------------ scheduler
scheduler_events = {
	"daily_long": [
		"sanvidhi_education.tasks.apply_late_fees",
		"sanvidhi_education.tasks.send_fee_reminders",
		"sanvidhi_education.tasks.send_attendance_alerts",
		"sanvidhi_education.tasks.equipment_calibration_reminders",
		"sanvidhi_education.tasks.certificate_sla_escalation",
		"sanvidhi_education.tasks.expire_campus_notices",
	],
	"weekly_long": [
		"sanvidhi_education.tasks.refresh_faculty_workload",
		"sanvidhi_education.tasks.sync_fee_payments",
	],
}

# ------------------------------------------------------------------ overrides
override_doctype_dashboards = {
	"Student": "sanvidhi_education.overrides.dashboards.student_dashboard",
	"Instructor": "sanvidhi_education.overrides.dashboards.instructor_dashboard",
	"Course": "sanvidhi_education.overrides.dashboards.course_dashboard",
}

# ---------------------------------------------------------------- permissions
permission_query_conditions = {
	"Fee Assignment": "sanvidhi_education.utils.permissions.student_query_condition",
	"Student Result": "sanvidhi_education.utils.permissions.student_query_condition",
	"Certificate Request": "sanvidhi_education.utils.permissions.student_query_condition",
	"Hall Ticket": "sanvidhi_education.utils.permissions.student_query_condition",
}

has_permission = {
	"Fee Assignment": "sanvidhi_education.utils.permissions.student_has_permission",
	"Student Result": "sanvidhi_education.utils.permissions.student_has_permission",
	"Certificate Request": "sanvidhi_education.utils.permissions.student_has_permission",
	"Hall Ticket": "sanvidhi_education.utils.permissions.student_has_permission",
}

# ---------------------------------------------------------------------- jinja
jinja = {
	"methods": [
		"sanvidhi_education.utils.academics.get_attendance_percentage",
		"sanvidhi_education.utils.academics.get_outstanding_dues",
		"sanvidhi_education.utils.print_helpers.qr_code",
		"sanvidhi_education.utils.print_helpers.amount_in_words",
	]
}

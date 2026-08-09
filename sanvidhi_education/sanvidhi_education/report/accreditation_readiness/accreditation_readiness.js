// Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors

frappe.query_reports["Accreditation Readiness"] = {
	filters: [
		{
			fieldname: "framework",
			label: "Framework",
			fieldtype: "Select",
			options: ["", "NAAC", "NBA", "NIRF", "AISHE", "AICTE", "UGC", "ABC / APAAR"],
		},
		{
			fieldname: "academic_year",
			label: "Academic Year",
			fieldtype: "Link",
			options: "Academic Year",
		},
	],
};

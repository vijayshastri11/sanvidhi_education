// Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors

frappe.query_reports["Fee Collection vs Demand"] = {
	filters: [
		{ fieldname: "company", label: "Institute", fieldtype: "Link", options: "Company" },
		{ fieldname: "program", label: "Programme", fieldtype: "Link", options: "Program" },
		{
			fieldname: "academic_year",
			label: "Academic Year",
			fieldtype: "Link",
			options: "Academic Year",
		},
	],
};

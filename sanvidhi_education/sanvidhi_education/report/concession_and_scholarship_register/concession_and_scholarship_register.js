// Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors

frappe.query_reports["Concession and Scholarship Register"] = {
	filters: [
		{ fieldname: "program", label: "Programme", fieldtype: "Link", options: "Program" },
		{
			fieldname: "academic_year",
			label: "Academic Year",
			fieldtype: "Link",
			options: "Academic Year",
		},
		{
			fieldname: "concession_scheme",
			label: "Concession Scheme",
			fieldtype: "Link",
			options: "Concession Scheme",
		},
		{
			fieldname: "scholarship_scheme",
			label: "Scholarship Scheme",
			fieldtype: "Link",
			options: "Scholarship Scheme",
		},
	],
};

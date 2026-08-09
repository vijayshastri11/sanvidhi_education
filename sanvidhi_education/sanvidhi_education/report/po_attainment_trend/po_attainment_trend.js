// Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors

frappe.query_reports["PO Attainment Trend"] = {
	filters: [
		{ fieldname: "program", label: "Programme", fieldtype: "Link", options: "Program" },
		{
			fieldname: "academic_year",
			label: "Academic Year",
			fieldtype: "Link",
			options: "Academic Year",
		},
	],
};

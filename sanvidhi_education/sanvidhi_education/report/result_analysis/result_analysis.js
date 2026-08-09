// Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors

frappe.query_reports["Result Analysis"] = {
	filters: [
		{ fieldname: "program", label: "Programme", fieldtype: "Link", options: "Program" },
		{
			fieldname: "academic_year",
			label: "Academic Year",
			fieldtype: "Link",
			options: "Academic Year",
		},
		{
			fieldname: "academic_term",
			label: "Academic Term",
			fieldtype: "Link",
			options: "Academic Term",
		},
		{ fieldname: "semester", label: "Semester", fieldtype: "Int" },
	],
};

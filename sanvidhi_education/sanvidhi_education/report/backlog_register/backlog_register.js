// Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors

frappe.query_reports["Backlog Register"] = {
	filters: [
		{ fieldname: "program", label: "Programme", fieldtype: "Link", options: "Program" },
		{
			fieldname: "academic_year",
			label: "Academic Year",
			fieldtype: "Link",
			options: "Academic Year",
		},
		{ fieldname: "semester", label: "Semester", fieldtype: "Int" },
		{ fieldname: "student", label: "Student", fieldtype: "Link", options: "Student" },
	],
};

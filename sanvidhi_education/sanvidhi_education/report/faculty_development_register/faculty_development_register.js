// Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors

frappe.query_reports["Faculty Development Register"] = {
	filters: [
		{ fieldname: "instructor", label: "Instructor", fieldtype: "Link", options: "Instructor" },
		{ fieldname: "department", label: "Department", fieldtype: "Link", options: "Department" },
		{
			fieldname: "from_date",
			label: "From Date",
			fieldtype: "Date",
			default: frappe.datetime.year_start(),
		},
		{
			fieldname: "to_date",
			label: "To Date",
			fieldtype: "Date",
			default: frappe.datetime.get_today(),
		},
	],
};

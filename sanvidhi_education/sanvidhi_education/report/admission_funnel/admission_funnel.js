// Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors

frappe.query_reports["Admission Funnel"] = {
	filters: [
		{
			fieldname: "admission_cycle",
			label: "Admission Cycle",
			fieldtype: "Link",
			options: "Admission Cycle",
		},
		{ fieldname: "from_date", label: "From Date", fieldtype: "Date" },
		{ fieldname: "to_date", label: "To Date", fieldtype: "Date" },
	],
};

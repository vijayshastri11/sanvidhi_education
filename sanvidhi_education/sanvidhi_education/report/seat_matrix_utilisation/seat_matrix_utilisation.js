// Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors

frappe.query_reports["Seat Matrix Utilisation"] = {
	filters: [
		{
			fieldname: "admission_cycle",
			label: "Admission Cycle",
			fieldtype: "Link",
			options: "Admission Cycle",
			reqd: 1,
		},
		{ fieldname: "program", label: "Programme", fieldtype: "Link", options: "Program" },
	],
};

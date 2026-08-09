// Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors

frappe.query_reports["Exam Eligibility Status"] = {
	filters: [
		{
			fieldname: "examination_event",
			label: "Examination Event",
			fieldtype: "Link",
			options: "Examination Event",
			reqd: 1,
		},
		{
			fieldname: "eligibility_status",
			label: "Eligibility",
			fieldtype: "Select",
			options: [
				"",
				"Eligible",
				"Condonation Required",
				"Blocked - Attendance",
				"Blocked - Fees",
				"Blocked - Discipline",
			],
		},
	],
};

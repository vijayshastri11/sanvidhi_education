// Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors

frappe.query_reports["Lab Indent Status"] = {
	filters: [
		{ fieldname: "laboratory", label: "Laboratory", fieldtype: "Link", options: "Laboratory" },
		{ fieldname: "department", label: "Department", fieldtype: "Link", options: "Department" },
		{ fieldname: "pending_only", label: "Pending Only", fieldtype: "Check", default: 1 },
	],
};

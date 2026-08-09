// Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors

frappe.query_reports["Lab Consumable Consumption"] = {
	filters: [
		{ fieldname: "laboratory", label: "Laboratory", fieldtype: "Link", options: "Laboratory" },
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

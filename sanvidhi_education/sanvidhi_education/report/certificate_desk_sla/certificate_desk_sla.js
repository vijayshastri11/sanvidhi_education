// Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors

frappe.query_reports["Certificate Desk SLA"] = {
	filters: [
		{
			fieldname: "certificate_type",
			label: "Certificate Type",
			fieldtype: "Link",
			options: "Certificate Type",
		},
		{ fieldname: "student", label: "Student", fieldtype: "Link", options: "Student" },
		{
			fieldname: "from_date",
			label: "From Date",
			fieldtype: "Date",
			default: frappe.datetime.add_months(frappe.datetime.get_today(), -3),
		},
		{
			fieldname: "to_date",
			label: "To Date",
			fieldtype: "Date",
			default: frappe.datetime.get_today(),
		},
		{ fieldname: "pending_only", label: "Pending Only", fieldtype: "Check" },
	],
	formatter(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (column.fieldname === "sla_status" && data) {
			const colour = {
				Met: "var(--green-600)",
				Breached: "var(--red-600)",
				Overdue: "var(--red-600)",
				"In Progress": "var(--blue-600)",
			}[data.sla_status];
			if (colour) value = `<span style="color:${colour}">${value}</span>`;
		}
		return value;
	},
};

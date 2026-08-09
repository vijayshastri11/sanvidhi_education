// Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors

frappe.query_reports["Faculty Workload Summary"] = {
	filters: [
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
		{ fieldname: "department", label: "Department", fieldtype: "Link", options: "Department" },
		{ fieldname: "instructor", label: "Instructor", fieldtype: "Link", options: "Instructor" },
	],
	formatter(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (column.fieldname === "norm_status" && data) {
			if ((data.norm_status || "").startsWith("Over")) {
				value = `<span style="color:var(--red-600)">${value}</span>`;
			} else if ((data.norm_status || "").startsWith("Under")) {
				value = `<span style="color:var(--orange-600)">${value}</span>`;
			}
		}
		return value;
	},
};

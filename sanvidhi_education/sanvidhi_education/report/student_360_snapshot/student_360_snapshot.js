// Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors

frappe.query_reports["Student 360 Snapshot"] = {
	filters: [
		{ fieldname: "program", label: "Programme", fieldtype: "Link", options: "Program" },
		{
			fieldname: "academic_year",
			label: "Academic Year",
			fieldtype: "Link",
			options: "Academic Year",
		},
		{ fieldname: "student", label: "Student", fieldtype: "Link", options: "Student" },
		{ fieldname: "at_risk_only", label: "At-Risk Only", fieldtype: "Check" },
		{ fieldname: "limit", label: "Row Limit", fieldtype: "Int", default: 500 },
	],
	formatter(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (column.fieldname === "risk_flag" && data && data.risk_flag !== "-") {
			value = `<span style="color:var(--red-600)">${value}</span>`;
		}
		return value;
	},
};

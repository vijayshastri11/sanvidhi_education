// Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors

frappe.query_reports["CO Attainment Matrix"] = {
	filters: [
		{ fieldname: "program", label: "Programme", fieldtype: "Link", options: "Program" },
		{
			fieldname: "academic_year",
			label: "Academic Year",
			fieldtype: "Link",
			options: "Academic Year",
		},
		{ fieldname: "course", label: "Course", fieldtype: "Link", options: "Course" },
		{ fieldname: "only_gaps", label: "Only Unmet Targets", fieldtype: "Check" },
	],
	formatter(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (column.fieldname === "final_attainment" && data && !data.target_met) {
			value = `<span style="color:var(--red-600)">${value}</span>`;
		}
		return value;
	},
};

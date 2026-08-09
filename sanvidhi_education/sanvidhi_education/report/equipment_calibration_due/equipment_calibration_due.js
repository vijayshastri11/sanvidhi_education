// Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors

frappe.query_reports["Equipment Calibration Due"] = {
	filters: [
		{ fieldname: "laboratory", label: "Laboratory", fieldtype: "Link", options: "Laboratory" },
		{ fieldname: "days_ahead", label: "Days Ahead", fieldtype: "Int", default: 60 },
	],
	formatter(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (column.fieldname === "days_to_due" && data && data.days_to_due < 0) {
			value = `<span style="color:var(--red-600)">${value}</span>`;
		}
		return value;
	},
};

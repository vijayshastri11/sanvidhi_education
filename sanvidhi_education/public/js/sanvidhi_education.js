// Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors

frappe.provide("sanvidhi_education");

sanvidhi_education.attainment_pill = function (value, target) {
	const met = flt(value) >= flt(target);
	const cls = met ? "se-attainment se-attainment--met" : "se-attainment se-attainment--gap";
	return `<span class="${cls}">${flt(value, 2)}</span>`;
};

sanvidhi_education.render_timetable = function (wrapper, grid) {
	// grid: { days: [...], slots: [...], cells: { "Monday|P1": {course, instructor, room} } }
	if (!grid || !grid.days || !grid.days.length) {
		$(wrapper).html('<p class="text-muted">Nothing scheduled yet.</p>');
		return;
	}
	let html = '<table class="se-timetable"><thead><tr><th>Slot</th>';
	grid.days.forEach((d) => (html += `<th>${frappe.utils.escape_html(d)}</th>`));
	html += "</tr></thead><tbody>";

	grid.slots.forEach((slot) => {
		html += `<tr><th>${frappe.utils.escape_html(slot)}</th>`;
		grid.days.forEach((day) => {
			const cell = grid.cells[`${day}|${slot}`];
			if (!cell) {
				html += "<td></td>";
			} else {
				html +=
					`<td class="${cell.clash ? "se-clash" : ""}">` +
					`<div class="se-course">${frappe.utils.escape_html(cell.course || "")}</div>` +
					`<div class="se-meta">${frappe.utils.escape_html(
						[cell.instructor, cell.room].filter(Boolean).join(" · ")
					)}</div></td>`;
			}
		});
		html += "</tr>";
	});
	html += "</tbody></table>";
	$(wrapper).html(html);
};

// Every submittable document in this app gets the same "open the linked
// ERPNext record" affordance, so it lives here rather than in each form.
sanvidhi_education.link_button = function (frm, fieldname, doctype, label) {
	if (!frm.doc[fieldname]) return;
	frm.add_custom_button(
		label || doctype,
		() => frappe.set_route("Form", doctype, frm.doc[fieldname]),
		__("Linked Records")
	);
};

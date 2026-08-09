# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import json

import frappe
from frappe.model.document import Document
from frappe.utils import flt, now_datetime

from sanvidhi_education.accreditation import collectors


class AccreditationDataPack(Document):
	def validate(self):
		self.total_data_points = len(self.data_points)
		self.auto_filled = sum(1 for r in self.data_points if r.source == "Auto - ERP")
		self.manual_pending = sum(1 for r in self.data_points if r.source == "Pending")

	def on_submit(self):
		if self.status == "Draft":
			self.db_set("status", "Generated")

	@frappe.whitelist()
	def generate(self):
		"""Pull every data point this framework needs straight out of the ERP."""
		collected = collectors.collect(
			framework=self.framework,
			academic_year=self.academic_year,
			program=self.program,
			company=self.company,
		)
		self.data_points = []
		for item in collected:
			self.append(
				"data_points",
				{
					"data_point": item["label"],
					"accreditation_criterion": item.get("criterion"),
					"value": item.get("value"),
					"source": item.get("source", "Auto - ERP"),
					"source_reference": item.get("reference"),
				},
			)
		self.generated_on = now_datetime()
		self.generated_by = frappe.session.user
		self.validate()
		return len(self.data_points)

	@frappe.whitelist()
	def export_json(self):
		payload = {
			"framework": self.framework,
			"academic_year": self.academic_year,
			"program": self.program,
			"institute": self.company,
			"generated_on": str(self.generated_on or now_datetime()),
			"data_points": [
				{
					"label": r.data_point,
					"criterion": r.accreditation_criterion,
					"value": r.value,
					"source": r.source,
				}
				for r in self.data_points
			],
		}
		filename = f"{frappe.scrub(self.framework)}_{frappe.scrub(self.academic_year)}.json"
		file_doc = frappe.get_doc(
			{
				"doctype": "File",
				"file_name": filename,
				"attached_to_doctype": self.doctype,
				"attached_to_name": self.name,
				"is_private": 1,
				"content": json.dumps(payload, indent=2, default=str),
			}
		).insert(ignore_permissions=True)
		self.db_set("export_file", file_doc.file_url)
		return file_doc.file_url

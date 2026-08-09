# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class EquipmentCalibrationLog(Document):
	def on_update(self):
		self.update_equipment()

	def update_equipment(self):
		if not self.lab_equipment:
			return

		updates = {}
		if self.activity_type == "Calibration" and self.result in ("Pass", "Pass with Observation"):
			updates["last_calibration_date"] = self.activity_date
			updates["status"] = "Working"
		if self.result == "Fail":
			updates["status"] = "Faulty"
		if self.result == "Condemned" or self.activity_type == "Condemnation":
			updates["status"] = "Condemned"

		if updates:
			frappe.db.set_value("Lab Equipment", self.lab_equipment, updates)
			doc = frappe.get_doc("Lab Equipment", self.lab_equipment)
			doc.set_next_calibration()
			doc.db_set("next_calibration_date", doc.next_calibration_date)

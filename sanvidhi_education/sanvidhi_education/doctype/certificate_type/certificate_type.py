# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt


class CertificateType(Document):
	def validate(self):
		if flt(self.fee_amount) and not (self.income_account or self.fee_category):
			frappe.msgprint(
				"A fee is set but no income account or fee head - the receipt will not post "
				"to the ledger.",
				indicator="orange",
				alert=True,
			)

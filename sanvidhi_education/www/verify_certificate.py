# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

"""Public certificate verification — the page behind the QR code."""

import frappe

from sanvidhi_education.sanvidhi_education.doctype.issued_certificate.issued_certificate import (
	verify,
)

no_cache = 1


def get_context(context):
	context.no_cache = 1
	context.title = "Verify Certificate"
	code = (frappe.form_dict.get("code") or "").strip()
	context.code = code
	context.checked = bool(code)
	context.result = verify(code) if code else None
	return context

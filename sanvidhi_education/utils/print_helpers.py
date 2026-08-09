# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

"""Helpers exposed to Jinja for print formats."""

import base64
import io

import frappe
from frappe.utils import flt, money_in_words


def qr_code(data, size=120):
	"""Inline SVG QR code. Falls back to the raw text if pyqrcode is absent."""
	if not data:
		return ""
	try:
		import pyqrcode
	except ImportError:
		return f'<span class="qr-fallback">{frappe.utils.escape_html(data)}</span>'

	code = pyqrcode.create(data, error="M")
	buffer = io.BytesIO()
	code.png(buffer, scale=4)
	encoded = base64.b64encode(buffer.getvalue()).decode()
	return (
		f'<img src="data:image/png;base64,{encoded}" width="{size}" height="{size}" '
		f'alt="Verification QR code" />'
	)


def amount_in_words(amount, currency=None):
	currency = currency or frappe.defaults.get_global_default("currency") or "INR"
	return money_in_words(flt(amount), currency)


def institute_header(company=None):
	company = company or frappe.defaults.get_user_default("Company")
	if not company:
		return ""
	doc = frappe.get_cached_doc("Company", company)
	return frappe.render_template(
		"""<div class="institute-header">
			<h3>{{ name }}</h3>
			<div class="text-muted small">{{ address or "" }}</div>
		</div>""",
		{"name": doc.company_name, "address": doc.get("address") or ""},
	)

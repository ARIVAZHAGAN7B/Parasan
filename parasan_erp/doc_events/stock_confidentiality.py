"""Server-side onload confidentiality guard for stock documents."""

from __future__ import annotations

import frappe

from parasan_erp.utils.report_security import is_rate_restricted_user


def strip_financial_onload_data(doc, method=None):
	"""Remove computed tax/breakup HTML from __onload for rate-restricted stock users."""
	if not is_rate_restricted_user():
		return

	if hasattr(doc, "other_charges_calculation"):
		doc.other_charges_calculation = None
	if hasattr(doc, "gst_breakup_table"):
		doc.gst_breakup_table = None

	onload = doc.get("__onload")
	if isinstance(onload, dict):
		onload.pop("other_charges_calculation", None)
		ic_virtual = onload.get("ic_virtual_fields")
		if isinstance(ic_virtual, dict):
			ic_virtual.pop("gst_breakup_table", None)

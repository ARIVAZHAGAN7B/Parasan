# Copyright (c) 2026, parasan and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt


def has_high_discount(doc):
	if flt(doc.get("additional_discount_percentage")) > 5:
		return True
	total = flt(doc.get("total")) or flt(doc.get("net_total"))
	if total > 0 and flt(doc.get("discount_amount")) > total * 0.05:
		return True
	for row in doc.get("items") or []:
		if flt(row.discount_percentage) > 5:
			return True
		if flt(row.price_list_rate) > 0 and flt(row.rate) < flt(row.price_list_rate) * 0.95:
			return True
	return False


def block_unapproved_print(doc, method=None, print_settings=None):
	if frappe.session.user == "Administrator":
		return
	roles = set(frappe.get_roles())
	if roles & {"Director", "System Manager"}:
		return
	approved = doc.get("workflow_state") == "Approved" or doc.docstatus == 1
	if has_high_discount(doc) and not approved:
		frappe.throw(
			_("Quotations with >5% discount require Director approval before printing or downloading PDF."),
			frappe.PermissionError,
		)

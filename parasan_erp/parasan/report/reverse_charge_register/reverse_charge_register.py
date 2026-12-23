# Copyright (c) 2026, parasan and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import date_diff, flt, getdate, today


def execute(filters=None):
	filters = filters or {}
	columns = get_columns()
	data = get_data(filters)
	return columns, data


def get_columns():
	return [
		{
			"fieldname": "party",
			"label": _("Party"),
			"fieldtype": "Link",
			"options": "Supplier",
			"width": 180,
		},
		{
			"fieldname": "gstin",
			"label": _("GSTIN"),
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"fieldname": "supplier_bill_no",
			"label": _("Supplier Bill No"),
			"fieldtype": "Data",
			"width": 130,
		},
		{
			"fieldname": "self_bill_no",
			"label": _("Self Bill No"),
			"fieldtype": "Link",
			"options": "Purchase Invoice",
			"width": 150,
		},
		{
			"fieldname": "receipt_date",
			"label": _("Receipt Date"),
			"fieldtype": "Date",
			"width": 110,
		},
		{
			"fieldname": "cgst",
			"label": _("CGST"),
			"fieldtype": "Currency",
			"width": 110,
		},
		{
			"fieldname": "sgst",
			"label": _("SGST"),
			"fieldtype": "Currency",
			"width": 110,
		},
		{
			"fieldname": "igst",
			"label": _("IGST"),
			"fieldtype": "Currency",
			"width": 110,
		},
		{
			"fieldname": "days_left",
			"label": _("Days Left"),
			"fieldtype": "Int",
			"width": 100,
		},
		{
			"fieldname": "irn",
			"label": _("IRN"),
			"fieldtype": "Data",
			"width": 180,
		},
	]


def _get_rcm_tax_amounts(pi_name):
	taxes = frappe.get_all(
		"Purchase Taxes and Charges",
		filters={"parent": pi_name},
		fields=["account_head", "add_deduct_tax", "base_tax_amount"],
	)
	cgst = sgst = igst = 0.0
	for t in taxes:
		head = (t.account_head or "").upper()
		amt = abs(flt(t.base_tax_amount))
		if "CGST" in head:
			cgst = max(cgst, amt)
		elif "SGST" in head:
			sgst = max(sgst, amt)
		elif "IGST" in head:
			igst = max(igst, amt)
	return cgst, sgst, igst


def get_data(filters):
	conditions = [
		"pi.docstatus = 1",
		"(IFNULL(pi.is_reverse_charge, 0) = 1 OR IFNULL(pi.tax_category, '') LIKE '%%Reverse Charge%%' OR IFNULL(pi.tax_category, '') LIKE '%%RCM%%')",
	]
	params = {}
	if filters.get("from_date"):
		conditions.append("pi.posting_date >= %(from_date)s")
		params["from_date"] = filters["from_date"]
	if filters.get("to_date"):
		conditions.append("pi.posting_date <= %(to_date)s")
		params["to_date"] = filters["to_date"]

	has_irn = frappe.db.has_column("Purchase Invoice", "irn")
	irn_select = "IFNULL(pi.irn, '-') AS irn" if has_irn else "'-' AS irn"

	invoices = frappe.db.sql(
		f"""
		SELECT
			pi.name,
			pi.supplier,
			pi.supplier_gstin,
			pi.bill_no,
			pi.posting_date,
			{irn_select}
		FROM `tabPurchase Invoice` pi
		WHERE {" AND ".join(conditions)}
		ORDER BY pi.posting_date ASC, pi.name ASC
		""",
		params,
		as_dict=True,
	)

	cur_date = getdate(today())
	data = []
	for inv in invoices:
		cgst, sgst, igst = _get_rcm_tax_amounts(inv.name)
		days_left = 30 - date_diff(cur_date, getdate(inv.posting_date))
		is_self_bill = inv.name.startswith(("RCMD", "RCMI"))
		data.append(
			{
				"party": inv.supplier,
				"gstin": inv.supplier_gstin or "-",
				"supplier_bill_no": inv.bill_no or "-",
				"self_bill_no": inv.name if is_self_bill else "-",
				"receipt_date": inv.posting_date,
				"cgst": cgst,
				"sgst": sgst,
				"igst": igst,
				"days_left": days_left,
				"irn": inv.irn or "-",
			}
		)

	return data

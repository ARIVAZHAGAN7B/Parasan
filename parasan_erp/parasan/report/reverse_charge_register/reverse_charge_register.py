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
			"fieldtype": "Data",
			"width": 130,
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
	add_totals = {"CGST": 0.0, "SGST": 0.0, "IGST": 0.0}
	deduct_totals = {"CGST": 0.0, "SGST": 0.0, "IGST": 0.0}
	for t in taxes:
		head = (t.account_head or "").upper()
		amt = abs(flt(t.base_tax_amount))
		bucket = deduct_totals if t.add_deduct_tax == "Deduct" else add_totals
		for tax_type in ("CGST", "SGST", "IGST"):
			if tax_type in head:
				bucket[tax_type] += amt
				break

	return (
		add_totals["CGST"] or deduct_totals["CGST"],
		add_totals["SGST"] or deduct_totals["SGST"],
		add_totals["IGST"] or deduct_totals["IGST"],
	)


def _format_days_left(posting_date, cur_date, is_self_bill, supplier_gstin):
	if is_self_bill:
		return _("Raised")
	if supplier_gstin:
		return "-"
	remaining = 30 - date_diff(cur_date, getdate(posting_date))
	if remaining > 0:
		return str(remaining)
	if remaining < 0:
		return _("0 (Overdue {0}d)").format(abs(remaining))
	return "0"


def get_data(filters):
	conditions = [
		"pi.docstatus = 1",
		"(IFNULL(pi.is_reverse_charge, 0) = 1 OR IFNULL(pi.tax_category, '') LIKE '%%Reverse Charge%%' OR IFNULL(pi.tax_category, '') LIKE '%%RCM%%' OR pi.name LIKE 'RCMD%%' OR pi.name LIKE 'RCMI%%')",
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
		is_self_bill = inv.name.startswith(("RCMD", "RCMI"))
		days_left = _format_days_left(inv.posting_date, cur_date, is_self_bill, inv.supplier_gstin)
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

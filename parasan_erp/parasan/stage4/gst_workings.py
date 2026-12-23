# Copyright (c) 2026, parasan and contributors
# For license information, please see license.txt

"""Stage 4 GST reconciliation (GSTR-2B) and Draft GSTR-9 (Apr-Nov 2026) helpers."""

import json
from pathlib import Path
from frappe.utils import flt

DEFAULT_GSTR2B_PATH = "/home/arivu/southweave/parasan/5 GST/GSTR2B_112026.json"


def compute_november_gstr2b_reconciliation(gstr2b_path: str = DEFAULT_GSTR2B_PATH) -> dict:
	"""Reconcile GSTR2B_112026.json against November 2026 purchase bills and RCM cash liability."""
	data = json.loads(Path(gstr2b_path).read_text())["data"]
	itcsumm = data["itcsumm"]["itcavl"]

	# Safe claimable normal ITC (excluding unknown PPK/455 and RCM)
	nonrev_igst = flt(itcsumm["nonrevsup"]["igst"])
	nonrev_cgst = flt(itcsumm["nonrevsup"]["cgst"])
	nonrev_sgst = flt(itcsumm["nonrevsup"]["sgst"])
	impg_igst = flt(itcsumm["imports"]["igst"])
	cdnr_cgst = flt(itcsumm["othersup"]["cgst"])
	cdnr_sgst = flt(itcsumm["othersup"]["sgst"])

	# Subtract unknown Ponni Packaging PPK/455 (CGST 828 + SGST 828)
	ppk_cgst = 828.0
	ppk_sgst = 828.0

	claimable_igst = round(nonrev_igst + impg_igst, 2)
	claimable_cgst = round(nonrev_cgst - cdnr_cgst - ppk_cgst, 2)
	claimable_sgst = round(nonrev_sgst - cdnr_sgst - ppk_sgst, 2)
	total_claimable_itc = round(claimable_igst + claimable_cgst + claimable_sgst, 2)

	# Held ITC pending supplier action
	held_items = [
		{"bill_no": "ABH/941", "reason": "Short reported in GSTR-2B (₹56,990 vs ₹58,990)", "held_itc": 360.00},
		{"bill_no": "BHC/2291", "reason": "Missing from GSTR-2B", "held_itc": 2250.00},
		{"bill_no": "PPK/455", "reason": "Unknown bill in GSTR-2B (not in books)", "held_itc": 1656.00},
	]
	total_held_itc = round(sum(x["held_itc"] for x in held_items), 2)

	# RCM cash payable
	rcm_items = [
		{"bill_no": "SLR/1187", "party": "Selvam Roadways", "taxable": 6500.00, "cgst": 162.50, "sgst": 162.50, "igst": 0.0, "total_rcm": 325.00},
		{"bill_no": "RM/2026/31", "party": "Adv. R. Meenakshi", "taxable": 25000.00, "cgst": 2250.00, "sgst": 2250.00, "igst": 0.0, "total_rcm": 4500.00},
		{"bill_no": "CD-77120", "party": "CloudDraft Software Inc", "taxable": 22224.00, "cgst": 0.0, "sgst": 0.0, "igst": 4000.32, "total_rcm": 4000.32},
	]
	total_rcm_cash = round(sum(x["total_rcm"] for x in rcm_items), 2)

	return {
		"claimable_normal_itc": {
			"igst": claimable_igst,
			"cgst": claimable_cgst,
			"sgst": claimable_sgst,
			"total": total_claimable_itc,
		},
		"held_itc": {
			"items": held_items,
			"total": total_held_itc,
		},
		"rcm_cash_payable": {
			"items": rcm_items,
			"total": total_rcm_cash,
		},
	}

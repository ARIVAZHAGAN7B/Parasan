# Copyright (c) 2026, parasan and contributors
# For license information, please see license.txt

"""Stage 4 reconciliation, prerequisite validation, and month-end closing helpers."""

import frappe
from frappe.utils import flt

COMPANY = "Parasan Machineries Private Limited"
BANK_ACCOUNT = "Kaveri Commercial Bank - Current A/c - PMPL"
TEMP_OPENING_ACCOUNT = "Temporary Opening - PMPL"

OPENING_DATE = "2026-10-31"
MONTH_END_DATE = "2026-11-30"

FX_RATES_30_NOV = {
	"USD": 93.10,
	"EUR": 107.80,
}


@frappe.whitelist()
def validate_stage4_prerequisites():
	"""Verify Stage 3 Opening Balances are posted and Temporary Opening is zero."""
	checks = {
		"opening_stock_reconciliation": frappe.db.count(
			"Stock Reconciliation",
			{"company": COMPANY, "docstatus": 1, "purpose": "Opening Stock", "posting_date": OPENING_DATE},
		),
		"opening_sales_invoices": frappe.db.count(
			"Sales Invoice", {"company": COMPANY, "docstatus": 1, "is_opening": "Yes"}
		),
		"opening_purchase_invoices": frappe.db.count(
			"Purchase Invoice", {"company": COMPANY, "docstatus": 1, "is_opening": "Yes"}
		),
		"opening_journal_entries": frappe.db.count(
			"Journal Entry", {"company": COMPANY, "docstatus": 1, "voucher_type": "Opening Entry"}
		),
	}

	temp_balance = flt(
		frappe.db.sql(
			"""
			SELECT IFNULL(SUM(debit - credit), 0)
			FROM `tabGL Entry`
			WHERE company = %s AND is_cancelled = 0 AND account = %s
			""",
			(COMPANY, TEMP_OPENING_ACCOUNT),
		)[0][0]
	)

	ready = (
		checks["opening_stock_reconciliation"] >= 1
		and checks["opening_sales_invoices"] >= 5
		and checks["opening_purchase_invoices"] >= 4
		and checks["opening_journal_entries"] >= 1
		and abs(temp_balance) < 0.01
	)

	return {
		"ready": ready,
		"checks": checks,
		"temporary_opening_balance": round(temp_balance, 2),
	}


def compute_brs_summary(
	bank_closing: float = 641916.00,
	unpresented_cheques: float = 36580.00,
	uncleared_cheques: float = 62350.00,
) -> dict:
	"""Compute Bank Reconciliation Statement bridging Bank Closing to Book Balance."""
	book_balance = flt(bank_closing) - flt(unpresented_cheques) + flt(uncleared_cheques)
	return {
		"bank_closing": round(flt(bank_closing), 2),
		"less_unpresented_cheques": round(flt(unpresented_cheques), 2),
		"add_uncleared_cheques": round(flt(uncleared_cheques), 2),
		"reconciled_book_balance": round(book_balance, 2),
	}


@frappe.whitelist()
def get_live_bank_book_balance(as_of_date: str = "2026-11-27") -> dict:
	"""Fetch live GL balance for Kaveri Commercial Bank up to as_of_date and compare to BRS target."""
	book_gl = flt(
		frappe.db.sql(
			"""
			SELECT IFNULL(SUM(debit - credit), 0)
			FROM `tabGL Entry`
			WHERE company = %s AND is_cancelled = 0
				AND account = %s AND posting_date <= %s
			""",
			(COMPANY, BANK_ACCOUNT, as_of_date),
		)[0][0]
	)
	expected = compute_brs_summary()
	return {
		"as_of_date": as_of_date,
		"live_gl_balance": round(book_gl, 2),
		"expected_reconciled_book_balance": expected["reconciled_book_balance"],
		"difference": round(book_gl - expected["reconciled_book_balance"], 2),
	}


def compute_fx_revaluation_summary() -> dict:
	"""Compute expected 30-Nov-2026 unrealized FX gain/loss across open foreign-currency bills."""
	items = [
		{
			"party": "Al Noor Food Equipment Trading LLC",
			"voucher": "EXP/26-27/0015",
			"side": "Receivable",
			"currency": "USD",
			"amount": 1560.0,
			"booking_rate": 92.40,
			"closing_rate": FX_RATES_30_NOV["USD"],
		},
		{
			"party": "CloudDraft Software Inc",
			"voucher": "CD-77120",
			"side": "Payable",
			"currency": "USD",
			"amount": 240.0,
			"booking_rate": 92.60,
			"closing_rate": FX_RATES_30_NOV["USD"],
		},
		{
			"party": "Nordhafen Antriebe GmbH",
			"voucher": "NA-10442",
			"side": "Payable",
			"currency": "EUR",
			"amount": 1100.0,
			"booking_rate": 106.50,
			"closing_rate": FX_RATES_30_NOV["EUR"],
		},
	]

	net_gain_loss = 0.0
	for row in items:
		diff = (row["closing_rate"] - row["booking_rate"]) * row["amount"]
		gain_loss = diff if row["side"] == "Receivable" else -diff
		row["unrealized_gain_loss"] = round(gain_loss, 2)
		net_gain_loss += row["unrealized_gain_loss"]

	return {
		"valuation_date": MONTH_END_DATE,
		"rates": FX_RATES_30_NOV,
		"items": items,
		"net_unrealized_gain_loss": round(net_gain_loss, 2),
	}


def compute_prepaid_insurance_split(annual_premium: float = 24000.00, months_total: int = 12) -> dict:
	"""Compute 1-month Nov 2026 insurance expense and 11-month Prepaid Insurance balance."""
	monthly = round(flt(annual_premium) / months_total, 2)
	prepaid = round(flt(annual_premium) - monthly, 2)
	return {
		"annual_premium": round(flt(annual_premium), 2),
		"november_expense": monthly,
		"prepaid_insurance_balance": prepaid,
	}

# Copyright (c) 2026, parasan and contributors
# For license information, please see license.txt

import re

import requests
import frappe
from frappe.utils import add_days, add_months, flt, get_first_day, get_last_day, getdate, today

COMPANY = "Parasan Machineries Private Limited"


def _resolve_month_start(month=None):
	if month and isinstance(month, str) and re.fullmatch(r"\d{4}-\d{2}", month.strip()):
		try:
			return get_first_day(getdate(f"{month.strip()}-01"))
		except Exception:
			pass

	cur_start = get_first_day(getdate(today()))
	cur_end = get_last_day(cur_start)
	has_current_sales = frappe.db.exists(
		"Sales Invoice",
		{
			"company": COMPANY,
			"docstatus": 1,
			"posting_date": ["between", [cur_start, cur_end]],
		},
	)
	if has_current_sales:
		return cur_start

	latest_posting_date = frappe.db.sql(
		"""
		SELECT MAX(posting_date)
		FROM `tabSales Invoice`
		WHERE docstatus = 1 AND company = %s
		""",
		(COMPANY,),
	)[0][0]
	if latest_posting_date:
		return get_first_day(getdate(latest_posting_date))
	return cur_start


@frappe.whitelist()
def get_dashboard_data(month=None):
	frappe.only_for(["Director", "System Manager"])
	cur = getdate(today())
	month_start = _resolve_month_start(month)
	month_end = get_last_day(month_start)

	# 1. Sales This Month (submitted Sales Invoices, base_net_total INR)
	sales_this_month = flt(
		frappe.db.sql(
			"""
			SELECT IFNULL(SUM(base_net_total), 0)
			FROM `tabSales Invoice`
			WHERE docstatus = 1 AND company = %s
				AND posting_date BETWEEN %s AND %s
			""",
			(COMPANY, month_start, month_end),
		)[0][0]
	)

	# 2. Receivables (Money to Collect)
	receivables = flt(
		frappe.db.sql(
			"""
			SELECT IFNULL(SUM(outstanding_amount), 0)
			FROM `tabSales Invoice`
			WHERE docstatus = 1 AND company = %s AND outstanding_amount > 0
			""",
			(COMPANY,),
		)[0][0]
	)

	# 3. Payables (Money to Pay)
	payables = flt(
		frappe.db.sql(
			"""
			SELECT IFNULL(SUM(outstanding_amount), 0)
			FROM `tabPurchase Invoice`
			WHERE docstatus = 1 AND company = %s AND outstanding_amount > 0
			""",
			(COMPANY,),
		)[0][0]
	)

	# 4. Bank Balance (all Bank accounts for company)
	bank_accounts = frappe.get_all(
		"Account",
		filters={"company": COMPANY, "account_type": "Bank", "is_group": 0},
		pluck="name",
	)
	bank_balance = 0.0
	if bank_accounts:
		bank_balance = flt(
			frappe.db.sql(
				"""
				SELECT IFNULL(SUM(debit - credit), 0)
				FROM `tabGL Entry`
				WHERE company = %s AND is_cancelled = 0 AND account IN %s
				""",
				(COMPANY, tuple(bank_accounts)),
			)[0][0]
		)

	# 5. Stock Value
	stock_value = flt(
		frappe.db.sql(
			"""
			SELECT IFNULL(SUM(b.stock_value), 0)
			FROM `tabBin` b
			INNER JOIN `tabWarehouse` w ON w.name = b.warehouse
			WHERE w.company = %s
			""",
			(COMPANY,),
		)[0][0]
	)

	# 6. Items Below Min Stock
	below_min_stock = frappe.db.sql(
		"""
		SELECT COUNT(DISTINCT i.name)
		FROM `tabItem` i
		LEFT JOIN (
			SELECT item_code, SUM(actual_qty) AS total_qty
			FROM `tabBin`
			GROUP BY item_code
		) b ON b.item_code = i.name
		LEFT JOIN `tabItem Reorder` ir ON ir.parent = i.name
		WHERE i.disabled = 0 AND i.is_stock_item = 1
			AND (
				(IFNULL(i.safety_stock, 0) > 0 AND IFNULL(b.total_qty, 0) < i.safety_stock)
				OR (IFNULL(ir.warehouse_reorder_level, 0) > 0 AND IFNULL(b.total_qty, 0) < ir.warehouse_reorder_level)
			)
		"""
	)[0][0]

	# 7. Orders Pending Dispatch
	orders_pending_dispatch = frappe.db.count(
		"Sales Order",
		{
			"company": COMPANY,
			"docstatus": 1,
			"status": ["in", ["To Deliver and Bill", "To Deliver"]],
		},
	)

	# 8. Service Visits This Month
	service_visits_this_month = frappe.db.count(
		"Machine Service Visit",
		{"visit_date": ["between", [month_start, month_end]]},
	)

	# 9. Pending Director Approvals (PO > 1L & Quotation > 5% discount)
	pending_po_approvals = frappe.db.count(
		"Purchase Order",
		{
			"company": COMPANY,
			"docstatus": 0,
			"workflow_state": "Pending Director Approval",
		},
	)
	pending_quote_approvals = frappe.db.count(
		"Quotation",
		{
			"company": COMPANY,
			"docstatus": 0,
			"workflow_state": "Pending Director Approval",
		},
	)

	# Monthly Sales Chart (last 6 months)
	monthly_labels = []
	monthly_values = []
	for offset in range(5, -1, -1):
		m_date = add_months(month_start, -offset)
		m_start = get_first_day(m_date)
		m_end = get_last_day(m_date)
		val = flt(
			frappe.db.sql(
				"""
				SELECT IFNULL(SUM(base_net_total), 0)
				FROM `tabSales Invoice`
				WHERE docstatus = 1 AND company = %s
					AND posting_date BETWEEN %s AND %s
				""",
				(COMPANY, m_start, m_end),
			)[0][0]
		)
		monthly_labels.append(m_start.strftime("%b %Y"))
		monthly_values.append(val)

	# 30-Day USD & EUR Rate Chart from Frankfurter API
	fx_data = _fetch_frankfurter_rates(cur)

	return {
		"selected_month": month_start.strftime("%Y-%m"),
		"selected_month_label": month_start.strftime("%b %Y"),
		"kpis": {
			"sales_this_month": sales_this_month,
			"receivables": receivables,
			"payables": payables,
			"bank_balance": bank_balance,
			"stock_value": stock_value,
			"below_min_stock": int(below_min_stock or 0),
			"orders_pending_dispatch": int(orders_pending_dispatch or 0),
			"service_visits_this_month": int(service_visits_this_month or 0),
			"pending_po_approvals": int(pending_po_approvals or 0),
			"pending_quote_approvals": int(pending_quote_approvals or 0),
		},
		"monthly_sales": {
			"labels": monthly_labels,
			"values": monthly_values,
		},
		"fx_rates": fx_data,
	}


FRANKFURTER_CACHE_TTL_SEC = 6 * 60 * 60  # 6 hours


def _fetch_frankfurter_rates(cur_date):
	start_date = add_days(cur_date, -30)
	date_range = f"{start_date.isoformat()}..{cur_date.isoformat()}"
	cache = frappe.cache()
	cache_key = f"frankfurter_fx:USD_EUR_INR:{date_range}"

	cached = cache.get_value(cache_key)
	if isinstance(cached, dict) and cached.get("ok") is True and cached.get("labels"):
		return cached

	usd_url = f"https://api.frankfurter.dev/v1/{date_range}?from=USD&to=INR"
	eur_url = f"https://api.frankfurter.dev/v1/{date_range}?from=EUR&to=INR"

	try:
		usd_resp = requests.get(usd_url, timeout=6)
		usd_resp.raise_for_status()
		eur_resp = requests.get(eur_url, timeout=6)
		eur_resp.raise_for_status()

		usd_payload = usd_resp.json()
		eur_payload = eur_resp.json()
		usd_rates = usd_payload.get("rates") if isinstance(usd_payload, dict) else None
		eur_rates = eur_payload.get("rates") if isinstance(eur_payload, dict) else None
		if not isinstance(usd_rates, dict) or not isinstance(eur_rates, dict) or not (usd_rates or eur_rates):
			raise ValueError("Incomplete or malformed Frankfurter FX response")

		all_dates = sorted(set(usd_rates.keys()) | set(eur_rates.keys()))
		result = {
			"ok": True,
			"labels": all_dates,
			"usd": [flt((usd_rates.get(d) or {}).get("INR")) for d in all_dates],
			"eur": [flt((eur_rates.get(d) or {}).get("INR")) for d in all_dates],
		}
		cache.set_value(cache_key, result, expires_in_sec=FRANKFURTER_CACHE_TTL_SEC)
		return result
	except Exception as exc:
		frappe.log_error(title="Frankfurter FX API Error", message=str(exc))
		return {"ok": False, "error": str(exc), "labels": [], "usd": [], "eur": []}

# Copyright (c) 2026, parasan and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt

MACHINE_ITEMS = ("FG-MIX-100", "FG-CNV-030")


def execute(filters=None):
	filters = filters or {}
	columns = get_columns()
	data = get_data(filters)
	return columns, data


def get_columns():
	return [
		{
			"fieldname": "serial_no",
			"label": _("Serial No"),
			"fieldtype": "Link",
			"options": "Serial No",
			"width": 120,
		},
		{
			"fieldname": "machine",
			"label": _("Machine"),
			"fieldtype": "Data",
			"width": 210,
		},
		{
			"fieldname": "customer",
			"label": _("Customer"),
			"fieldtype": "Link",
			"options": "Customer",
			"width": 180,
		},
		{
			"fieldname": "sales_invoice",
			"label": _("Sales Invoice"),
			"fieldtype": "Link",
			"options": "Sales Invoice",
			"width": 140,
		},
		{
			"fieldname": "posting_date",
			"label": _("Date"),
			"fieldtype": "Date",
			"width": 100,
		},
		{
			"fieldname": "selling_price",
			"label": _("Selling Price (INR excl. GST)"),
			"fieldtype": "Currency",
			"width": 170,
		},
		{
			"fieldname": "actual_cost",
			"label": _("Actual Cost"),
			"fieldtype": "Currency",
			"width": 130,
		},
		{
			"fieldname": "profit",
			"label": _("Profit"),
			"fieldtype": "Currency",
			"width": 130,
		},
		{
			"fieldname": "profit_pct",
			"label": _("Profit %"),
			"fieldtype": "Percent",
			"width": 100,
		},
	]


def _parse_serial_text(serial_text):
	if not serial_text:
		return []
	return [s.strip() for s in serial_text.replace(",", "\n").splitlines() if s.strip()]


def _extract_serials(row):
	serials = _parse_serial_text(row.serial_no)
	if not serials and row.serial_and_batch_bundle:
		serials = frappe.get_all(
			"Serial and Batch Entry",
			filters={"parent": row.serial_and_batch_bundle},
			pluck="serial_no",
		)
	if not serials and row.dn_detail:
		dn_item = frappe.db.get_value(
			"Delivery Note Item",
			row.dn_detail,
			["serial_no", "serial_and_batch_bundle"],
			as_dict=True,
		)
		if dn_item:
			serials = _parse_serial_text(dn_item.serial_no)
			if not serials and dn_item.serial_and_batch_bundle:
				serials = frappe.get_all(
					"Serial and Batch Entry",
					filters={"parent": dn_item.serial_and_batch_bundle},
					pluck="serial_no",
				)
	return [s for s in serials if s]


def _get_serial_actual_cost(serial_no, sales_invoice, delivery_note):
	# 1. Outgoing SLE on Sales Invoice or Delivery Note
	vouchers = [v for v in (sales_invoice, delivery_note) if v]
	if vouchers:
		sle = frappe.db.sql(
			"""
			SELECT sle.stock_value_difference, sle.actual_qty
			FROM `tabStock Ledger Entry` sle
			INNER JOIN `tabSerial and Batch Entry` sbe
				ON sbe.parent = sle.serial_and_batch_bundle
			WHERE sle.is_cancelled = 0
				AND sle.actual_qty < 0
				AND sle.voucher_no IN %(vouchers)s
				AND sbe.serial_no = %(sn)s
			ORDER BY sle.posting_datetime DESC
			LIMIT 1
			""",
			{"vouchers": vouchers, "sn": serial_no},
			as_dict=True,
		)
		if sle and abs(flt(sle[0].actual_qty)) > 0:
			return abs(flt(sle[0].stock_value_difference)) / abs(flt(sle[0].actual_qty))

	# 2. Fallback: incoming SLE (Work Order Manufacture / Stock Reconciliation)
	in_sle = frappe.db.sql(
		"""
		SELECT sle.incoming_rate, sle.valuation_rate
		FROM `tabStock Ledger Entry` sle
		INNER JOIN `tabSerial and Batch Entry` sbe
			ON sbe.parent = sle.serial_and_batch_bundle
		WHERE sle.is_cancelled = 0
			AND sle.actual_qty > 0
			AND sbe.serial_no = %(sn)s
		ORDER BY sle.posting_datetime DESC
		LIMIT 1
		""",
		{"sn": serial_no},
		as_dict=True,
	)
	if in_sle:
		return flt(in_sle[0].incoming_rate) or flt(in_sle[0].valuation_rate)

	# 3. Fallback: Serial No purchase_rate
	return flt(frappe.db.get_value("Serial No", serial_no, "purchase_rate"))


def get_data(filters):
	conditions = ["si.docstatus = 1", "si.is_return = 0"]
	params = {"machine_items": list(MACHINE_ITEMS)}

	if filters.get("item_code"):
		if filters["item_code"] not in MACHINE_ITEMS:
			return []
		conditions.append("sii.item_code = %(item_code)s")
		params["item_code"] = filters["item_code"]
	else:
		conditions.append("sii.item_code IN %(machine_items)s")

	if filters.get("from_date"):
		conditions.append("si.posting_date >= %(from_date)s")
		params["from_date"] = filters["from_date"]
	if filters.get("to_date"):
		conditions.append("si.posting_date <= %(to_date)s")
		params["to_date"] = filters["to_date"]
	if filters.get("customer"):
		conditions.append("si.customer = %(customer)s")
		params["customer"] = filters["customer"]

	rows = frappe.db.sql(
		f"""
		SELECT
			si.name AS sales_invoice,
			si.posting_date,
			si.customer,
			sii.item_code,
			sii.item_name,
			sii.qty,
			sii.base_net_amount,
			sii.serial_no,
			sii.serial_and_batch_bundle,
			sii.delivery_note,
			sii.dn_detail
		FROM `tabSales Invoice Item` sii
		INNER JOIN `tabSales Invoice` si ON si.name = sii.parent
		WHERE {" AND ".join(conditions)}
		ORDER BY si.posting_date ASC, si.name ASC, sii.idx ASC
		""",
		params,
		as_dict=True,
	)

	data = []
	total_selling = 0.0
	total_cost = 0.0

	for r in rows:
		qty = flt(r.qty) or 1.0
		unit_selling = flt(r.base_net_amount) / qty
		serials = _extract_serials(r) or ["-"]
		for sn in serials:
			cost = _get_serial_actual_cost(sn, r.sales_invoice, r.delivery_note) if sn != "-" else 0.0
			profit = unit_selling - cost
			profit_pct = (profit / unit_selling * 100.0) if unit_selling else 0.0
			total_selling += unit_selling
			total_cost += cost
			data.append(
				{
					"serial_no": sn if sn != "-" else None,
					"machine": f"{r.item_code} - {r.item_name}",
					"customer": r.customer,
					"sales_invoice": r.sales_invoice,
					"posting_date": r.posting_date,
					"selling_price": unit_selling,
					"actual_cost": cost,
					"profit": profit,
					"profit_pct": profit_pct,
				}
			)

	if data:
		total_profit = total_selling - total_cost
		total_pct = (total_profit / total_selling * 100.0) if total_selling else 0.0
		data.append(
			{
				"serial_no": None,
				"machine": _("Total"),
				"customer": None,
				"sales_invoice": None,
				"posting_date": None,
				"selling_price": total_selling,
				"actual_cost": total_cost,
				"profit": total_profit,
				"profit_pct": total_pct,
				"is_total_row": 1,
			}
		)

	return data

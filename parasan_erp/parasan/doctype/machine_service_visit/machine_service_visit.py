# Copyright (c) 2026, parasan and contributors
# For license information, please see license.txt

import re

import requests
import frappe
from frappe import _
from frappe.model.document import Document
from frappe.query_builder import Order
from frappe.utils import add_months, flt, getdate

COMPANY = "Parasan Machineries Private Limited"
MACHINE_ITEMS = ("FG-MIX-100", "FG-CNV-030")
SERVICE_CHARGE_ITEM = "SVC-CHARGE"
SERVICE_CHARGE_RATE = 1500.0
LEGACY_SERIAL_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9\-_/]*$")


class MachineServiceVisit(Document):
	def validate(self):
		self.validate_visited_transition()
		self.sync_serial_details()
		self.validate_dates()
		self.compute_warranty_status()
		self.compute_parts_amounts()

	def validate_visited_transition(self):
		if self.is_new() or not self.has_value_changed("workflow_state"):
			return
		if self.workflow_state != "Visited" or frappe.session.user == "Administrator":
			return
		roles = set(frappe.get_roles())
		if roles & {"Director", "Accounts Manager"}:
			return
		visited_user = (
			frappe.db.get_value("Employee", self.visited_by, "user_id") if self.visited_by else None
		)
		if visited_user and visited_user == frappe.session.user:
			return
		frappe.throw(_("Only the assigned technician (Visited By), Director, or Accounts Manager can mark this visit as Visited."))

	def before_submit(self):
		if not self.work_done or not self.work_done.strip():
			frappe.throw(_("Work Done is required before closing a Machine Service Visit."))

		if frappe.session.user != "Administrator":
			roles = set(frappe.get_roles())
			if not (roles & {"Director", "Accounts Manager"}):
				frappe.throw(_("Only Director or Accounts Manager can close a Machine Service Visit."))

	def on_submit(self):
		if self.parts_used and not self.stock_entry:
			se_name = self._create_material_issue()
			self.db_set("stock_entry", se_name, update_modified=False)

		if self.warranty_status == "Out of Warranty" and not self.sales_invoice:
			si_name = self._create_draft_sales_invoice()
			self.db_set("sales_invoice", si_name, update_modified=False)

	def get_effective_serial_no(self):
		return (self.legacy_serial_no if self.is_legacy_serial else self.serial_no) or ""

	def sync_serial_details(self):
		if self.is_legacy_serial:
			self.serial_no = None
			self.legacy_serial_no = (self.legacy_serial_no or "").strip()
			if not self.legacy_serial_no:
				frappe.throw(_("Legacy Serial No is required when Legacy Serial is checked."))
			if not LEGACY_SERIAL_RE.match(self.legacy_serial_no):
				frappe.throw(
					_(
						"Invalid Legacy Serial No '{0}'. Use alphanumeric characters, hyphens, underscores, or slashes."
					).format(self.legacy_serial_no)
				)
			if frappe.db.exists("Serial No", self.legacy_serial_no):
				frappe.throw(
					_(
						"Serial No {0} already exists in ERPNext Serial No. Uncheck 'Legacy Serial (Pre-ERPNext)' and select it from Serial No."
					).format(self.legacy_serial_no)
				)
			if not self.sale_date:
				frappe.throw(_("Sale Date is required for legacy serial numbers."))
			if self.item_code and self.item_code not in MACHINE_ITEMS:
				frappe.throw(
					_(
						"Item {0} is not eligible for Machine Service Visit. Only machine items ({1}) are allowed."
					).format(self.item_code, ", ".join(MACHINE_ITEMS))
				)
			return

		self.legacy_serial_no = None
		self.serial_no = (self.serial_no or "").strip()
		if not self.serial_no:
			frappe.throw(_("Serial No is required."))

		sn = frappe.db.get_value(
			"Serial No",
			self.serial_no,
			["item_code", "item_name", "customer", "status"],
			as_dict=True,
		)
		if not sn:
			frappe.throw(
				_(
					"Serial No {0} does not exist. If this is a pre-ERPNext machine, check 'Legacy Serial (Pre-ERPNext)'."
				).format(self.serial_no)
			)

		if sn.item_code not in MACHINE_ITEMS:
			frappe.throw(
				_(
					"Serial No {0} belongs to item {1}. Only machine items ({2}) are eligible for Machine Service Visit."
				).format(self.serial_no, sn.item_code, ", ".join(MACHINE_ITEMS))
			)
		self.item_code = sn.item_code
		self.item_name = sn.item_name
		if not self.customer and sn.customer:
			self.customer = sn.customer

		sale_date = get_serial_sale_date(self.serial_no)
		if not sale_date or sn.status != "Delivered":
			frappe.throw(
				_(
					"Serial No {0} has not been sold via a Delivery Note or Sales Invoice."
				).format(self.serial_no)
			)
		self.sale_date = sale_date

	def validate_dates(self):
		if self.sale_date and self.visit_date and getdate(self.sale_date) > getdate(self.visit_date):
			frappe.throw(
				_("Sale Date ({0}) cannot be after Visit Date ({1}).").format(
					self.sale_date, self.visit_date
				)
			)

	def compute_warranty_status(self):
		if self.sale_date and self.visit_date:
			warranty_end = add_months(getdate(self.sale_date), 12)
			self.warranty_status = (
				"In Warranty" if getdate(self.visit_date) <= warranty_end else "Out of Warranty"
			)
		else:
			self.warranty_status = ""

	def compute_parts_amounts(self):
		for row in self.parts_used or []:
			if not flt(row.rate) and row.item_code:
				row.rate = get_item_selling_rate(row.item_code)
			row.amount = flt(row.qty) * flt(row.rate)

	def _resolve_source_warehouse(self, item_code):
		default_wh = frappe.db.get_value(
			"Item Default",
			{"parent": item_code, "company": COMPANY},
			"default_warehouse",
		)
		if default_wh and frappe.db.exists("Warehouse", default_wh):
			return default_wh

		bin_wh = frappe.db.get_value(
			"Bin",
			{"item_code": item_code, "actual_qty": [">", 0]},
			"warehouse",
			order_by="actual_qty desc",
		)
		if bin_wh:
			return bin_wh

		for candidate in ("Stores - PMPL", "Finished Goods - PMPL"):
			if frappe.db.exists("Warehouse", candidate):
				return candidate
		return frappe.db.get_value("Warehouse", {"company": COMPANY, "is_group": 0}, "name")

	def _create_material_issue(self):
		se = frappe.new_doc("Stock Entry")
		se.stock_entry_type = "Material Issue"
		se.company = COMPANY
		se.set_posting_time = 1
		se.posting_date = self.visit_date
		se.remarks = f"Material Issue for Machine Service Visit {self.name}"

		for row in self.parts_used:
			se.append(
				"items",
				{
					"item_code": row.item_code,
					"qty": flt(row.qty),
					"s_warehouse": self._resolve_source_warehouse(row.item_code),
				},
			)

		se.insert(ignore_permissions=True)
		se.submit()
		return se.name

	def _ensure_service_charge_item(self):
		if frappe.db.exists("Item", SERVICE_CHARGE_ITEM):
			return SERVICE_CHARGE_ITEM

		item_group = (
			frappe.db.get_value("Item Group", {"name": "Services"}, "name")
			or frappe.db.get_value("Item Group", {"is_group": 0}, "name")
			or "All Item Groups"
		)
		uom = frappe.db.get_value("UOM", "Nos", "name") or frappe.db.get_value("UOM", {}, "name")
		doc = frappe.get_doc(
			{
				"doctype": "Item",
				"item_code": SERVICE_CHARGE_ITEM,
				"item_name": "Service Charge",
				"item_group": item_group,
				"stock_uom": uom,
				"is_stock_item": 0,
				"gst_hsn_code": "998719" if frappe.db.exists("GST HSN Code", "998719") else None,
			}
		)
		doc.insert(ignore_permissions=True)
		return doc.name

	def _create_draft_sales_invoice(self):
		si = frappe.new_doc("Sales Invoice")
		si.company = COMPANY
		si.customer = self.customer
		si.set_posting_time = 1
		si.posting_date = self.visit_date
		si.due_date = self.visit_date
		# Parts stock is already deducted by _create_material_issue() on Machine Service Visit submit;
		# keep update_stock = 0 so submitting this Draft Sales Invoice does not deduct stock twice.
		si.update_stock = 0
		si.remarks = f"Out-of-Warranty Service Billing for {self.name} (Serial: {self.get_effective_serial_no()})"

		for row in self.parts_used:
			rate = get_item_selling_rate(row.item_code) or flt(row.rate)
			si.append(
				"items",
				{
					"item_code": row.item_code,
					"qty": flt(row.qty),
					"rate": rate,
				},
			)

		svc_item = self._ensure_service_charge_item()
		svc_rate = get_item_selling_rate(svc_item) or SERVICE_CHARGE_RATE
		si.append(
			"items",
			{
				"item_code": svc_item,
				"item_name": "Service Charge",
				"qty": 1,
				"rate": svc_rate,
			},
		)

		# Let ERPNext + India Compliance determine customer_address, place_of_supply,
		# gst_category, taxes_and_charges, and GST tax rows via set_missing_values() and validate().
		si.set_missing_values()
		si.calculate_taxes_and_totals()
		si.insert(ignore_permissions=True)
		return si.name


@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_sold_machine_serial_nos(doctype, txt, searchfield, start, page_len, filters):
	"""Return only machine Serial Nos that were sold via Delivery Note or Sales Invoice."""
	search_txt = f"%{txt or ''}%"
	return frappe.db.sql(
		"""
		SELECT DISTINCT
			sn.name,
			sn.item_code,
			sn.item_name,
			sn.customer
		FROM `tabSerial No` sn
		INNER JOIN `tabSerial and Batch Entry` sbe
			ON sbe.serial_no = sn.name
		INNER JOIN `tabStock Ledger Entry` sle
			ON sle.serial_and_batch_bundle = sbe.parent
		WHERE sn.item_code IN %(machine_items)s
			AND sn.status = 'Delivered'
			AND sle.is_cancelled = 0
			AND sle.actual_qty < 0
			AND sle.voucher_type IN ('Sales Invoice', 'Delivery Note')
			AND (
				sn.name LIKE %(txt)s
				OR sn.item_code LIKE %(txt)s
				OR IFNULL(sn.item_name, '') LIKE %(txt)s
				OR IFNULL(sn.customer, '') LIKE %(txt)s
			)
		ORDER BY sn.name ASC
		LIMIT %(page_len)s OFFSET %(start)s
		""",
		{
			"machine_items": MACHINE_ITEMS,
			"txt": search_txt,
			"page_len": int(page_len or 20),
			"start": int(start or 0),
		},
	)


@frappe.whitelist()
def get_serial_sale_date(serial_no: str):
	serial_no = (serial_no or "").strip()
	if not serial_no:
		return None

	sle = frappe.qb.DocType("Stock Ledger Entry")
	sbe = frappe.qb.DocType("Serial and Batch Entry")
	row = (
		frappe.qb.from_(sle)
		.inner_join(sbe)
		.on(sbe.parent == sle.serial_and_batch_bundle)
		.select(sle.posting_date)
		.where(
			(sbe.serial_no == serial_no)
			& (sle.is_cancelled == 0)
			& (sle.actual_qty < 0)
			& (sle.voucher_type.isin(["Sales Invoice", "Delivery Note"]))
		)
		.orderby(sle.posting_datetime, order=Order.desc)
		.limit(1)
	).run(as_dict=True)

	if row and row[0].posting_date:
		return str(row[0].posting_date)
	return None


PINCODE_API_TIMEOUT = 3
PINCODE_CACHE_TTL_SEC = 7 * 24 * 60 * 60  # 7 days


@frappe.whitelist()
def lookup_pincode(pincode: str):
	"""Look up Indian postal PIN code with Redis caching and a 3s external API timeout."""
	pincode = (pincode or "").strip()
	if not pincode.isdigit() or len(pincode) != 6:
		msg = f"Invalid PIN format: '{pincode}' (expected 6 digits)"
		frappe.log_error(title="Pincode Lookup Failed", message=msg)
		return {"ok": False, "district": "", "state": "", "status": msg}

	cache = frappe.cache()
	cache_key = f"pincode:{pincode}"
	cached = cache.get_value(cache_key)
	if isinstance(cached, dict) and cached.get("ok") is True:
		return {
			"ok": True,
			"district": cached.get("district") or "",
			"state": cached.get("state") or "",
			"status": cached.get("status") or "",
		}

	url = f"https://api.postalpincode.in/pincode/{pincode}"
	try:
		resp = requests.get(
			url,
			headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"},
			timeout=PINCODE_API_TIMEOUT,
		)
		resp.raise_for_status()
		data = resp.json()
		if isinstance(data, list) and data and data[0].get("Status") == "Success":
			post_offices = data[0].get("PostOffice") or []
			if post_offices:
				po = post_offices[0]
				district = po.get("District") or ""
				state = po.get("State") or ""
				result = {
					"ok": True,
					"district": district,
					"state": state,
					"status": f"Success: {district}, {state}",
				}
				cache.set_value(cache_key, result, expires_in_sec=PINCODE_CACHE_TTL_SEC)
				return result
		reason = (data[0].get("Message") if isinstance(data, list) and data else None) or "PIN not found"
		msg = f"API Error for PIN {pincode}: {reason}"
		frappe.log_error(title="Pincode Lookup Failed", message=msg)
		return {"ok": False, "district": "", "state": "", "status": msg}
	except requests.exceptions.Timeout as exc:
		msg = f"API Request Timed Out after {PINCODE_API_TIMEOUT}s for PIN {pincode}: {exc}"
		frappe.log_error(title="Pincode Lookup Failed", message=msg)
		return {"ok": False, "district": "", "state": "", "status": msg}
	except Exception as exc:
		msg = f"API Request Failed for PIN {pincode}: {exc}"
		frappe.log_error(title="Pincode Lookup Failed", message=msg)
		return {"ok": False, "district": "", "state": "", "status": msg}


@frappe.whitelist()
def get_item_selling_rate(item_code: str):
	from parasan_erp.utils.report_security import is_rate_restricted_user

	if is_rate_restricted_user():
		frappe.throw(_("You are not permitted to access selling rates."), frappe.PermissionError)
	if not item_code:
		return 0.0
	rate = frappe.db.get_value(
		"Item Price",
		{"item_code": item_code, "price_list": "Standard Selling", "selling": 1},
		"price_list_rate",
	)
	return flt(rate)

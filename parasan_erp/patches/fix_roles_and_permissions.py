"""Idempotent patch to align roles, field permlevels, and workflows with Parasan BRD."""

from __future__ import annotations

import frappe
from frappe.custom.doctype.property_setter.property_setter import make_property_setter
from frappe.permissions import setup_custom_perms

FINANCIAL_ORDER_FIELDS = (
	"additional_discount_percentage",
	"base_discount_amount",
	"base_grand_total",
	"base_in_words",
	"base_net_total",
	"base_rounded_total",
	"base_rounding_adjustment",
	"base_taxes_and_charges_added",
	"base_taxes_and_charges_deducted",
	"base_total",
	"base_total_taxes_and_charges",
	"discount_amount",
	"grand_total",
	"in_words",
	"net_total",
	"rounded_total",
	"rounding_adjustment",
	"taxes",
	"taxes_and_charges_added",
	"taxes_and_charges_deducted",
	"total",
	"total_taxes_and_charges",
)

FINANCIAL_ITEM_FIELDS = (
	"amount",
	"base_amount",
	"base_net_amount",
	"base_net_rate",
	"base_price_list_rate",
	"base_rate",
	"base_rate_with_margin",
	"billed_amt",
	"cess_amount",
	"cess_non_advol_amount",
	"cgst_amount",
	"discount_amount",
	"discount_percentage",
	"distributed_discount_amount",
	"igst_amount",
	"item_tax_amount",
	"margin_rate_or_amount",
	"margin_type",
	"net_amount",
	"net_rate",
	"price_list_rate",
	"rate",
	"rate_with_margin",
	"sgst_amount",
	"stock_uom_rate",
	"taxable_value",
)


def _ensure_custom_perms(doctype: str):
	if not frappe.db.exists("Custom DocPerm", {"parent": doctype}):
		setup_custom_perms(doctype)


def _upsert_custom_perm(doctype: str, role: str, permlevel: int, **perms):
	_ensure_custom_perms(doctype)
	name = frappe.db.get_value(
		"Custom DocPerm",
		{"parent": doctype, "role": role, "permlevel": permlevel},
		"name",
	)
	if name:
		doc = frappe.get_doc("Custom DocPerm", name)
		doc.update(perms)
		doc.save(ignore_permissions=True)
	else:
		doc = frappe.get_doc(
			{
				"doctype": "Custom DocPerm",
				"parent": doctype,
				"parenttype": "DocType",
				"parentfield": "permissions",
				"role": role,
				"permlevel": permlevel,
				**perms,
			}
		)
		doc.insert(ignore_permissions=True)


def _set_permlevel_1(doctype: str, fieldnames: tuple[str, ...]):
	meta = frappe.get_meta(doctype)
	valid_fields = {f.fieldname for f in meta.fields}
	for fn in fieldnames:
		if fn in valid_fields:
			make_property_setter(
				doctype,
				fn,
				"permlevel",
				"1",
				"Int",
				validate_fields_for_doctype=False,
			)


def _update_quotation_workflow():
	wf_name = "Quotation Approval"
	if not frappe.db.exists("Workflow", wf_name):
		return
	wf = frappe.get_doc("Workflow", wf_name)
	high_disc_expr = (
		'(doc.additional_discount_percentage or 0) > 5 '
		'or ((doc.total or doc.net_total or 0) > 0 and (doc.discount_amount or 0) > (doc.total or doc.net_total or 0) * 0.05) '
		'or ([i for i in doc.get("items", []) if (i.discount_percentage or 0) > 5 or ((i.price_list_rate or 0) > 0 and (i.rate or 0) < (i.price_list_rate or 0) * 0.95)]) != []'
	)
	low_disc_expr = f"not ({high_disc_expr})"
	changed = False
	for t in wf.transitions:
		if t.state == "Draft" and t.next_state == "Pending Director Approval":
			t.condition = high_disc_expr
			changed = True
		elif t.state == "Draft" and t.next_state == "Approved":
			t.condition = low_disc_expr
			changed = True
	if changed:
		wf.save(ignore_permissions=True)


def execute():
	# 1. Hide rates/valuations from Fathima (Parasan Stores / Stock User) on non-stock docs & masters
	_set_permlevel_1("Purchase Order", FINANCIAL_ORDER_FIELDS)
	_set_permlevel_1("Purchase Order Item", FINANCIAL_ITEM_FIELDS)
	for role in ("Purchase Manager", "Purchase User", "Accounts Manager", "Accounts User", "Director"):
		_upsert_custom_perm("Purchase Order", role, 1, read=1, write=1 if role.startswith("Purchase") or role == "Director" else 0, export=1)

	_set_permlevel_1("Sales Order", FINANCIAL_ORDER_FIELDS + ("amount_eligible_for_commission", "commission_rate", "total_commission"))
	_set_permlevel_1("Sales Order Item", FINANCIAL_ITEM_FIELDS)
	for role in ("Sales Manager", "Sales User", "Accounts Manager", "Accounts User", "Director"):
		_upsert_custom_perm("Sales Order", role, 1, read=1, write=1 if role.startswith("Sales") or role == "Director" else 0, export=1)

	_set_permlevel_1("Supplier Quotation", FINANCIAL_ORDER_FIELDS)
	_set_permlevel_1("Supplier Quotation Item", FINANCIAL_ITEM_FIELDS)
	for role in ("Purchase Manager", "Purchase User", "Accounts Manager", "Accounts User", "Director"):
		_upsert_custom_perm("Supplier Quotation", role, 1, read=1, write=1 if role.startswith("Purchase") or role == "Director" else 0, export=1)

	_set_permlevel_1("Bin", ("valuation_rate", "stock_value"))
	for role in ("Stock Manager", "Accounts Manager", "Accounts User", "Sales Manager", "Sales User", "Purchase Manager", "Purchase User", "Director"):
		_upsert_custom_perm("Bin", role, 1, read=1, export=1)

	_set_permlevel_1("Item", ("standard_rate", "valuation_rate", "last_purchase_rate"))
	for role in ("Item Manager", "Accounts Manager", "Accounts User", "Purchase Manager", "Purchase User", "Sales Manager", "Sales User", "Stock Manager", "Director"):
		_upsert_custom_perm("Item", role, 1, read=1, write=1 if role in ("Item Manager", "Director") else 0)

	_set_permlevel_1("Serial No", ("purchase_rate",))
	for role in ("Stock Manager", "Accounts Manager", "Accounts User", "Purchase Manager", "Purchase User", "Director"):
		_upsert_custom_perm("Serial No", role, 1, read=1, write=1 if role in ("Stock Manager", "Director") else 0)

	# Grant Batch read/create/write to Stock User & Parasan Stores
	for role in ("Stock User", "Parasan Stores"):
		_upsert_custom_perm("Batch", role, 0, read=1, write=1, create=1, print=1, report=1)

	# 2. Grant Material Request access to Manufacturing User (Murugan)
	_upsert_custom_perm(
		"Material Request",
		"Manufacturing User",
		0,
		read=1,
		write=1,
		create=1,
		submit=1,
		cancel=1,
		print=1,
		report=1,
	)

	# 3. Grant Landed Cost Voucher access to Accounts Manager (Divya)
	_upsert_custom_perm(
		"Landed Cost Voucher",
		"Accounts Manager",
		0,
		read=1,
		write=1,
		create=1,
		submit=1,
		cancel=1,
		delete=1,
		export=1,
		report=1,
	)

	# 4. Remove Account read access from Sales User (Karthik)
	_upsert_custom_perm("Account", "Sales User", 0, read=0, write=0, create=0, delete=0, print=0, export=0, report=0)

	# 5. Update Quotation Approval workflow to also check header-level discounts
	_update_quotation_workflow()

	frappe.clear_cache()

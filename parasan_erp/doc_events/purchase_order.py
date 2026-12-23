# Copyright (c) 2026, parasan and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt, fmt_money, nowdate

APPROVAL_THRESHOLD_INR = 100000
DIRECTOR_ROLE = "Director"


def _get_grand_total_in_inr(doc) -> float:
	"""Return the Purchase Order grand total normalized to INR."""
	company_currency = (
		frappe.get_cached_value("Company", doc.company, "default_currency")
		if doc.get("company")
		else "INR"
	) or "INR"
	transaction_currency = doc.get("currency") or company_currency

	if company_currency == "INR":
		if doc.get("base_grand_total") is not None and (
			flt(doc.base_grand_total) > 0 or flt(doc.grand_total) == 0
		):
			amount_inr = flt(doc.base_grand_total)
		else:
			amount_inr = flt(doc.grand_total) * flt(doc.get("conversion_rate") or 1)
	elif transaction_currency == "INR":
		amount_inr = flt(doc.grand_total)
	else:
		from erpnext.setup.utils import get_exchange_rate

		base_amount = (
			flt(doc.base_grand_total)
			if doc.get("base_grand_total") is not None
			else flt(doc.grand_total) * flt(doc.get("conversion_rate") or 1)
		)
		rate = get_exchange_rate(
			company_currency,
			"INR",
			doc.get("transaction_date") or nowdate(),
		)
		amount_inr = base_amount * flt(rate or 1)

	precision = doc.precision("base_grand_total") if hasattr(doc, "precision") else 2
	return flt(amount_inr, precision or 2)


def _get_active_po_workflow():
	"""Return the active Workflow document for Purchase Order, or None if inactive/missing."""
	workflow_name = frappe.db.get_value(
		"Workflow",
		{"document_type": "Purchase Order", "is_active": 1},
		"name",
	)
	if not workflow_name:
		return None
	return frappe.get_doc("Workflow", workflow_name)


def _has_director_workflow_history(doc, approved_state: str) -> bool:
	"""Check whether an authoritative Workflow comment records approval by a Director."""
	if not doc.get("name") or doc.is_new():
		return False

	comments = frappe.get_all(
		"Comment",
		filters={
			"reference_doctype": doc.doctype,
			"reference_name": doc.name,
			"comment_type": "Workflow",
			"content": approved_state,
		},
		fields=["owner"],
		order_by="creation desc",
	)
	for comment in comments:
		if DIRECTOR_ROLE in frappe.get_roles(comment.owner):
			return True
	return False


def _is_director_approved(doc, workflow) -> bool:
	"""Verify that a high-value Purchase Order genuinely received Director approval."""
	state_field = workflow.workflow_state_field or "workflow_state"
	current_state = doc.get(state_field)

	submitted_states = {s.state for s in workflow.states if str(s.doc_status) == "1"}
	if current_state not in submitted_states:
		return False

	prior_doc = getattr(doc, "_doc_before_save", None)
	previous_state = prior_doc.get(state_field) if prior_doc else None

	if previous_state and DIRECTOR_ROLE in frappe.get_roles(frappe.session.user):
		has_director_transition = any(
			t.state == previous_state
			and t.next_state == current_state
			and t.allowed == DIRECTOR_ROLE
			for t in workflow.transitions
		)
		if has_director_transition:
			return True

	return _has_director_workflow_history(doc, current_state)


def validate_director_approval_before_submit(doc, method=None):
	"""Block submission of Purchase Orders > ₹1,00,000 without verified Director approval."""
	amount_inr = _get_grand_total_in_inr(doc)
	if amount_inr <= APPROVAL_THRESHOLD_INR:
		return

	workflow = _get_active_po_workflow()
	if not workflow:
		frappe.throw(
			_(
				"Purchase Orders with grand total above ₹1,00,000 (current: {0}) cannot be submitted "
				"because the Purchase Order Approval workflow is missing or inactive."
			).format(fmt_money(amount_inr, currency="INR")),
			frappe.PermissionError,
		)

	if not _is_director_approved(doc, workflow):
		frappe.throw(
			_(
				"Purchase Orders with grand total above ₹1,00,000 (current: {0}) require Director "
				"approval via the Purchase Order Approval workflow before submission."
			).format(fmt_money(amount_inr, currency="INR")),
			frappe.PermissionError,
		)

"""Server-side report confidentiality filter for Parasan Stores / Stock User."""

from __future__ import annotations

import re

import frappe
from frappe.desk import query_report as core_query_report

AUTHORIZED_FINANCIAL_ROLES = frozenset(
	{
		"Administrator",
		"System Manager",
		"Director",
		"Accounts User",
		"Accounts Manager",
		"Sales User",
		"Sales Manager",
		"Purchase User",
		"Purchase Manager",
		"Stock Manager",
	}
)

RESTRICTED_STOCK_ROLES = frozenset({"Parasan Stores", "Stock User"})

SENSITIVE_FIELD_PATTERNS = (
	re.compile(
		r"(^|_)(rate|amount|amt|val|value|cost|price|total|margin|discount|tax|cgst|sgst|igst|cess|profit|commission|billed)(_|$)",
		re.IGNORECASE,
	),
)


def is_rate_restricted_user(user: str | None = None) -> bool:
	"""Return True if the user is a storekeeper/stock user without financial role authorization."""
	user = user or frappe.session.user
	if not user or user == "Administrator":
		return False

	roles = set(frappe.get_roles(user))
	if roles & AUTHORIZED_FINANCIAL_ROLES:
		return False
	return bool(roles & RESTRICTED_STOCK_ROLES)


def _is_sensitive_column(col: dict | str) -> bool:
	if isinstance(col, str):
		parts = col.split(":")
		label_or_name = parts[0].strip()
		fieldtype = parts[1].split("/")[0].strip() if len(parts) > 1 else ""
		if fieldtype == "Currency":
			return True
		return any(p.search(label_or_name) for p in SENSITIVE_FIELD_PATTERNS)

	if isinstance(col, dict):
		if col.get("fieldtype") == "Currency":
			return True
		fieldname = str(col.get("fieldname") or "")
		label = str(col.get("label") or "")
		return any(p.search(fieldname) or p.search(label) for p in SENSITIVE_FIELD_PATTERNS)

	return False


def _col_fieldname(col: dict | str) -> str:
	if isinstance(col, dict):
		return str(col.get("fieldname") or col.get("label") or "")
	return col.split(":")[0].strip()


def sanitize_report_payload(data: dict) -> dict:
	"""Remove sensitive financial columns and values from a query_report response."""
	if not isinstance(data, dict):
		return data

	columns = data.get("columns") or []
	keep_indices: list[int] = []
	removed_fieldnames: set[str] = set()

	for idx, col in enumerate(columns):
		if _is_sensitive_column(col):
			fn = _col_fieldname(col)
			if fn:
				removed_fieldnames.add(fn)
		else:
			keep_indices.append(idx)

	if not removed_fieldnames and len(keep_indices) == len(columns):
		return data

	data["columns"] = [columns[i] for i in keep_indices]

	result = data.get("result") or []
	sanitized_result = []
	for row in result:
		if isinstance(row, dict):
			sanitized_row = {
				k: v
				for k, v in row.items()
				if k not in removed_fieldnames and not any(p.search(str(k)) for p in SENSITIVE_FIELD_PATTERNS)
			}
			sanitized_result.append(sanitized_row)
		elif isinstance(row, (list, tuple)):
			sanitized_result.append([row[i] for i in keep_indices if i < len(row)])
		else:
			sanitized_result.append(row)
	data["result"] = sanitized_result

	if data.get("report_summary"):
		data["report_summary"] = [
			item
			for item in data["report_summary"]
			if not (
				isinstance(item, dict)
				and (
					item.get("datatype") == "Currency"
					or any(p.search(str(item.get("label") or "")) for p in SENSITIVE_FIELD_PATTERNS)
				)
			)
		]

	if isinstance(data.get("chart"), dict):
		data["chart"] = None

	return data


@frappe.whitelist()
@frappe.read_only()
def run_report(
	report_name: str,
	filters: str | dict | None = None,
	user: str | None = None,
	ignore_prepared_report: bool = False,
	custom_columns: str | list | None = None,
	is_tree: bool = False,
	parent_field: str | None = None,
	are_default_filters: bool = True,
	js_filters: str | list | None = None,
) -> dict:
	"""Whitelisted override for frappe.desk.query_report.run with rate-column redaction."""
	data = core_query_report.run(
		report_name=report_name,
		filters=filters,
		user=user,
		ignore_prepared_report=ignore_prepared_report,
		custom_columns=custom_columns,
		is_tree=is_tree,
		parent_field=parent_field,
		are_default_filters=are_default_filters,
		js_filters=js_filters,
	)
	if is_rate_restricted_user():
		return sanitize_report_payload(data)
	return data


@frappe.whitelist()
def export_report():
	"""Whitelisted override for frappe.desk.query_report.export_query with rate-column redaction."""
	if not is_rate_restricted_user():
		return core_query_report.export_query()

	orig_run = core_query_report.run

	def _sanitized_run(*args, **kwargs):
		return sanitize_report_payload(orig_run(*args, **kwargs))

	core_query_report.run = _sanitized_run
	try:
		return core_query_report.export_query()
	finally:
		core_query_report.run = orig_run

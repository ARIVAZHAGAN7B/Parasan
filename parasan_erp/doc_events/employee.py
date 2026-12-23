"""Document event hooks for Employee."""


def autoname_by_employee_number(doc, method=None):
	"""Use employee_number as the Employee primary ID (name) when provided."""
	
	employee_number = (doc.get("employee_number") or "").strip()
	if employee_number:
		doc.name = employee_number
		doc.employee = employee_number

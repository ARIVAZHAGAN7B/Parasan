// Copyright (c) 2026, parasan and contributors
// For license information, please see license.txt

frappe.query_reports["Reverse Charge Register"] = {
	filters: [
		{
			fieldname: "from_date",
			label: __("From Date"),
			fieldtype: "Date",
		},
		{
			fieldname: "to_date",
			label: __("To Date"),
			fieldtype: "Date",
		},
	],
};

// Copyright (c) 2026, parasan and contributors
// For license information, please see license.txt

frappe.query_reports["Machine Profit"] = {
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
		{
			fieldname: "customer",
			label: __("Customer"),
			fieldtype: "Link",
			options: "Customer",
		},
		{
			fieldname: "item_code",
			label: __("Machine"),
			fieldtype: "Link",
			options: "Item",
			get_query() {
				return {
					filters: {
						name: ["in", ["FG-MIX-100", "FG-CNV-030"]]
					}
				};
			},
		},
	],
};

// Copyright (c) 2026, parasan and contributors
// For license information, please see license.txt

function has_high_discount(doc) {
	if (flt(doc.additional_discount_percentage) > 5) {
		return true;
	}
	const total = flt(doc.total) || flt(doc.net_total);
	if (total > 0 && flt(doc.discount_amount) > total * 0.05) {
		return true;
	}
	return (doc.items || []).some((row) => {
		const disc = flt(row.discount_percentage);
		const plr = flt(row.price_list_rate);
		const rate = flt(row.rate);
		return disc > 5 || (plr > 0 && rate < plr * 0.95);
	});
}

function is_print_blocked(frm) {
	if (!frm.doc || frm.is_new()) return false;
	const is_director = frappe.user.has_role("Director") || frappe.user.has_role("System Manager");
	if (is_director) return false;
	const approved = frm.doc.workflow_state === "Approved" || frm.doc.docstatus === 1;
	return has_high_discount(frm.doc) && !approved;
}

frappe.ui.form.on("Quotation", {
	onload(frm) {
		if (frm._parasan_print_wrapped) return;
		frm._parasan_print_wrapped = true;
		const orig_print = frm.print_doc.bind(frm);
		frm.print_doc = function () {
			if (is_print_blocked(frm)) {
				frappe.msgprint({
					title: __("Approval Required"),
					indicator: "red",
					message: __("Quotations with >5% discount require Director approval before printing or downloading PDF."),
				});
				return;
			}
			return orig_print();
		};
	},

	refresh(frm) {
		if (is_print_blocked(frm)) {
			frm.page.wrapper.find(".print-preview-btn, [data-original-title='Print'], [title='Print']").hide();
			frm.dashboard.set_headline_alert(
				__("Print/PDF disabled: >5% discount requires Director Approval."),
				"orange"
			);
		}
	},
});

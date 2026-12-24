// Copyright (c) 2026, parasan and contributors
// For license information, please see license.txt

frappe.ui.form.on("Machine Service Visit", {
	setup(frm) {
		frm.set_query("serial_no", () => {
			return {
				query: "parasan_erp.parasan.doctype.machine_service_visit.machine_service_visit.get_sold_machine_serial_nos"
			};
		});
	},

	refresh(frm) {
		frm.trigger("toggle_serial_fields");
	},

	is_legacy_serial(frm) {
		if (frm.doc.is_legacy_serial) {
			if (frm.doc.serial_no) {
				frm.set_value("serial_no", null);
				frm.set_value("item_code", "");
				frm.set_value("item_name", "");
			}
			frm.set_df_property("sale_date", "read_only", 0);
		} else {
			if (frm.doc.legacy_serial_no) {
				frm.set_value("legacy_serial_no", "");
			}
			frm.trigger("toggle_serial_fields");
		}
	},

	toggle_serial_fields(frm) {
		if (frm.doc.is_legacy_serial) {
			frm.set_df_property("sale_date", "read_only", 0);
			return;
		}
		if (!frm.doc.serial_no) {
			frm.set_df_property("sale_date", "read_only", 1);
			return;
		}
		frappe.call({
			method: "parasan_erp.parasan.doctype.machine_service_visit.machine_service_visit.get_serial_sale_date",
			args: { serial_no: frm.doc.serial_no },
			callback(r) {
				frm.set_df_property("sale_date", "read_only", r.message ? 1 : 0);
			}
		});
	},

	serial_no(frm) {
		if (!frm.doc.serial_no) {
			frm.set_value("sale_date", null);
			frm.set_value("warranty_status", "");
			frm.set_df_property("sale_date", "read_only", frm.doc.is_legacy_serial ? 0 : 1);
			return;
		}
		frappe.call({
			method: "parasan_erp.parasan.doctype.machine_service_visit.machine_service_visit.get_serial_sale_date",
			args: { serial_no: frm.doc.serial_no },
			callback(r) {
				if (r.message) {
					frm.set_value("sale_date", r.message);
					frm.set_df_property("sale_date", "read_only", 1);
				} else {
					frm.set_df_property("sale_date", "read_only", 0);
				}
			}
		});
	},

	sale_date(frm) {
		frm.trigger("compute_warranty");
	},

	visit_date(frm) {
		frm.trigger("compute_warranty");
	},

	compute_warranty(frm) {
		if (frm.doc.sale_date && frm.doc.visit_date) {
			const warranty_end = frappe.datetime.add_months(frm.doc.sale_date, 12);
			const status = frm.doc.visit_date <= warranty_end ? "In Warranty" : "Out of Warranty";
			frm.set_value("warranty_status", status);
		} else {
			frm.set_value("warranty_status", "");
		}
	},

	pincode(frm) {
		if (!frm.doc.pincode) return;
		frappe.call({
			method: "parasan_erp.parasan.doctype.machine_service_visit.machine_service_visit.lookup_pincode",
			args: { pincode: frm.doc.pincode },
			callback(r) {
				if (r.message) {
					frm.set_value("pincode_lookup_status", r.message.status);
					if (r.message.ok) {
						frm.set_value("district", r.message.district);
						frm.set_value("state", r.message.state);
					} else {
						frappe.show_alert({
							message: __("Pincode lookup failed: {0}. Please enter District and State manually.", [r.message.status]),
							indicator: "orange"
						});
					}
				}
			}
		});
	}
});

frappe.ui.form.on("Machine Service Visit Part", {
	item_code(frm, cdt, cdn) {
		const row = locals[cdt][cdn];
		if (!row.item_code) return;
		frappe.call({
			method: "parasan_erp.parasan.doctype.machine_service_visit.machine_service_visit.get_item_selling_rate",
			args: { item_code: row.item_code },
			callback(r) {
				const rate = flt(r.message);
				frappe.model.set_value(cdt, cdn, "rate", rate);
				frappe.model.set_value(cdt, cdn, "amount", flt(row.qty) * rate);
			}
		});
	},
	qty(frm, cdt, cdn) {
		const row = locals[cdt][cdn];
		frappe.model.set_value(cdt, cdn, "amount", flt(row.qty) * flt(row.rate));
	},
	rate(frm, cdt, cdn) {
		const row = locals[cdt][cdn];
		frappe.model.set_value(cdt, cdn, "amount", flt(row.qty) * flt(row.rate));
	}
});

// Copyright (c) 2026, parasan and contributors
// For license information, please see license.txt

frappe.pages["parasan-dashboard"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Parasan Home"),
		single_column: true,
	});

	page._selected_month = null;
	page.set_primary_action(__("Refresh"), () => load_parasan_home(page), "refresh");
	load_parasan_home(page);
};

function load_parasan_home(page) {
	const $main = $(page.main);
	$main.html(`<div class="p-4 text-muted">${__("Loading Parasan Home...")}</div>`);

	frappe.call({
		method: "parasan_erp.parasan.page.parasan_dashboard.parasan_dashboard.get_dashboard_data",
		args: page._selected_month ? { month: page._selected_month } : {},
		callback(r) {
			if (!r.message) return;
			render_parasan_home(page, $main, r.message);
		},
	});
}

function render_parasan_home(page, $main, data) {
	const k = data.kpis || {};
	if (data.selected_month) {
		page._selected_month = data.selected_month;
	}
	const month_val = data.selected_month || page._selected_month || "";
	const month_label = frappe.utils.escape_html(data.selected_month_label || month_val);
	const fmt_inr = (v) => format_currency(flt(v), "INR");

	const kpi_cards = [
		{ label: __("Sales ({0})", [month_label]), value: fmt_inr(k.sales_this_month), color: "#2563eb" },
		{ label: __("Receivables (Money to Collect)"), value: fmt_inr(k.receivables), color: "#16a34a" },
		{ label: __("Payables (Money to Pay)"), value: fmt_inr(k.payables), color: "#dc2626" },
		{ label: __("Bank Balance"), value: fmt_inr(k.bank_balance), color: "#0d9488" },
		{ label: __("Stock Value"), value: fmt_inr(k.stock_value), color: "#7c3aed" },
		{ label: __("Items Below Min Stock"), value: k.below_min_stock, color: "#ea580c" },
		{ label: __("Orders Pending Dispatch"), value: k.orders_pending_dispatch, color: "#ca8a04" },
		{ label: __("Service Visits ({0})", [month_label]), value: k.service_visits_this_month, color: "#4f46e5" },
		{
			label: __("POs Pending Approval (>₹1L)"),
			value: k.pending_po_approvals || 0,
			color: "#dc2626",
			doctype: "Purchase Order",
		},
		{
			label: __("Quotes Pending Approval (>5%)"),
			value: k.pending_quote_approvals || 0,
			color: "#d97706",
			doctype: "Quotation",
		},
	];

	const html = `
		<div class="parasan-home-wrap">
			<div class="parasan-toolbar mb-4" style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;">
				<div class="parasan-shortcuts">
					<button class="btn btn-default btn-sm mr-2" data-route="query-report/Machine Profit">
						${__("Machine Profit")}
					</button>
					<button class="btn btn-default btn-sm mr-2" data-route="query-report/Reverse Charge Register">
						${__("Reverse Charge Register")}
					</button>
					<button class="btn btn-default btn-sm mr-2" data-route="List/Machine Service Visit">
						${__("Machine Service Visit")}
					</button>
					<button class="btn btn-default btn-sm mr-2" data-pending-doctype="Purchase Order">
						${__("PO Approvals")} <span class="badge badge-pill ${k.pending_po_approvals ? "badge-danger" : "badge-secondary"}">${k.pending_po_approvals || 0}</span>
					</button>
					<button class="btn btn-default btn-sm" data-pending-doctype="Quotation">
						${__("Quote Approvals")} <span class="badge badge-pill ${k.pending_quote_approvals ? "badge-warning" : "badge-secondary"}">${k.pending_quote_approvals || 0}</span>
					</button>
				</div>
				<div class="parasan-month-filter" style="display:flex;align-items:center;gap:8px;">
					<label for="parasan-month-input" class="text-muted mb-0" style="font-size:12px;">${__("Month")}</label>
					<input id="parasan-month-input" type="month" class="form-control input-sm" style="width:160px;" value="${frappe.utils.escape_html(month_val)}" />
				</div>
			</div>

			<div class="parasan-kpi-grid mb-4">
				${kpi_cards
					.map(
						(c) => `
					<div class="parasan-kpi-card" style="border-top: 3px solid ${c.color};${c.doctype ? " cursor:pointer;" : ""}" ${c.doctype ? `data-pending-doctype="${c.doctype}"` : ""}>
						<div class="parasan-kpi-label">${c.label}</div>
						<div class="parasan-kpi-value">${c.value}</div>
					</div>
				`
					)
					.join("")}
			</div>

			<div class="parasan-charts-grid">
				<div class="parasan-chart-card">
					<h5>${__("Monthly Sales (INR)")}</h5>
					<div id="parasan-monthly-sales-chart"></div>
				</div>
				<div class="parasan-chart-card">
					<h5>${__("30-Day USD → INR")}</h5>
					<div id="parasan-fx-usd-meta" class="text-muted mb-2" style="font-size:12px;"></div>
					<div id="parasan-fx-usd-chart"></div>
				</div>
				<div class="parasan-chart-card">
					<h5>${__("30-Day EUR → INR")}</h5>
					<div id="parasan-fx-eur-meta" class="text-muted mb-2" style="font-size:12px;"></div>
					<div id="parasan-fx-eur-chart"></div>
				</div>
			</div>
		</div>
	`;

	$main.html(html);

	$main.find("[data-route]").on("click", function () {
		frappe.set_route($(this).data("route"));
	});

	$main.find("[data-pending-doctype]").on("click", function () {
		const dt = $(this).data("pending-doctype");
		frappe.set_route("List", dt, { workflow_state: "Pending Director Approval" });
	});

	$main.find("#parasan-month-input").on("change", function () {
		const val = $(this).val();
		if (val) {
			page._selected_month = val;
			load_parasan_home(page);
		}
	});

	const ms = data.monthly_sales || { labels: [], values: [] };
	new frappe.Chart("#parasan-monthly-sales-chart", {
		data: {
			labels: ms.labels,
			datasets: [{ name: __("Sales (INR)"), values: ms.values }],
		},
		type: "bar",
		height: 260,
		colors: ["#2563eb"],
	});

	const fx = data.fx_rates || {};
	if (fx.ok && fx.labels && fx.labels.length) {
		const render_fx_series = (meta_sel, chart_sel, title, values, color) => {
			const valid = (values || []).filter((v) => flt(v) > 0);
			if (valid.length) {
				const latest = flt(valid[valid.length - 1]);
				const first = flt(valid[0]);
				const diff = latest - first;
				const min_v = Math.min(...valid);
				const max_v = Math.max(...valid);
				const sign = diff >= 0 ? "+" : "";
				$(meta_sel).html(
					`<strong>${title}</strong> &nbsp;|&nbsp; Latest: <strong>₹${latest.toFixed(2)}</strong> (${sign}${diff.toFixed(2)}) &nbsp;|&nbsp; 30d Range: ₹${min_v.toFixed(2)} – ₹${max_v.toFixed(2)}`
				);
			}
			new frappe.Chart(chart_sel, {
				data: {
					labels: fx.labels,
					datasets: [{ name: title, values }],
				},
				type: "line",
				height: 230,
				colors: [color],
				axisOptions: { xAxisMode: "tick", xIsSeries: true },
				lineOptions: { regionFill: 1, hideDots: 1 },
			});
		};

		render_fx_series("#parasan-fx-usd-meta", "#parasan-fx-usd-chart", "USD → INR", fx.usd, "#16a34a");
		render_fx_series("#parasan-fx-eur-meta", "#parasan-fx-eur-chart", "EUR → INR", fx.eur, "#ea580c");
	} else {
		const err_html = `<div class="text-muted p-3">${__("Unable to fetch live FX rates from Frankfurter API.")} ${
			fx.error ? frappe.utils.escape_html(fx.error) : ""
		}</div>`;
		$("#parasan-fx-usd-chart, #parasan-fx-eur-chart").html(err_html);
	}
}

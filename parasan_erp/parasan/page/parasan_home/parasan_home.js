// Copyright (c) 2026, parasan and contributors
// For license information, please see license.txt

frappe.pages["parasan-home"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Parasan Home"),
		single_column: true,
	});

	page.set_primary_action(__("Refresh"), () => load_parasan_home(page), "refresh");
	load_parasan_home(page);
};

function load_parasan_home(page) {
	const $main = $(page.main);
	$main.html(`<div class="p-4 text-muted">${__("Loading Parasan Home...")}</div>`);

	frappe.call({
		method: "parasan_erp.parasan.page.parasan_home.parasan_home.get_dashboard_data",
		callback(r) {
			if (!r.message) return;
			render_parasan_home($main, r.message);
		},
	});
}

function render_parasan_home($main, data) {
	const k = data.kpis || {};
	const fmt_inr = (v) => format_currency(flt(v), "INR");

	const kpi_cards = [
		{ label: __("Sales This Month"), value: fmt_inr(k.sales_this_month), color: "#2563eb" },
		{ label: __("Receivables (Money to Collect)"), value: fmt_inr(k.receivables), color: "#16a34a" },
		{ label: __("Payables (Money to Pay)"), value: fmt_inr(k.payables), color: "#dc2626" },
		{ label: __("Bank Balance"), value: fmt_inr(k.bank_balance), color: "#0d9488" },
		{ label: __("Stock Value"), value: fmt_inr(k.stock_value), color: "#7c3aed" },
		{ label: __("Items Below Min Stock"), value: k.below_min_stock, color: "#ea580c" },
		{ label: __("Orders Pending Dispatch"), value: k.orders_pending_dispatch, color: "#ca8a04" },
		{ label: __("Service Visits This Month"), value: k.service_visits_this_month, color: "#4f46e5" },
	];

	const html = `
		<div class="parasan-home-wrap">
			<div class="parasan-shortcuts mb-4">
				<button class="btn btn-default btn-sm mr-2" data-route="query-report/Machine Profit">
					${__("Machine Profit")}
				</button>
				<button class="btn btn-default btn-sm mr-2" data-route="query-report/Reverse Charge Register">
					${__("Reverse Charge Register")}
				</button>
				<button class="btn btn-default btn-sm" data-route="List/Machine Service Visit">
					${__("Machine Service Visit")}
				</button>
			</div>

			<div class="parasan-kpi-grid mb-4">
				${kpi_cards
					.map(
						(c) => `
					<div class="parasan-kpi-card" style="border-top: 3px solid ${c.color};">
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
					<h5>${__("30-Day USD & EUR Exchange Rates (INR)")}</h5>
					<div id="parasan-fx-chart"></div>
				</div>
			</div>
		</div>
	`;

	$main.html(html);

	$main.find("[data-route]").on("click", function () {
		frappe.set_route($(this).data("route"));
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
		new frappe.Chart("#parasan-fx-chart", {
			data: {
				labels: fx.labels,
				datasets: [
					{ name: "USD → INR", values: fx.usd },
					{ name: "EUR → INR", values: fx.eur },
				],
			},
			type: "line",
			height: 260,
			colors: ["#16a34a", "#ea580c"],
		});
	} else {
		$("#parasan-fx-chart").html(
			`<div class="text-muted p-3">${__("Unable to fetch live FX rates from Frankfurter API.")} ${
				fx.error ? frappe.utils.escape_html(fx.error) : ""
			}</div>`
		);
	}
}

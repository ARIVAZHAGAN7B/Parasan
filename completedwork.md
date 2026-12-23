# Completed Work Log — Parasan ERPNext Project

**Last Updated:** 2026-12-22  
**Verified Against:** `/home/arivu/southweave/apps/parasan_erp` and `assess.localhost` database.

---

## 1. Custom Application (`parasan_erp`)
- **App Initialization:** Created `parasan_erp` on `version-16` branch (commit `30e0003`), installed on `assess.localhost`.
- **Custom DocTypes (`parasan_erp/parasan/doctype/`):**
  - `Machine Service Visit` (submittable, `MSV-.YYYY.-.#####`, `lookup_pincode` with 3s timeout & 7-day Redis cache `pincode:{pincode}` for **WI-08**, `get_serial_sale_date`, `get_item_selling_rate`, `on_submit` Material Issue & Draft Sales Invoice using standard `si.set_missing_values()` + India Compliance GST with `update_stock = 0` for **WI-10**; updated for **WI-01** with `is_legacy_serial` / `legacy_serial_no` support, manual `sale_date` fallback when `get_serial_sale_date` returns `None`, and server-side serial/date validation).
  - `Machine Service Visit Part` (child table).
  - `Machine Service Visit Photo` (child table).
- **Custom Script Reports (`parasan_erp/parasan/report/`):**
  - `Machine Profit` (`machine_profit.py`, `machine_profit.js`).
  - `Reverse Charge Register` (`reverse_charge_register.py`, `reverse_charge_register.js`).
- **Custom Print Format (`parasan_erp/parasan/print_format/parasan_tax_invoice/`):**
  - `Parasan Tax Invoice` (`parasan_tax_invoice.html`).
- **Custom Page & Workspace:**
  - `Parasan Home` (`parasan_home.py`, `parasan_home.js`, `parasan_home.css`) + `Parasan Home` workspace (`role_home_page = {"Director": "parasan-home"}` in `hooks.py` and 6-hour Redis cache `frankfurter_fx:USD_EUR_INR:{date_range}` in `_fetch_frankfurter_rates` for **WI-09**).
- **Hooks & Client Scripts:**
  - `Employee.autoname` (`parasan_erp/doc_events/employee.py`).
  - `Purchase Order.before_submit` (`parasan_erp/doc_events/purchase_order.py`) — **WI-02** server-side Director approval enforcement for POs `> ₹1,00,000` (INR-normalized, workflow-verified, API/console bypass-proof).
  - `Quotation.before_print` (`parasan_erp/doc_events/quotation.py`) + `public/js/quotation.js`.
  - **WI-03 Rate Confidentiality Guards:** `parasan_erp/doc_events/stock_confidentiality.py` (`onload` hook on PR/DN/SE/SR stripping `gst_breakup_table`/`other_charges_calculation`), `parasan_erp/utils/report_security.py` (`query_report.run` / `export_query` overrides redacting financial columns for `Parasan Stores`/`Stock User`), role guards on `parasan_home.get_dashboard_data` and `machine_service_visit.get_item_selling_rate`, plus 131 `Property Setter` (`permlevel=1`) and 22 `Custom DocPerm` (`permlevel=1`) records on `assess.localhost`.

## 2. Site Configuration (`assess.localhost`) — Partially Completed
- **Company:** `Parasan Machineries Private Limited` (`PMPL`), GSTIN `33PMPCP0000K1ZM`, INR, India; Company Billing Address `Parasan Machineries Private Limited-Billing` created (`WI-10`), standard ERPNext `Address`/`Contact` custom fields restored (`WI-10`), and `default_operating_cost_account = "Production Overhead Absorbed - PMPL"` configured (`WI-14`).
- **Chart of Accounts:** 105 accounts (all required ledgers from `IMPLEMENTATION_PLAN.md` §1.2 created, including `Production Overhead Absorbed - PMPL`, `Unrealized Exchange Gain/Loss - PMPL`, `Prepaid Insurance - PMPL`, `Electricity Board Deposit - PMPL`, `Kaveri Commercial Bank - Current A/c - PMPL`, `GST Payable - October 2026 - PMPL`, `Payroll Payable - PMPL`, `Expenses Included In Valuation - PMPL`, RCM Input/Output accounts).
- **Tax Templates:** 4 Sales Tax Templates (`Output GST In-state/Out-state - PMPL`, `Output GST RCM In-state/Out-state - PMPL`) and 4 Purchase Tax Templates (`Input GST In-state/Out-state - PMPL`, `Input GST RCM In-state/Out-state - PMPL`).
- **Naming Series (`Property Setter` & `tabSeries`):**
  - `Sales Invoice`: `26-27/.####` (counter `219`), `EXP/26-27/.####` (counter `14`), `CN/26-27/.####` (counter `0`).
  - `Purchase Invoice`: `RCMD/26-27/.####`, `RCMI/26-27/.####` added to options.
- **GST Settings:** `enable_e_invoice = 0`, `sandbox_mode = 0`.
- **Workflows (3 Active):** `Quotation Approval`, `Purchase Order Approval`, `Machine Service Visit Workflow`.
- **Users (5 Business + Admin):** `parasan@parasanmachineries.in`, `divya@parasanmachineries.in`, `fathima@parasanmachineries.in`, `karthik@parasanmachineries.in`, `murugan@parasanmachineries.in`. *(6th `Reviewer` user not yet created.)*
- **Stock Settings & Reorder Alerts (`WI-07`):** `auto_indent = 1`, `reorder_email_notify = 0`, `SystemSettings.enable_scheduler = 1`, and active `Notification` **`Minimum Stock Material Request Alert`** (`System Notification` on `Material Request` `Submit` to `Director` & `Parasan Stores`) configured and verified on `assess.localhost`. (`Email Account` `Parasan Notifications` for `barivazhagan7@gmail.com` also pre-configured with `awaiting_password = 1`.)
- **Role Restrictions (WI-04):** `Custom DocPerm` configured on `Item` (11 rows), `Item Price` (4 rows), and `BOM` (11 rows) on `assess.localhost` so `Accounts Manager` and `Accounts User` have read-only access (`read=1, select=1`) with `create/write/delete/submit/cancel` explicitly revoked (`0`), while preserving `Manufacturing` (`BOM`) and `Sales/Purchase Master Manager` (`Item Price`) permissions and full accounting operations.

## 3. Master Data Imported (`assess.localhost`)
All 16 CSV files in `bulk_upload/` prepared and imported:
- `Warehouse`: 9 (including `Raw Material Store - PMPL`, `Shop Floor - PMPL`, `Finished Goods Store - PMPL`, `Chennai Depot - PMPL`)
- `Item`: 11 (with valuation methods `FIFO` / `Moving Average` / `LIFO`, batches, serials, HSN, reorder levels)
- `Item Price`: 4 (`Standard Selling` for `FG-MIX-100`, `FG-CNV-030`, `SP-SEAL-KIT`, `SP-VFD-2HP`)
- `Customer`: 8 (with GSTINs, currencies, payment terms, credit limits, and `customer_primary_address` linked per **WI-10**)
- `Supplier`: 10 (with GSTINs, currencies, payment terms)
- `Address`: 18 | `Contact`: 17
- `Employee`: 4 (`PM-E01` → `karthik@parasanmachineries.in`, `PM-E02` → `divya@parasanmachineries.in`, `PM-E03` → `murugan@parasanmachineries.in`, `PM-E04` → `fathima@parasanmachineries.in`; `WI-05` resolved)
- `Workstation`: 1 (`Shop Floor Assembly` @ `₹450/hr`) | `Operation`: 1 (`Machine Assembly and Finishing`)
- `BOM`: 2 submitted (`BOM-FG-MIX-100-001`, `BOM-FG-CNV-030-001`)
- `Lead`: 5 (`CRM-LEAD-2026-00001`..`00005`)

## 4. Not Yet Completed
- Stage 1 gaps documented in `wrong_implementaions.md` (15 audited items).
- Stage 3 Opening Balances (`0` records).
- Stage 4 November 2026 Transactions, Bank Recon, Month-End Close (`0` records).
- Stage 5 December Service Visits, GST Excel Deliverables, Cloudflare Tunnel.

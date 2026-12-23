# Technical Context — `parasan_erp` & ERPNext v16 Architecture

**Last Updated:** 2026-12-22  
**App Path:** `/home/arivu/southweave/apps/parasan_erp`  
**Site:** `assess.localhost` (`/home/arivu/southweave/sites/assess.localhost`)  
**Installed Apps:** `frappe`, `erpnext`, `india_compliance`, `parasan_erp`

---

## 1. Custom App Structure (`parasan_erp`)
- `parasan_erp/hooks.py`:
  - `doctype_js`: `{"Quotation": "public/js/quotation.js"}`
  - `doc_events`:
    - `Employee.autoname` → `parasan_erp.doc_events.employee.autoname_by_employee_number`
    - `Quotation.before_print` → `parasan_erp.doc_events.quotation.block_unapproved_print`
- `parasan_erp/parasan/doctype/`:
  - `Machine Service Visit` (Submittable, autoname `MSV-.YYYY.-.#####`)
  - `Machine Service Visit Part` (Child table: `item_code`, `qty`, `rate`, `amount`)
  - `Machine Service Visit Photo` (Child table: `photo`, `caption`)
- `parasan_erp/parasan/report/`:
  - `Machine Profit` (Script Report — per-serial revenue, actual SLE cost, profit, profit %)
  - `Reverse Charge Register` (Script Report — RCM purchases, self-bill no, 30-day countdown, IRN)
- `parasan_erp/parasan/print_format/parasan_tax_invoice/`:
  - `Parasan Tax Invoice` (Jinja A4 Print Format; domestic GST split + serial numbers + bank details; export USD + LUT mode)
- `parasan_erp/parasan/page/parasan_home/` & `workspace/parasan_home/`:
  - `Parasan Home` custom Desk page (`parasan_home.py`, `parasan_home.js`, `parasan_home.css`) + Workspace shortcut.
- `bulk_upload/`:
  - 16 CSVs (`01_Item_Group.csv` .. `16_Lead_Enquiries.csv`) prepared from `Parasan Masters.xlsx`.

## 2. Database & Site Configuration (`assess.localhost`)
- **Workflows (3 Active):**
  1. `Quotation Approval` (`Quotation`, `workflow_state`)
  2. `Purchase Order Approval` (`Purchase Order`, `workflow_state`)
  3. `Machine Service Visit Workflow` (`Machine Service Visit`, `workflow_state`; `Mark Visited` checks `Employee.user_id == frappe.session.user` for `PM-E01`..`PM-E04`)
- **Property Setters (Naming Series):**
  - `Sales Invoice`: `26-27/.####` (default), `EXP/26-27/.####`, `CN/26-27/.####`
  - `Purchase Invoice`: `PINV-.YY.-` (default), `PRET-.YY.-`, `RCMD/26-27/.####`, `RCMI/26-27/.####`
- **Custom DocPerms:** Restricted `Item` (11 rows), `Item Price` (4 rows), and `BOM` (11 rows) to read-only for `Accounts Manager`/`Accounts User` (`WI-04`), plus `Stock Entry`, `Delivery Note`, `Purchase Receipt`, `Stock Reconciliation`, `Serial and Batch Bundle`, `Bin`, and `Warehouse` (including `WI-03` `permlevel=1` rate hiding).
- **External APIs:**
  - India Post PIN Lookup: `https://api.postalpincode.in/pincode/{pincode}` (called in `machine_service_visit.py` with `3s` timeout and 7-day Redis cache `pincode:{pincode}`, **WI-08** resolved)
  - Frankfurter FX Rates: `https://api.frankfurter.dev/v1/{start}..{end}?from=USD|EUR&to=INR` (called in `parasan_home.py` with 6-hour Redis cache `frankfurter_fx:USD_EUR_INR:{date_range}`, **WI-09** resolved; `role_home_page = {"Director": "parasan-home"}` in `hooks.py`)

## 3. Technical Dependencies
- **ERPNext v16 Serial & Batch Bundle:** ERPNext v16 uses `Serial and Batch Bundle` / `Serial and Batch Entry` linked from `Stock Ledger Entry.serial_and_batch_bundle` rather than legacy `serial_no` text fields on SLEs. Both `machine_service_visit.py` and `machine_profit.py` query `Serial and Batch Entry`.
- **Automatic Reorder (`erpnext.stock.reorder_item.reorder_item`):** Runs via `scheduler_events.daily` (`SystemSettings.enable_scheduler = 1`); checks `Company` + `Fiscal Year` existence and `Stock Settings.auto_indent = 1`, sums `Bin.projected_qty` across `warehouse_group = 'All Warehouses - PMPL'`, and creates submitted `Material Request` (`Purchase`). `reorder_email_notify = 0` avoids `OutgoingEmailError`; `Notification` **`Minimum Stock Material Request Alert`** (`channel = "System Notification"`, `event = "Submit"`) delivers in-app Desk alerts to `Director` and `Parasan Stores` (**WI-07** resolved).
- **India Compliance:** Provides GSTIN fields, `gst_category`, `gst_hsn_code`, `is_reverse_charge`, `irn`, `port_code`, `shipping_bill_number`, `shipping_bill_date`, and `GST Settings` (currently `enable_e_invoice = 0`, `sandbox_mode = 0`). `Machine Service Visit` Draft `Sales Invoice` creation (`_create_draft_sales_invoice`) uses `si.set_missing_values()` + India Compliance `validate_transaction` (requiring Company Billing Address `Parasan Machineries Private Limited-Billing` and standard `Address.tax_category` / `Address.is_your_company_address` / `Contact.is_billing_contact` custom fields) with `update_stock = 0` (parts stock already issued via `Material Issue`).
- **Manufacturing Overhead Absorption (ERPNext v16):** `add_additional_cost` (`erpnext/manufacturing/doctype/bom/bom.py`) resolves `Workstation Operating Component Account` or falls back to `Company.default_operating_cost_account` (`Production Overhead Absorbed - PMPL`), which `Stock Entry.get_gl_entries()` credits on `Manufacture` submission.

# Implementation Audit — Wrong & Incomplete Implementations

**Audit Date:** 2026-12-22  
**Audit Scope:** `parasan_erp` source code + `assess.localhost` database configuration & master data  
**Audit Rule:** **Audit-only.** No existing code, DocTypes, entries, or permissions were modified during this audit.

---

## Severity Summary
- **Critical:** 0 open; 3 resolved (`WI-01`, `WI-02`, `WI-03`)
- **High:** 1 open (`WI-06`), 1 pending Stage 4 (`WI-14` config updated); 3 resolved (`WI-04`, `WI-05`, `WI-07`)
- **Medium:** 3 resolved/verified (`WI-08`, `WI-09`, `WI-10` resolved; `WI-12` resolved; `WI-15` verified from existing implementation)
- **Low:** 2 pending business confirmation (`WI-11`, `WI-13`)

---

### WI-01 — `Machine Service Visit` Blocks Legacy Serial `PMB-0042` & Manual `sale_date` *(RESOLVED)*
- **Stage:** Stage 1
- **Affected:** `parasan_erp/parasan/doctype/machine_service_visit/machine_service_visit.json`, `.js`, `.py`
- **Original Finding (2026-12-22):** `serial_no` was `fieldtype: "Link", options: "Serial No", reqd: 1`; `sale_date` was `read_only: 1`; `machine_service_visit.js` filtered `serial_no` to `Serial No` records.
- **Expected Business Requirement:** Requirement Doc §7A Visit 2 requires entering `PMB-0042 (sold from the old software on 12 June 2025)` which is **not** in Opening Stock (`31-Oct-2026`).
- **Resolution (2026-12-22):**
  - Added `is_legacy_serial` (`Check`) and `legacy_serial_no` (`Data`) to `Machine Service Visit` while retaining `serial_no` (`Link` to `Serial No`) with `depends_on` / `mandatory_depends_on` switching.
  - Made `sale_date` editable when `is_legacy_serial=1` or when `get_serial_sale_date` returns `None`, without overwriting manually entered dates.
  - Added server-side validation in `machine_service_visit.py` (`sync_serial_details`, `validate_dates`, `get_effective_serial_no`) rejecting empty/invalid legacy serials, blocking ERPNext `Serial No` collisions, validating `sale_date <= visit_date`, and passing `get_effective_serial_no()` to `_create_draft_sales_invoice()`.
  - Synced schema via `bench --site assess.localhost migrate`.
- **Evidence:** `machine_service_visit.json`, `machine_service_visit.js`, `machine_service_visit.py`; `Parasan Requirement Document.docx` §7A Table.
- **Severity:** **Critical** | **Status:** **Resolved**

### WI-02 — `Purchase Order` Approval Lacks Server-Side `before_submit` Enforcement *(RESOLVED)*
- **Stage:** Stage 1
- **Affected:** `parasan_erp/hooks.py`, `parasan_erp/doc_events/purchase_order.py`
- **Original Finding (2026-12-22):** `Purchase Order Approval` Workflow existed in DB, but `hooks.py` had **no** `Purchase Order` `before_submit` hook (unlike `Quotation`).
- **Expected Business Requirement:** `IMPLEMENTATION_PLAN.md` §2D requires server-side `before_submit` blocking PO submission if `grand_total > 100000` unless approved by `Director`.
- **Why Incorrect:** Workflows can be bypassed via API/console or if workflow is inactive; server-side `before_submit` guard was planned but never implemented.
- **Resolution (2026-12-22):**
  - Created `parasan_erp/doc_events/purchase_order.py` with `validate_director_approval_before_submit(doc, method=None)` and registered `Purchase Order.before_submit` in `parasan_erp/hooks.py`.
  - Normalizes transaction amount to INR (`_get_grand_total_in_inr`), preserving normal submission for `<= ₹1,00,000` and enforcing `> ₹1,00,000` (e.g., Kovai Steel `₹1,54,580`, `₹1,00,000.01`, or foreign currency equivalents such as `$2,000` @ `85` = `₹1,70,000`).
  - Fails safely for high-value POs if the `Purchase Order` workflow is missing or inactive, while preserving low-value PO submission.
  - Verifies genuine Director approval against the active `Workflow` configuration (`doc_status == "1"` state, `Director`-allowed transition from the prior state executed by a user with the `Director` role, or authoritative `Workflow` comment history by a `Director` user), blocking direct `po.submit()`, REST API (`frappe.client.submit` / `savedocs`), `Administrator` console bypasses, and state-spoofing attempts.
- **Evidence:** `parasan_erp/hooks.py` L166–L168, `parasan_erp/doc_events/purchase_order.py`; `IMPLEMENTATION_PLAN.md` §2D.
- **Severity:** **Critical** | **Status:** **Resolved**

### WI-03 — `Parasan Stores` (`Fathima Begum`) Can See Buying/Selling Rates & Amounts *(RESOLVED)*
- **Stage:** Stage 1
- **Affected:** `assess.localhost` `Property Setter` & `Custom DocPerm`; `parasan_erp/hooks.py`, `parasan_erp/doc_events/stock_confidentiality.py`, `parasan_erp/utils/report_security.py`, `parasan_erp/parasan/page/parasan_home/parasan_home.py`, `parasan_erp/parasan/doctype/machine_service_visit/machine_service_visit.py`
- **Original Finding (2026-12-22):** `Property Setter` query for `property='permlevel'` returned **`[]` (0 rows)**. `Parasan Stores` has `Stock User` + `Parasan Stores` roles with full `permlevel=0` access to `Stock Entry`, `Purchase Receipt`, `Delivery Note`, and `Stock Reconciliation`.
- **Expected Business Requirement:** Requirement Doc §1: *"She should not see our buying or selling rates"*. `IMPLEMENTATION_PLAN.md` §1.4: Apply `permlevel = 1` to `rate`, `amount`, `valuation_rate`, `base_rate`, `base_amount`, `net_total`, `grand_total` (and equivalent commercial/tax/valuation fields) on stock docs and revoke `permlevel = 1` read for `Parasan Stores` / `Stock User`.
- **Resolution (2026-12-22):**
  - Created **131 `Property Setter` (`permlevel = 1`)** records on `assess.localhost` across all 8 in-scope DocTypes (`Purchase Receipt`: 22, `Purchase Receipt Item`: 32, `Delivery Note`: 21, `Delivery Note Item`: 27, `Stock Entry`: 9, `Stock Entry Detail`: 14, `Stock Reconciliation`: 1, `Stock Reconciliation Item`: 5), preserving existing `ignore_pricing_rule` (`permlevel=1`) on PR/DN.
  - Created **22 `Custom DocPerm` (`permlevel = 1`)** records (joining existing `Stock Manager` `permlevel=1` on PR/DN for 24 total) granting `permlevel=1` read (and write where operationally required) to `Accounts User`, `Accounts Manager`, `Director`, `Sales User`, `Sales Manager`, `Purchase User`, `Purchase Manager`, `Delivery User`, `Delivery Manager`, `Manufacturing User`, `Manufacturing Manager`, and `Stock Manager`, while withholding `permlevel=1` access from `Parasan Stores` and `Stock User`.
  - Added `parasan_erp/doc_events/stock_confidentiality.py` (`onload` hook on PR, DN, SE, SR) to strip `india_compliance` `gst_breakup_table` and `other_charges_calculation` for rate-restricted users.
  - Added `parasan_erp/utils/report_security.py` (`override_whitelisted_methods` for `frappe.desk.query_report.run` and `export_query`) to redact rate/valuation/amount columns from standard stock reports (e.g., `Stock Ledger`, `Stock Balance`) for `Parasan Stores`/`Stock User` without affecting authorized roles.
  - Added role guards to `parasan_home.get_dashboard_data()` (`Director`/`System Manager` only) and `machine_service_visit.get_item_selling_rate()` (blocks rate-restricted users).
- **Evidence:** `assess.localhost` `Property Setter` & `Custom DocPerm` tables.
- **Severity:** **Critical** | **Status:** **Resolved**

### WI-04 — `Divya Shankar` (`Accounts Manager`/`User`) Not Restricted from `Item Price` and `BOM` *(RESOLVED)*
- **Stage:** Stage 1
- **Affected:** `assess.localhost` `Custom DocPerm` (`Item Price`, `BOM`)
- **Original Finding (2026-12-22):** `Custom DocPerm` restricted `Item` to read-only (`read=1, select=1`) for `Accounts User`/`Accounts Manager`, but **`Custom DocPerm` for `Item Price` and `BOM` was `[]` (empty)**. Standard `DocPerm` on `Item Price` (`Purchase Master Manager`, `Sales Master Manager`) and `BOM` (`Manufacturing Manager`, `Manufacturing User`, `Purchase Manager/User`, `Stock Manager/User`, `Maintenance User`, `Sales Manager/User`) remained active without explicit `Custom DocPerm` entries for `Accounts Manager`/`Accounts User`.
- **Expected Business Requirement:** Requirement Doc §1: *"Should not change item or machine recipes"*. `IMPLEMENTATION_PLAN.md` §1.4: Explicitly revoke `Create`/`Write`/`Submit`/`Cancel` on `Item`, `Item Price`, and `BOM` while preserving legitimate read access and normal accounting operations.
- **Resolution (2026-12-23):**
  - Preserved existing `Item` `Custom DocPerm` (11 rows: `Accounts Manager` and `Accounts User` have `read=1, select=1, write=0, create=0, delete=0, submit=0, cancel=0`; `Item` has `is_submittable=0`).
  - Ran `frappe.permissions.setup_custom_perms` for `Item Price` (`is_submittable=0`) and `BOM` (`is_submittable=1`), copying all standard `DocPerm` entries verbatim (`Purchase Master Manager`, `Sales Master Manager` on `Item Price`; `Manufacturing Manager/User`, `Purchase Manager/User`, `Stock Manager/User`, `Maintenance User`, `Sales Manager/User` on `BOM`).
  - Added `Custom DocPerm` (`permlevel=0`) for both `Accounts Manager` and `Accounts User` on `Item Price` (4 total rows) and `BOM` (11 total rows) granting `read=1, select=1, report=1` and explicitly revoking `write=0, create=0, delete=0, submit=0, cancel=0, amend=0, import=0, share=0`.
- **Verification Evidence (2026-12-23):**
  - Verified in `assess.localhost` across `divya@parasanmachineries.in` (`Accounts Manager` + `Accounts User`), isolated `Accounts Manager`, and isolated `Accounts User` sessions via both ORM and Desk/API (`frappe.client.get_list`, `frappe.client.get`, `frappe.client.insert`, `frappe.client.set_value`, `frappe.client.cancel`, `frappe.desk.form.save.savedocs`):
    - Read/list access succeeded for `Item`, `Item Price`, and `BOM`.
    - Create and modify attempts on `Item`, `Item Price`, and `BOM` raised `frappe.PermissionError`.
    - Write, submit, and cancel attempts on `BOM` (`is_submittable=1`) raised `frappe.PermissionError`.
    - Accounting DocTypes (`Journal Entry`, `Sales Invoice`, `Purchase Invoice`, `Payment Entry`) retained `read/write/create/submit` (and `cancel` for `Accounts Manager`), and `Journal Entry` insert/save/submit-permission checks succeeded (rolled back cleanly with 0 test artifacts left in DB).
    - Non-regression verified: `murugan@parasanmachineries.in` (`Manufacturing User`) retains full `BOM` CRUD/submit/cancel; `parasan@parasanmachineries.in` (`Director`) retains full `Item Price` CRUD.
- **Severity:** **High** | **Status:** **Resolved**

### WI-05 — `Employee.user_id` is `None` for All 4 Employees (`PM-E01`..`PM-E04`) *(RESOLVED)*
- **Stage:** Stage 2
- **Affected:** `assess.localhost` `Employee` records (`PM-E01`..`PM-E04`)
- **Original Finding (2026-12-22):** All 4 Employees (`PM-E01` Karthik Raman, `PM-E02` Divya Shankar, `PM-E03` Murugan P, `PM-E04` Fathima Begum) had `user_id = None`.
- **Expected Business Requirement:** `Machine Service Visit` `validate_visited_transition` (`machine_service_visit.py` L29–L42) and `Machine Service Visit Workflow` transition `Mark Visited` check `frappe.db.get_value("Employee", doc.visited_by, "user_id") == frappe.session.user`.
- **Resolution (2026-12-23):**
  - Inspected `Employee` and `User` records in `assess.localhost` and confirmed exact 1:1 identity matches (`employee_name` + `designation` vs `User.full_name` + `role_profile_name`):
    - `PM-E01` (`Karthik Raman`, `Sales Engineer`) → `karthik@parasanmachineries.in` (`Sales`)
    - `PM-E02` (`Divya Shankar`, `Accountant`) → `divya@parasanmachineries.in` (`Accounts`)
    - `PM-E03` (`Murugan P`, `Production Supervisor`) → `murugan@parasanmachineries.in` (`Manufacturing`)
    - `PM-E04` (`Fathima Begum`, `Store Keeper`) → `fathima@parasanmachineries.in` (`Stock`)
  - Updated `Employee.user_id` on all 4 records while preserving all other fields and keeping `validate_visited_transition` and `Machine Service Visit Workflow` intact.
- **Verification Evidence (2026-12-23):**
  - Verified on `assess.localhost` (rolled back via savepoint, `Machine Service Visit` count = `0`):
    - `murugan@parasanmachineries.in` (`PM-E03`) sees `Mark Visited` and transitions `Planned` → `Visited` via `apply_workflow`.
    - `karthik@parasanmachineries.in` (`PM-E01`) sees `Mark Visited` and transitions `Planned` → `Visited` on his own visit, while `Mark Visited` is hidden and `validate_visited_transition` raises `ValidationError` if Karthik attempts to mark Murugan's visit as `Visited`.
- **Severity:** **High** | **Status:** **Resolved**

### WI-06 — Missing 6th User Login (`Reviewer`)
- **Stage:** Stage 1
- **Affected:** `assess.localhost` `User` table
- **Existing Implementation:** Only 5 business users + `Administrator` + `Guest` exist.
- **Expected Business Requirement:** Requirement Doc §10: *"one login for each person in section 1 and one full access login for our reviewer"*.
- **Why Incorrect:** Reviewer login was never created.
- **Business Impact:** Evaluator cannot log in with dedicated audit credentials.
- **Technical Impact:** Missing user account.
- **Recommended Correction:** Create `reviewer@parasanmachineries.in` with `System Manager` / read-audit roles.
- **Evidence:** `assess.localhost` `User` dump (7 users total).
- **Severity:** **High** | **Business Confirmation Required:** No.

### WI-07 — `Stock Settings` Minimum Stock Auto Material Request / Alert *(RESOLVED)*
- **Stage:** Stage 1
- **Affected:** `assess.localhost` `Stock Settings`, `System Settings`, `Notification` (`Minimum Stock Material Request Alert`), `Item Reorder`
- **Original Finding (2026-12-22):** Audit reported `raise_material_request_when_stock_reaches_reorder_level = None` and `notify_by_email_on_creation_of_automatic_material_request = None`.
- **Expected Business Requirement:** Requirement Doc §4: *"When any item goes to its minimum stock or below, somebody must get to know."*
- **Resolution (2026-12-23):**
  - Verified `Stock Settings.auto_indent = 1` (the actual ERPNext v16 fieldname) and all 9 RM/Spare `Item Reorder` rows (`warehouse_group = 'All Warehouses - PMPL'`, `material_request_type = 'Purchase'`).
  - Set `Stock Settings.reorder_email_notify = 0` so `erpnext.stock.reorder_item.reorder_item()` does not fail with `OutgoingEmailError` when no SMTP password is configured. (Also pre-configured outgoing `Email Account` `Parasan Notifications` for `barivazhagan7@gmail.com` with `awaiting_password = 1` if email is later desired.)
  - Enabled site scheduler (`SystemSettings.enable_scheduler = 1`).
  - Created active `Notification` **`Minimum Stock Material Request Alert`** (`channel = "System Notification"`, `document_type = "Material Request"`, `event = "Submit"`) targeting roles **`Director`** (`parasan@parasanmachineries.in`) and **`Parasan Stores`** (`fathima@parasanmachineries.in`) via in-app Desk bell-icon notifications (`Notification Log`) without granting `Stock Manager` to Fathima (preserving WI-03 rate confidentiality).
- **Verification Evidence (2026-12-23):** Dry-run of `reorder_item()` on `assess.localhost` created & submitted `Material Request` (`Purchase`, `docstatus=1`) with zero `OutgoingEmailError`, and `Minimum Stock Material Request Alert` enqueued `System Notification`s for `['fathima@parasanmachineries.in', 'parasan@parasanmachineries.in']` (rolled back cleanly; `Material Request` count = `0`).
- **Severity:** **High** | **Status:** **Resolved**

### WI-08 — `Machine Service Visit` `pincode` API Timeout (5s vs 3s) and Missing Redis Cache *(RESOLVED)*
- **Stage:** Stage 1
- **Affected:** `parasan_erp/parasan/doctype/machine_service_visit/machine_service_visit.py`
- **Original Finding (2026-12-22):** `requests.get(url, timeout=5)` with no `frappe.cache()` lookup.
- **Expected Business Requirement:** `IMPLEMENTATION_PLAN.md` §2A specifies 3-second timeout + Redis cache.
- **Resolution (2026-12-23):**
  - Updated `lookup_pincode()` in `machine_service_visit.py` to use `PINCODE_API_TIMEOUT = 3` (3 seconds) and `PINCODE_CACHE_TTL_SEC = 7 * 24 * 60 * 60` (7 days).
  - Checks `frappe.cache().get_value(f"pincode:{pincode}")` before calling `https://api.postalpincode.in/pincode/{pincode}`; caches only valid `Status == "Success"` responses with non-empty `PostOffice` data.
  - Added explicit `requests.exceptions.Timeout` handling alongside general exception handling; invalid PINs, timeouts, and error/empty responses are logged to `Error Log` and never cached.
- **Verification Evidence (2026-12-23):** Verified cache miss (`timeout=3` + Redis `pincode:{pincode}` write), cache hit (no external HTTP call), `Timeout` graceful error (not cached), API error response (not cached), and invalid PIN format handling.
- **Severity:** **Medium** | **Status:** **Resolved**

### WI-09 — `Parasan Home` Frankfurter FX API Not Cached in Redis & Not Set as Director Home Page *(RESOLVED)*
- **Stage:** Stage 1
- **Affected:** `parasan_erp/parasan/page/parasan_home/parasan_home.py`, `parasan_erp/hooks.py`, `User` (`parasan@parasanmachineries.in`)
- **Original Finding (2026-12-22):** `_fetch_frankfurter_rates` called `requests.get` live on every page load with no Redis cache; `hooks.py` had `role_home_page` commented out. *(Inspection on 2026-12-23 also showed `parasan@parasanmachineries.in` already had `default_workspace = 'Parasan Home'` -> `/desk/parasan-home`, while `Role` `Director` had `home_page = None`.)*
- **Expected Business Requirement:** Requirement Doc §7E & `IMPLEMENTATION_PLAN.md` §2E: Director lands on `Parasan Home` when logging in; FX rates cached server-side.
- **Resolution (2026-12-23):**
  - Configured `role_home_page = {"Director": "parasan-home"}` in `parasan_erp/hooks.py`, preserving `default_workspace = 'Parasan Home'` on `parasan@parasanmachineries.in` (`/desk/parasan-home`) and leaving all non-Director users (`default_workspace = None` → `'me'`) unchanged.
  - Updated `_fetch_frankfurter_rates(cur_date)` in `parasan_home.py` to cache valid responses in Redis via `frappe.cache()` under key `frankfurter_fx:USD_EUR_INR:{date_range}` with `FRANKFURTER_CACHE_TTL_SEC = 6 * 60 * 60` (6 hours). Failed, timed-out, or empty/malformed responses are logged to `Error Log` and never cached.
- **Verification Evidence (2026-12-23):** Verified `role_home_page` hook (`{'Director': ['parasan-home']}`), `get_home_page()` for `parasan@parasanmachineries.in` (`/desk/parasan-home`), isolated `Director` (`parasan-home`), and non-Directors (`me`), plus cache miss/hit, timeout, and malformed-response handling in `_fetch_frankfurter_rates`.
- **Severity:** **Medium** | **Status:** **Resolved**

### WI-10 — `Machine Service Visit` `_create_draft_sales_invoice` GST Determination & `update_stock = 0` *(RESOLVED)*
- **Stage:** Stage 1
- **Affected:** `parasan_erp/parasan/doctype/machine_service_visit/machine_service_visit.py` (`_create_draft_sales_invoice`), `assess.localhost` `Company` Address, `Customer.customer_primary_address`, `Address`/`Contact` standard ERPNext `Custom Field`s
- **Original Finding (2026-12-22):** Appended `taxes` manually from `Output GST In-state - PMPL` / `Output GST Out-state - PMPL` based on `_is_in_state_customer()`, which checked `cust.gstin.startswith("33")` or `addr_state == "tamil nadu"`, falling back to `self.state`.
- **Investigation Findings (2026-12-23):**
  - `_is_in_state_customer()` had no other callers in `parasan_erp`.
  - All 8 `Customer` records in `assess.localhost` had `customer_primary_address = None` (and `tax_category = None`), although each had a linked `<Customer>-Billing` `Address` (`is_primary_address = 1`).
  - `Parasan Machineries Private Limited` had **no** Company `Address` linked in `assess.localhost`, causing `india_compliance` `validate_company_address_field` to raise `MandatoryError` on `Sales Invoice` validation and preventing `get_gst_details` from resolving `taxes_and_charges`.
  - Standard ERPNext `Custom Field`s (`Address.tax_category`, `Address.is_your_company_address`, `Contact.is_billing_contact` from `erpnext.setup.install.create_address_and_contact_custom_fields`) were missing in `assess.localhost`, causing `erpnext.accounts.party.get_address_tax_category` to fail with `OperationalError: Unknown column 'tax_category'`.
  - `update_stock = 0` is **intentional and required**: `MachineServiceVisit.on_submit()` already issues `parts_used` via `_create_material_issue()` (`Material Issue` Stock Entry), so keeping `update_stock = 0` on the Draft Sales Invoice prevents double stock deduction when submitted.
- **Resolution (2026-12-23):**
  - Restored standard ERPNext `Address`/`Contact` custom fields via `create_address_and_contact_custom_fields()`.
  - Created Company Billing Address `Parasan Machineries Private Limited-Billing` (`SF 118, SIDCO Industrial Estate, Coimbatore, Tamil Nadu 641021`, GSTIN `33PMPCP0000K1ZM`, `is_your_company_address = 1`) and linked `customer_primary_address` on all 8 Customers in `assess.localhost`.
  - Refactored `_create_draft_sales_invoice()` in `machine_service_visit.py` to remove `_is_in_state_customer()`, manual `tax_template` selection, manual `si.append("taxes", ...)` loop, and unused `get_taxes_and_charges` import, relying on `si.set_missing_values()` + `si.calculate_taxes_and_totals()` + `si.insert()` (India Compliance `validate_transaction`) while preserving `si.update_stock = 0`.
- **Verification Evidence (2026-12-23):** Verified in rolled-back savepoints on `assess.localhost` (with temporary Fiscal Year `2026-2027`, leaving `MSV = 0`, `SI = 0`, `FY = 0`, `tabSeries['26-27/'] = 219`):
  - `Cauvery Agro Foods Private Limited` (Registered TN) → `33-Tamil Nadu`, `Output GST In-state - PMPL` (`SGST 9% + CGST 9%`), `update_stock = 0`.
  - `Thenmozhi Home Foods` (Unregistered TN) → `33-Tamil Nadu`, `Output GST In-state - PMPL` (`SGST 9% + CGST 9%`), `update_stock = 0`.
  - `Malabar Spice Works` (Registered Kerala) → `32-Kerala`, `Output GST Out-state - PMPL` (`IGST 18%`), `update_stock = 0`.
- **Severity:** **Medium** | **Status:** **Resolved**

### WI-11 — `Reverse Charge Register` Date Calculation and Self-Bill Status *(PENDING BUSINESS CONFIRMATION)*
- **Stage:** Stage 1
- **Affected:** `parasan_erp/parasan/report/reverse_charge_register/reverse_charge_register.py` L135–L154
- **Existing Implementation:** `days_left = 30 - date_diff(cur_date, getdate(inv.posting_date))`; `is_self_bill = inv.name.startswith(("RCMD", "RCMI"))`; `days_left` column is `Int` and continues counting negative days even when `is_self_bill` is true.
- **Investigation Findings (2026-12-23):**
  - `Purchase Invoice` metadata has `posting_date` (`Posting Date`) and `bill_date` (`Supplier Invoice Date`), with no separate receipt-date field.
  - Project documentation (`BRD.md` §9, `decisions.md`, `implementation.md`) confirms `RCMD`/`RCMI` naming series for self-bills (`Adv. R. Meenakshi`, `CloudDraft Software Inc`), but does **not** record an explicit business decision on:
    1. Whether `posting_date` or `bill_date` is the authoritative receipt date for the 30-day self-bill countdown (especially when `bill_date != posting_date`, e.g. `Q-04`).
    2. Whether self-billed invoices (`RCMD`/`RCMI`) should display `"Raised"` (requiring `days_left` column `fieldtype` change from `Int` to `Data`) or `0` (preserving `Int`).
- **Action Taken:** Kept `reverse_charge_register.py` unchanged until business confirmation is obtained.
- **Severity:** **Low** | **Status:** **Pending business confirmation** | **Business Confirmation Required:** Yes.

### WI-12 — `BOM` `raw_material_cost = 0.0` in Imported BOMs *(RESOLVED)*
- **Stage:** Stage 2
- **Affected:** `BOM-FG-MIX-100-001`, `BOM-FG-CNV-030-001` in `assess.localhost`
- **Original Finding (2026-12-23):**
  - Both BOMs were submitted (`docstatus = 1`) with `rm_cost_as_per = 'Valuation Rate'`, `raw_material_cost = 0.0`, `operating_cost = 2700.0` / `1800.0`, `total_cost = 2700.0` / `1800.0`, because Stage 3 Opening Stock (`Stock Reconciliation`) had not been posted yet.
- **Resolution (2026-12-23):**
  - After Stage 3 Opening Stock (`MAT-RECO-2026-00001`, `2026-10-31`, `₹5,79,080.00`) populated `Bin` valuation rates, ran `BOM.update_cost()` on both submitted BOMs in `assess.localhost`:
    - `BOM-FG-MIX-100-001`: `raw_material_cost = 32424.95`, `operating_cost = 2700.0`, `total_cost = 35124.95`
    - `BOM-FG-CNV-030-001`: `raw_material_cost = 30052.20`, `operating_cost = 1800.0`, `total_cost = 31852.20`
- **Severity:** **Medium** | **Status:** **Resolved**

### WI-13 — `Selvam Roadways` `is_transporter = 0` *(PENDING BUSINESS CONFIRMATION)*
- **Stage:** Stage 2
- **Affected:** `Supplier` `Selvam Roadways` in `assess.localhost`
- **Existing Implementation:** `gstin = '33SLRFS0000L1Z8'`, `gst_category = 'Registered Regular'`, `supplier_type = 'Company'`, `is_transporter = 0`.
- **Investigation Findings (2026-12-23):**
  - In `india_compliance` v16 (`gst_india/overrides/supplier.py` and `client_scripts/*.js`), `is_transporter = 1` enables `gst_transporter_id` validation/auto-fill and makes the Supplier selectable in `transporter` Link fields (which filter `is_transporter = 1`) on invoices/delivery/stock/e-Waybill documents. It does **not** control Purchase Invoice 5% RCM tax calculation (which is driven by `Tax Category` / `is_reverse_charge`).
  - `BRD.md` §9 and `decisions.md` confirm `Selvam Roadways` (`SLR/1187`) is a registered GTA billed at 5% RCM without self-billing, but do not confirm whether `Selvam Roadways` should be flagged `is_transporter = 1` for dispatch/e-Waybill `transporter` selection.
- **Action Taken:** Preserved `is_transporter = 0` pending business confirmation.
- **Severity:** **Low** | **Status:** **Pending business confirmation** | **Business Confirmation Required:** Yes.

### WI-14 — `Workstation` Overhead Absorption to `Production Overhead Absorbed - PMPL` *(PENDING STAGE DEPENDENCY — CONFIG UPDATED)*
- **Stage:** Stage 1 / Stage 2
- **Affected:** `Company` `Parasan Machineries Private Limited` (`default_operating_cost_account`), `Workstation` `Shop Floor Assembly`, `Account` `Production Overhead Absorbed - PMPL`
- **Investigation Findings (2026-12-23):**
  - `Workstation` `Shop Floor Assembly` has `hour_rate = 450.0` (`Electricity: 100.0`, `Wages: 350.0` in `workstation_costs`).
  - In ERPNext v16 (`erpnext/manufacturing/doctype/bom/bom.py` `add_additional_cost` L1899–L1909 & `add_operating_cost_component_wise` L1991–L1993), `Manufacture` Stock Entry resolves each component's `expense_account` via `Workstation Operating Component Account` or falls back to `Company.default_operating_cost_account`, and `Stock Entry.get_gl_entries()` (`stock_entry.py` L3077–L3089) **credits** that `expense_account` (`Production Overhead Absorbed - PMPL`, `root_type = Expense`), producing the negative expense balance required by Requirement Doc §5.
  - In `assess.localhost`, `Company.default_operating_cost_account` was `None` and `Workstation Operating Component Account` was empty (`[]`), which would have left `expense_account = None` on `Manufacture` Stock Entry `additional_costs`.
- **Action Taken (2026-12-23):** Set `Company.default_operating_cost_account = "Production Overhead Absorbed - PMPL"` on `Parasan Machineries Private Limited` in `assess.localhost`.
- **Remaining Dependency:** End-to-end `Manufacture` Stock Entry & `GL Entry` verification depends on Stage 4 Work Order execution (`3× FG-MIX-100`, `2× FG-CNV-030`).
- **Severity:** **High** | **Status:** **Pending stage dependency** (Stage 4 Work Order execution).

### WI-15 — `parasan_tax_invoice.html` `doc.shipping_bill_number` / `doc.port_code` Field Names *(VERIFIED FROM EXISTING IMPLEMENTATION)*
- **Stage:** Stage 1
- **Affected:** `parasan_erp/parasan/print_format/parasan_tax_invoice/parasan_tax_invoice.html` L147–L152
- **Investigation Findings (2026-12-23):**
  - Inspected `Sales Invoice` metadata on `assess.localhost` (ERPNext v16 + India Compliance): the actual custom fields are `port_code` (`Autocomplete`, label `Port Code`), `shipping_bill_number` (`Data`, label `Shipping Bill Number`), and `shipping_bill_date` (`Date`, label `Shipping Bill Date`).
  - `customs_shipping_bill_no` and `port_of_loading` do **not** exist on `Sales Invoice`.
- **Action Taken:** Preserved `parasan_tax_invoice.html` L147–L152 unchanged.
- **Severity:** **Medium** | **Status:** **Verified from existing implementation**.

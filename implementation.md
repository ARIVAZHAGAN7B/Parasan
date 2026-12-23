# Master Implementation Document — Parasan Machineries Private Limited

**Last Updated:** 2026-12-22  
**Target Platform:** ERPNext v16 + Frappe v16 + India Compliance + `parasan_erp`  
**Active Site:** `assess.localhost`

---

## 1. Overall Implementation Architecture
The solution uses **standard ERPNext v16** for core accounting, inventory, manufacturing, purchasing, sales, and Indian GST (`india_compliance`), combined with a **standalone custom Frappe app (`parasan_erp`)** that houses all client-specific DocTypes, Script Reports, Print Formats, Desk Pages, Hooks, and Stage 4 automation utilities. Core `frappe`, `erpnext`, and `india_compliance` files remain untouched.

## 2. Business Requirements to Technical Mapping

| Req ID | Business Requirement | ERPNext Standard Feature | `parasan_erp` Customization | Justification |
| :--- | :--- | :--- | :--- | :--- |
| **REQ-01** | Company, CoA, FY, Naming Series | `Company`, `Account`, `Fiscal Year`, `Property Setter` | None | Standard ERPNext handles multi-series & CoA |
| **REQ-02** | Role-based access & rate hiding | `Role`, `Custom DocPerm`, `Property Setter` (`permlevel=1`) | None (config in site) | Standard Frappe permlevel hides rate/amount fields |
| **REQ-03** | Employee ID `PM-E01`..`PM-E04` | `Employee` | `doc_events/employee.py` (`autoname`) | `HRMS` not installed; hook ensures `employee_number` is PK |
| **REQ-04** | PO > ₹1L & Quote > 5% disc approval | `Workflow` (`Purchase Order Approval`, `Quotation Approval`) | `doc_events/purchase_order.py` (`before_submit`), `doc_events/quotation.py`, `public/js/quotation.js` | Server-side `before_submit` blocks PO > ₹1L bypasses; Quotation hook blocks unapproved print |
| **REQ-05** | Machine Service Visit Register | `Stock Entry`, `Sales Invoice`, `Serial No` | `Machine Service Visit` DocType + Workflow + PIN API | No standard ERPNext DocType combines warranty, PIN API, stock issue & draft billing |
| **REQ-06** | Machine Profit & RCM Registers | `Stock Ledger Entry`, `Sales Invoice`, `Purchase Invoice` | `Machine Profit` & `Reverse Charge Register` Script Reports | Custom per-serial SLE cost & 30-day RCM countdown logic |
| **REQ-07** | Custom A4 & Export LUT Tax Invoice | `Print Format` | `Parasan Tax Invoice` (Jinja) | Custom layout, serial numbers, bank details, LUT text |
| **REQ-08** | Director Home Dashboard + FX Chart | `Page`, `Workspace` | `Parasan Home` (`parasan_home.py/.js`) | Live KPIs + Frankfurter 30-day USD/EUR chart |
| **REQ-09** | Overhead Absorption (`₹450/hr`) | `Workstation`, `Operation`, `BOM`, `Work Order` | Stage 4 overhead absorption verification/hook | Standard BOM/Workstation absorbs operating cost |
| **REQ-10** | Nov 2026 Ops, BRS, Month-End, GST | `PO/PR/PI/LCV/WO/SE/DN/SI/PE/JE/ERR/PCV` | `parasan_erp/parasan/stage4/` module | Repeatable validation, reconciliation & GST working engine |

## 3. Custom DocType Design (`Machine Service Visit`)
- **Primary DocType:** `Machine Service Visit` (`MSV-.YYYY.-.#####`, submittable, `Workflow: Planned → Visited → Closed`).
- **Serial & Sale Date Architecture (WI-01):**
  - Standard ERPNext machines use `serial_no` (`Link` to `Serial No`, filtered to `FG-MIX-100` / `FG-CNV-030`) with automatic `item_code`/`item_name`/`customer` fetch and `get_serial_sale_date()` lookup.
  - Legacy pre-ERPNext machines (e.g., `PMB-0042`) use `is_legacy_serial` (`Check`) + `legacy_serial_no` (`Data`) with manual `sale_date` entry and server-side validation (format check, collision check against `tabSerial No`, `sale_date` required, `sale_date <= visit_date`).
  - If `get_serial_sale_date()` returns `None` for an ERPNext `Serial No` (e.g. Opening Stock), `sale_date` becomes editable in JS and manual values are preserved on save.
  - `get_effective_serial_no()` provides the active serial string to `_create_draft_sales_invoice()` remarks.
- **Child Tables:**
  - `Machine Service Visit Part`: `item_code` (Link: Item), `qty` (Float), `rate` (Currency), `amount` (Currency).
  - `Machine Service Visit Photo`: `photo` (Attach Image), `caption` (Data).
- **Idempotency:** `stock_entry` (Link: Stock Entry, `allow_on_submit=1`, `read_only=1`) and `sales_invoice` (Link: Sales Invoice, `allow_on_submit=1`, `read_only=1`) prevent duplicate stock/invoice creation on resubmit or retry.
- **External Integration:** `lookup_pincode(pincode)` queries `https://api.postalpincode.in/pincode/{pincode}` with a `3s` timeout, 7-day Redis caching via `frappe.cache()` (`pincode:{pincode}`), error logging to `Error Log`, and non-blocking fallback (`WI-08` resolved).

## 4. Workflow, Validation & Permission Design
- **Quotation Approval:** `Draft` → `Pending Director Approval` (if any line `discount_percentage > 5` or `rate < 0.95 * price_list_rate`) → `Approved` (Director only). Client JS + `before_print` hook block printing for non-Directors when unapproved.
- **Purchase Order Approval:** `Draft` → `Pending Director Approval` (if `base_grand_total > 100000`) → `Approved` (Director only). Enforced server-side via `Purchase Order.before_submit` (`parasan_erp/doc_events/purchase_order.py` registered in `hooks.py`), which normalizes amounts to INR, preserves `<= ₹1,00,000` submissions, fails safely if the workflow is missing/inactive, and verifies genuine `Director` workflow transition or history to block Desk, REST API, Python/console, and state-spoofing bypasses.
- **Role Restrictions & Rate Confidentiality (WI-03 & WI-04):** `131` `Property Setter` (`permlevel=1`) records across `Purchase Receipt`, `Purchase Receipt Item`, `Delivery Note`, `Delivery Note Item`, `Stock Entry`, `Stock Entry Detail`, `Stock Reconciliation`, and `Stock Reconciliation Item` hide buying, selling, tax, and valuation fields from `Parasan Stores` and `Stock User`, while `24` `Custom DocPerm` (`permlevel=1`) records preserve read/write access for `Accounts User`/`Manager`, `Sales User`/`Manager`, `Director`, `Stock Manager`, `Purchase`, `Delivery`, and `Manufacturing` roles. Supplemented by `parasan_erp/doc_events/stock_confidentiality.py` (`onload` stripping of `gst_breakup_table`/`other_charges_calculation`), `parasan_erp/utils/report_security.py` (`query_report.run`/`export_query` redaction for `Parasan Stores`/`Stock User`), and role guards on `parasan_home.get_dashboard_data` and `machine_service_visit.get_item_selling_rate`. `Accounts Manager` and `Accounts User` are restricted via `Custom DocPerm` to read-only (`read=1, select=1`) on `Item` (11 rows), `Item Price` (4 rows), and `BOM` (11 rows), with `create`/`write`/`delete`/`submit`/`cancel` explicitly revoked (`0`); `Sales User` is restricted from Accounts/Payroll.

## 5. Accounting & Inventory Architecture
- **Valuation:** Per-item `valuation_method` (`FIFO`, `Moving Average`, `LIFO`) + `has_batch_no` (`RM-SHT-304`, `RM-PNT-EPX` with `has_expiry_date=1`) + `has_serial_no` (`FG-MIX-100`, `FG-CNV-030`, `SP-VFD-2HP`).
- **GST & RCM:** Standard `india_compliance` tax templates (`Output/Input GST In-state/Out-state - PMPL`, `Output/Input GST RCM In-state/Out-state - PMPL`).
- **FX:** `Exchange Gain/Loss - PMPL` (realized) vs `Unrealized Exchange Gain/Loss - PMPL` (month-end revaluation).

## 6. Dependencies & Implementation Sequence
1. **Stage 1:** App + Company + CoA + Naming Series + Users/Roles + Workflows + Customizations.
2. **Stage 2:** Master Data CSV Import (`01_Item_Group` → `16_Lead_Enquiries`).
3. **Stage 3:** Opening Balances (`2026-10-31`) — Stock, AR, AP, Remaining Ledgers (`Temporary Opening = 0`).
4. **Stage 4:** November 2026 Diary (#1–#62), Bank Reconciliation (`23–27 Nov`), Month-End Close (`30-Nov-2026`).
5. **Stage 5:** December Service Visits (`05-Dec`, `12-Dec`), GST Excel Deliverables, Cloudflare Tunnel Handover.

## 7. Testing & Acceptance Criteria
- Automated unit/integration checks in `parasan_erp` for `Machine Service Visit`, `Quotation` print block, and `stage4` calculations.
- Full financial reconciliation against Divya Shankar's manual November 2026 Trial Balance, P&L, Balance Sheet, BRS (`₹6,41,916` ↔ `₹6,67,686`), and GST figures (`₹72,655.20` claimable ITC, `₹4,266.00` held, `₹8,825.32` RCM cash).

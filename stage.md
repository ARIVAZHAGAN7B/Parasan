# Stage-Wise Implementation Tracker — Parasan ERPNext

**Last Updated:** 2026-12-22  
**Site:** `assess.localhost`

---

## Stage Overview

| Stage | Name | Status | Dependencies |
| :--- | :--- | :--- | :--- |
| **Stage 1** | Environment, Core Configuration & Section 7 Customizations | **Partially Completed** | Bench + ERPNext v16 + `india_compliance` |
| **Stage 2** | Master Data Import (`Parasan Masters.xlsx`) | **Completed (with audit findings)** | Stage 1 |
| **Stage 3** | Opening Balances (`31-Oct-2026`) | **Not Started** | Stage 1, Stage 2 |
| **Stage 4** | November 2026 Transactions, Bank Recon & Month-End Close | **Not Started (Plan + App Module Ready)** | Stage 1, Stage 2, Stage 3 |
| **Stage 5** | December Service Visits, GST Deliverables & Handover | **Not Started** | Stage 1–4 |

---

## Stage 1: Environment, Core Configuration & Section 7 Customizations
- **Objective:** Establish `parasan_erp` app, configure `PMPL` Company, CoA, Naming Series, 6 User Logins & Role-Permissions, and build all Section 7 customizations before data entry.
- **Required DocTypes / Artifacts:** `Company`, `Account` (105), `User` (6+Admin), `Role`/`Custom DocPerm`/`Property Setter`, `Workflow` (3), `Machine Service Visit` (+2 child tables), `Machine Profit` report, `Reverse Charge Register` report, `Parasan Tax Invoice` print format, `Parasan Home` page/workspace, `hooks.py` (`Employee`, `Quotation`, `Purchase Order`).
- **Completion Status:** **Partially Completed**
  - *Completed:* `parasan_erp` app initialized & installed; Company (with `Parasan Machineries Private Limited-Billing` Address and `default_operating_cost_account = 'Production Overhead Absorbed - PMPL'` per **WI-10**/**WI-14**), 105 Accounts, Naming Series (`tabSeries` initialized at `219`, `14`, `0`), 5 business users, 3 Workflows, `Machine Service Visit` (**WI-01** legacy serial `PMB-0042` & manual `sale_date`, **WI-08** PIN cache, **WI-10** standard India Compliance GST determination with `update_stock = 0`), both Script Reports, `Parasan Tax Invoice` (**WI-15** `shipping_bill_number`/`port_code` verified), `Parasan Home` page, `Employee`, `Quotation`, `Purchase Order` (`before_submit` **WI-02** Director approval enforcement) hooks, **WI-03** `permlevel=1` rate/valuation confidentiality (`131` Property Setters, `22` Custom DocPerms, `onload` & `query_report` server-side guards), and **WI-04** `Custom DocPerm` read-only restrictions for `Accounts Manager`/`Accounts User` on `Item`, `Item Price` (4 rows), and `BOM` (11 rows).
  - *Pending / Blocked / Audit Findings:* Missing `reviewer` user (`WI-06`); `Reverse Charge Register` receipt-date & post-self-bill display (`WI-11` pending business confirmation); `WI-14` end-to-end `Manufacture` GL verification pending Stage 4. (**WI-07** resolved via `auto_indent = 1`, `reorder_email_notify = 0`, `enable_scheduler = 1`, and `Minimum Stock Material Request Alert` `System Notification`.) (See `wrong_implementaions.md`.)

## Stage 2: Master Data Import
- **Objective:** Bulk import all lists from `Parasan Masters.xlsx` via `bulk_upload/*.csv`.
- **Required DocTypes:** `Item Group`, `Designation`, `Payment Terms Template`, `Warehouse`, `Employee`, `Item`, `Item Price`, `Customer`, `Supplier`, `Address`, `Contact`, `Workstation`, `Operation`, `BOM`, `UTM Source`, `Lead`.
- **Completion Status:** **Completed (with audit findings)** — All 16 CSVs imported into `assess.localhost` (11 Items, 4 Item Prices, 8 Customers, 10 Suppliers, 18 Addresses, 17 Contacts, 4 Employees, 9 Warehouses, 1 Workstation, 1 Operation, 2 Submitted BOMs, 5 Leads).
- **Pending / Audit Findings:** `Workstation` overhead absorption GL verification (`Company.default_operating_cost_account = 'Production Overhead Absorbed - PMPL'` configured per `WI-14`; GL verification pending Stage 4); `BOM` RM cost update pending Stage 3 Opening Stock (`WI-12`); `Selvam Roadways` `is_transporter = 0` pending business confirmation (`WI-13`). (`Employee.user_id` linking `WI-05` and `Customer.customer_primary_address` linking `WI-10` resolved.)

## Stage 3: Opening Balances (`31-Oct-2026`)
- **Objective:** Load exact `31-Oct-2026` financial & inventory position so `01-Nov-2026` starts cleanly with `Temporary Opening - PMPL = ₹0.00` and Trial Balance = `₹39,87,440`.
- **Required Transactions:**
  1. `Stock Reconciliation` (`2026-10-31`, `₹5,79,080` across 12 rows with batches & serials).
  2. Open Customer Bills: 5 `Sales Invoice` (`is_opening = Yes`) + 1 Sahya `Payment Entry` (`₹40,000` advance) → Net `₹3,82,310`.
  3. Open Supplier Bills: 4 `Purchase Invoice` (`is_opening = Yes`) → Total `₹5,17,080`.
  4. Remaining Ledgers: `Journal Entry` (`Opening Entry` on `2026-10-31`).
- **Completion Status:** **Not Started** (`0` records in `assess.localhost`).

## Stage 4: November 2026 Transactions, Bank Reconciliation & Month-End Closing
- **Objective:** Execute all 62 November 2026 diary events chronologically, reconcile `23–27 Nov 2026` bank statement (`₹6,41,916` ↔ `₹6,67,686`), book month-end accruals/prepaids/FX revaluation (`30-Nov-2026`), close period, and freeze accounts.
- **Dependencies:** Stage 1 (with `PO before_submit` & overhead absorption), Stage 2, Stage 3.
- **Completion Status:** **Not Started** (`0` transactions in `assess.localhost`; detailed plan in `STAGE4_PLAN.md` and module in `parasan_erp/parasan/stage4/`).
- **Requires Business Confirmation:** Diary #61 `"Machine Service Visit Part"` (`₹62,000`) vs November Salary (`₹62,000`); GSTR-2B discrepancies (`PPK/455`, `ABH/941`, `BHC/2291`); `Stock Count 06-Nov-2026` variances.

## Stage 5: December Service Visits, GST Deliverables & Handover
- **Objective:** Execute 2 Dec 2026 `Machine Service Visit` records (`05-Dec` Cauvery Agro, `12-Dec` Malabar Spice), produce GSTR-1 Excel, GSTR-2B reconciliation, Draft GSTR-9 (Apr–Nov 2026), expose via Cloudflare Tunnel, and deliver 2-page handover note.
- **Completion Status:** **Not Started** (depends on Stage 3 & Stage 4).

# Project Context — Parasan Machineries Private Limited (PMPL)

**Last Updated:** 2026-12-22  
**Project Name:** Parasan Machineries Private Limited — ERPNext v16 Implementation  
**Bench / Site:** `/home/arivu/southweave` | Site: `assess.localhost`  
**Custom App:** `parasan_erp` (`/home/arivu/southweave/apps/parasan_erp`)  
**Source Data Directory:** `/home/arivu/southweave/parasan`

---

## 1. Business Background
Parasan Machineries Private Limited (`PMPL`), located at SF 118, SIDCO Industrial Estate, Coimbatore 641021, Tamil Nadu (`GSTIN: 33PMPCP0000K1ZM`), manufactures food processing machinery—primarily **Ribbon Blenders (100 L)** (`FG-MIX-100`) and **Belt Conveyors (3 m)** (`FG-CNV-030`)—and sells spare parts (`SP-SEAL-KIT`, `SP-VFD-2HP`).

Previously, PMPL maintained accounts in legacy accounting software, inventory in Excel, and production tracking in the Production Supervisor's (Murugan P) notebook, causing month-end reconciliation conflicts. PMPL is migrating to **ERPNext v16** with **India Compliance** (`india_compliance`) and a dedicated custom app **`parasan_erp`**.

## 2. Trial / Evaluation Objective
Before signing off on the full ERP rollout, PMPL wants a complete end-to-end proof-of-concept using real historical data from **November 2026** (plus two **December 2026** service visits), starting from opening balances as of **31 October 2026** (FY `2026-04-01` to `2027-03-31`). Divya Shankar (Accountant) has manually computed November 2026 results and will cross-check every Trial Balance, P&L, Balance Sheet, Stock, BRS, and GST figure against ERPNext.

## 3. Scope
1. **Stage 1 — Environment, Core Configuration & Section 7 Customizations:** Company, CoA, Naming Series, Users/Roles/Permissions, `Machine Service Visit` DocType + Workflow, `Machine Profit` & `Reverse Charge Register` Script Reports, `Parasan Tax Invoice` Print Format, `Purchase Order` & `Quotation` Approval Workflows, `Parasan Home` Dashboard.
2. **Stage 2 — Master Data Import:** Bulk CSV import of Items, Item Prices, Customers, Suppliers, Addresses, Contacts, Employees, Warehouses, Workstations, Operations, BOMs, and Leads.
3. **Stage 3 — Opening Balances (`31-Oct-2026`):** Opening Stock (`₹5,79,080`), Open Customer Bills + Sahya Advance (`₹3,82,310` net), Open Supplier Bills (`₹5,17,080`), and Remaining Ledger Balances (`Trial Balance = ₹39,87,440`, `Temporary Opening = ₹0.00`).
4. **Stage 4 — November 2026 Transactions, Bank Reconciliation & Month-End Closing:** Chronological execution of Diary #1–#62, Bank Reconciliation (`23–27 Nov 2026`), Month-End accruals/prepaids/FX revaluation (`30-Nov-2026`), Pre/Post-Closing TB & P&L, Period Closing Voucher, and Accounts Freeze.
5. **Stage 5 — December Service Visits, GST Deliverables & Handover:** Two December 2026 `Machine Service Visit` records, GSTR-1 Excel, GSTR-2B Reconciliation, Draft GSTR-9 (Apr–Nov 2026), Cloudflare Tunnel deployment, and 2-page handover note.

## 4. Key Architectural & Project Decisions
- **Zero Core Modification:** Never modify `frappe`, `erpnext`, or `india_compliance` source files. All custom code lives in `parasan_erp` (branch `version-16`).
- **e-Invoice Readiness:** India Compliance e-Invoice is configured in **Disabled / Sandbox mode** (never hit live IRP); RCM self-invoice numbering (`RCMD/26-27/.####`, `RCMI/26-27/.####`) is active from Nov 2026, ready for 1 Jan 2027 switch-on.
- **No TDS in Trial:** TDS is explicitly excluded from this November 2026 trial.
- **No Asset Register in Trial:** Fixed assets (`Plant and Machinery`, `Office Equipment and Computers`) are carried as ledger totals only.

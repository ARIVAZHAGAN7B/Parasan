# Business Requirements Document (BRD) — Parasan Machineries Private Limited

**Document Version:** 1.0  
**Date:** 2026-12-22  
**Organization:** Parasan Machineries Private Limited (`PMPL`)  
**Address:** SF 118, SIDCO Industrial Estate, Coimbatore 641021, Tamil Nadu  
**GSTIN:** `33PMPCP0000K1ZM` | **Financial Year:** 01 April 2026 – 31 March 2027  
**Source:** `/home/arivu/southweave/parasan/Parasan Requirement Document.docx` and supporting workbooks.

---

## 1. Executive Summary
Parasan Machineries Private Limited (`PMPL`) is transitioning from fragmented legacy tools (legacy accounting software, Excel stock sheets, and manual production notebooks) to **ERPNext v16** with **India Compliance** and a dedicated custom app (`parasan_erp`). Before committing to full rollout, PMPL is conducting a structured trial using **Opening Balances as of 31 October 2026**, **November 2026 live operations** (62 diary events, bank reconciliation, month-end close, GST workings), and **two December 2026 post-sale service visits**.

## 2. Business Background
PMPL manufactures food processing machinery—principally **100 L Ribbon Blenders (`FG-MIX-100`)** and **3 m Belt Conveyors (`FG-CNV-030`)**—and sells spare parts (`SP-SEAL-KIT`, `SP-VFD-2HP`). Monthly reconciliation between accounting, stores, and shop-floor production has historically been manual and error-prone.

## 3. Business Objectives
1. Establish a single source of truth across Accounts, Inventory, Purchasing, Manufacturing, Sales, and Post-Sales Service.
2. Enforce role-based access controls and Director-level approvals on high-value purchases and discounted quotes.
3. Achieve full batch and serial number traceability from raw material receipt to finished machine dispatch and post-sale warranty service.
4. Automate GST compliance (CGST/SGST/IGST, LUT exports, RCM self-invoicing readiness, GSTR-1/2B/9 workings).
5. Validate ERPNext outputs (Trial Balance, P&L, Balance Sheet, BRS, Stock Valuation, GST) against Accountant Divya Shankar's manual November 2026 workings.

## 4. Current Business Processes (As-Is)
- **Accounts:** Legacy accounting software; manual GST summaries (Apr–Oct 2026 Excel); manual BRS.
- **Inventory:** Excel spreadsheets for raw materials, spares, batches, and serial numbers.
- **Production:** Supervisor's (Murugan P) handwritten notebook for material issues and finished machines.
- **Service:** WhatsApp messages for installation, service, and breakdown visits.

## 5. Proposed Business Processes (To-Be)
- Integrated ERPNext v16 workflows starting `01-Nov-2026` from verified `31-Oct-2026` opening balances.
- Standard ERPNext modules (Buying, Stock, Manufacturing, Selling, CRM, Accounts, India Compliance) augmented by `parasan_erp` for Service Visits, Machine Profit & RCM Registers, Custom Tax Invoice Print, Approvals, and Director Home Dashboard.

## 6. Stakeholders & User Roles
| Stakeholder | Role / Function | Access Scope | Restrictions |
| :--- | :--- | :--- | :--- |
| **Mr. Parasan** | Director | Approvals, `Parasan Home` KPIs, full visibility | None |
| **Divya Shankar** | Accountant | All Accounts, GST, Bank Recon, Month-end, Review Draft Service Bills | Cannot create/edit/submit/cancel Items, Item Prices, or BOMs |
| **Fathima Begum** | Store Keeper | Material Receipts, Issues, Dispatch, Stock Counts & Reports | **Must not** see buying rates, selling rates, amounts, or valuation rates |
| **Karthik Raman** | Sales Engineer | Enquiries (Leads), Quotations, Sales Orders | **Zero** access to Accounts, GL, or Payroll/Salary; cannot print >5% discount Quotes unapproved |
| **Murugan P** | Production Supervisor | Work Orders, Material Requests, BOM (read-only) | Production & material needs only |
| **Reviewer** | External Evaluator | Full read/audit access | Evaluation only |

## 7. Functional Requirements
1. **FR-01 Opening Position (`31-Oct-2026`):** Import Trial Balance (`₹39,87,440`), itemized open AR (`₹3,82,310` net including Sahya `₹40,000` advance and Al Noor `USD 1,200`), itemized open AP (`₹5,17,080` including Nordhafen `EUR 1,500`), and batch/serial-tracked Opening Stock (`₹5,79,080`). Leave `Temporary Opening` at `₹0.00`.
2. **FR-02 Master Data & Costing:** Enforce item-level valuation (FIFO, Moving Average, LIFO), FEFO/oldest-batch-first issue, serial tracking on machines and VFDs, minimum stock reorder alerts, and customer credit limits.
3. **FR-03 Purchasing & Landed Cost:** Support RFQ → Supplier Quotation comparison → PO → PR → PI. Capitalize freight, clearing, and customs duty (BCD+SWS) into stock cost; exclude recoverable GST from stock cost.
4. **FR-04 Manufacturing & Overhead Absorption:** Two-step issue to `Shop Floor` and manufacture to `Finished Goods Store`. Absorb `₹450/hr` labour & power (`₹2,700` per Blender, `₹1,800` per Conveyor) into `Production Overhead Absorbed - PMPL` (negative expense).
5. **FR-05 Sales, CRM & Exports:** Track Lead → Quotation → Sales Order → Delivery Note → Sales Invoice → Payment Entry, including lost-enquiry reasons. Support USD export invoices under LUT (`AD330426001234X`) at 0% GST.
6. **FR-06 Approvals:** Director approval required for POs `> ₹1,00,000` (incl. GST) before sending to supplier, and Quotations with `> 5%` line discount before printing/PDF.
7. **FR-07 Post-Sales Service (`Machine Service Visit`):** Track visits (`Planned` → `Visited` → `Closed`), auto-fetch machine/customer/sale date (supporting legacy serials like `PMB-0042`), lookup PIN via `api.postalpincode.in` (non-blocking fallback), compute 12-month warranty, issue parts stock on close, and auto-create Draft Sales Invoice (`parts + ₹1,500 + 18% GST`) if Out of Warranty.
8. **FR-08 Custom Reports & Print:** `Machine Profit` (per-serial revenue vs actual cost), `Reverse Charge Register` (30-day self-bill countdown + IRN column), `Parasan Tax Invoice` (1-page A4 domestic & export LUT), and `Parasan Home` dashboard (8 KPIs, monthly sales chart, 30-day Frankfurter USD/EUR chart).
9. **FR-09 Bank Recon & Month-End:** Reconcile `23–27 Nov 2026` bank statement (`₹6,41,916` bank vs `₹6,67,686` book), book missing entries, run prepaid/accrual/depreciation/FX revaluation (`30-Nov-2026`), close period, and freeze accounts up to `2026-11-30`.
10. **FR-10 GST Workings:** Produce Nov 2026 GSTR-1 Excel, GSTR-2B reconciliation (`₹72,655.20` claimable, `₹4,266.00` held, `₹8,825.32` RCM cash), and Draft GSTR-9 (Apr–Nov 2026).

## 8. Non-Functional Requirements
- **NFR-01 Upgradeability:** Zero edits to core `frappe`, `erpnext`, or `india_compliance`; all custom code in `parasan_erp` under Git.
- **NFR-02 Security:** Strong passwords for all 6 logins; HTTPS exposure via Cloudflare Tunnel (`cloudflared`).
- **NFR-03 Resilience:** External API calls (India Post PIN, Frankfurter FX) must timeout gracefully without blocking form saves.
- **NFR-04 Auditability:** Every financial/stock figure must drill down to source vouchers; cancellation impact must be explainable.

## 9. Business Rules Summary
- **Numbering:** Domestic SI `26-27/0220+`, Export SI `EXP/26-27/0015+`, Credit Note `CN/26-27/0001+`, Domestic Unregistered RCM `RCMD/26-27/0001+`, Import Service RCM `RCMI/26-27/0001+`.
- **e-Invoice:** Sandbox/Disabled in Nov 2026; ready for 1 Jan 2027 switch-on for RCM self-invoices.
- **RCM Self-Billing:** Required for unregistered domestic (`RM/2026/31`) and foreign service import (`CD-77120`); **not** required for registered GTA (`SLR/1187`).
- **FX Separation:** Realized FX Gain/Loss separate from Unrealized Month-End FX Gain/Loss.
- **Expense Caps & Splits:** Food capped at `₹650/trip`; Insurance (`₹24,000`) split `₹2,000` Nov / `₹22,000` Prepaid; Bank charges expensed in full (no GST ITC).

## 10. Operational Workflows, Approvals & Documents
*(Detailed in [flow.md](file:///home/arivu/southweave/apps/parasan_erp/flow.md) and [stage.md](file:///home/arivu/southweave/apps/parasan_erp/stage.md).)*

## 11. Accounting & Inventory Requirements
- **Accounting:** Trial Balance `31-Oct-2026` = `₹39,87,440`; `Temporary Opening` = `₹0.00`; Net Debtors `₹3,82,310`; Creditors `₹5,17,080`; Bank `₹8,42,650` (opening) → `₹6,67,686` (27 Nov book); Period Closing Voucher on `2026-11-30` moves P&L to `Reserves and Surplus - PMPL`.
- **Inventory:** Opening Stock `₹5,79,080` across 12 rows; `Stock Count 06-Nov-2026` variances posted to `Stock Adjustment - PMPL`; `KST/1611` freight `₹6,500` capitalized (`₹275/kg`); `NA-10442` duty+clearing `₹22,400` capitalized (`₹13,955/unit`).

## 12. Exception Scenarios
- Unknown GSTR-2B bill `PPK/455` (`₹10,856`) → Do not book; hold `₹1,656` ITC.
- Short-reported `ABH/941` (`₹69,608` bill vs `₹67,248` 2B) → Book full bill; hold `₹360` ITC.
- Missing `BHC/2291` in 2B (`₹14,750`) → Book bill & capitalize; hold `₹2,250` ITC.
- Legacy serial `PMB-0042` absent from Opening Stock → Manual entry on `Machine Service Visit`.
- Offline/invalid PIN API → Manual District/State entry allowed; failure logged.

## 13. Scope Exclusions & Constraints
- **Excluded:** TDS, Fixed Asset Register (itemized), live IRP e-Invoice submission, GSTR-1 portal filing.
- **Constraints:** `Machine Service Visit` Dec entries must not alter Nov 2026 numbers; `Accounts Frozen Upto = 2026-11-30` after close.

## 14. Assumptions Requiring Confirmation
See `context/known_issues.md` (`Q-01` through `Q-07`) and `IMPLEMENTATION_PLAN.md` (`D-01` through `D-06`).

## 15. Business Acceptance Criteria
1. All 6 user logins enforce exact role/field restrictions.
2. Opening Trial Balance = `₹39,87,440`, `Temporary Opening` = `₹0.00`.
3. Every November 2026 diary event (#1–#62), BRS (`₹6,41,916` ↔ `₹6,67,686`), and month-end closing reconciles with Divya's manual calculations.
4. `Machine Profit`, `Reverse Charge Register`, `Parasan Tax Invoice`, `Parasan Home`, and both Dec `Machine Service Visit` records work end-to-end.
5. GSTR-1, GSTR-2B (`₹72,655.20` claimable / `₹4,266.00` held / `₹8,825.32` RCM cash), and Draft GSTR-9 tie out to ERPNext ledgers.

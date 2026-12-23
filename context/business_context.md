# Business Context — Parasan Machineries Private Limited

**Last Updated:** 2026-12-22  
**Primary Sources:** `Parasan Requirement Document.docx`, `Parasan Masters.xlsx`, `Opening Balances 31-Oct-2026.xlsx`, `November Diary.xlsx`, `Stock Count 06-Nov-2026.xlsx`, `Supplier Bills/*.pdf`, `Kaveri Bank Statement 23-27 Nov 2026.csv`, `GSTR2B_112026.json`, `GST Summary April to October 2026.xlsx`.

---

## 1. Users & Access Boundaries
| User | Role | Responsibilities | Explicit Restrictions |
| :--- | :--- | :--- | :--- |
| **Mr. Parasan** | Director | Approvals (>₹1L PO, >5% Quote discount), close service visits, overall KPIs | Full access; lands on `Parasan Home` (`default_workspace = 'Parasan Home'` + `role_home_page` for `Director` → `parasan-home`) |
| **Divya Shankar** | Accounts | Accounts, GST, Banking, BRS, Month-end close, review draft service bills | **Cannot** create/edit/submit/cancel `Item`, `Item Price`, or `BOM` |
| **Fathima Begum** | Stores | Stock receipts, material issues, dispatch, stock count | **Cannot** see buying/selling rates, amounts, or valuation rates |
| **Karthik Raman** | Sales | Enquiries (Leads), Quotations, Sales Orders | **Zero** access to Accounts, GL, or Payroll/Salary; cannot print >5% discount Quotes before Director approval |
| **Murugan P** | Production | Work Orders, Material Requests, BOM (read-only) | Production & material needs only |
| **Reviewer** | Audit | Evaluation & audit | Full read/audit access |

## 2. Inventory & Costing Rules
- **Valuation Methods (Item-by-Item):**
  - `RM-SHT-304` (Batch, no expiry): **FIFO** (oldest batch issued first)
  - `RM-PNT-EPX` (Batch + Expiry): **FIFO** (oldest batch issued first)
  - `RM-MTR-2HP`, `RM-GBX-030` (Qty only): **Moving Average**
  - `RM-BLT-500` (Qty only): **LIFO** (latest cost out first)
  - `RM-BRG-6205`, `RM-FST-KIT`, `SP-SEAL-KIT` (Qty only): **FIFO**
  - `FG-MIX-100`, `FG-CNV-030`, `SP-VFD-2HP` (Serial No): **FIFO**
- **Warehouses:** `Raw Material Store - PMPL`, `Shop Floor - PMPL`, `Finished Goods Store - PMPL`, `Chennai Depot - PMPL`.
- **Minimum Stock Alerts:** `Stock Settings.auto_indent = 1`, `reorder_email_notify = 0`, `SystemSettings.enable_scheduler = 1`, and `Minimum Stock Material Request Alert` (`System Notification` on `Material Request` `Submit`) deliver in-app Desk alerts to `Director` (`parasan@parasanmachineries.in`) and `Parasan Stores` (`fathima@parasanmachineries.in`).
- **Physical Stock Count (`06-Nov-2026`):** Variances (both short and extra) booked at current valuation cost to `Stock Adjustment - PMPL`.

## 3. Purchasing, Landed Cost & RCM Rules
- **RFQ → Supplier Quotation → PO → PR → PI:** Side-by-side rate comparison; track Stock Received But Not Billed.
- **PO Approval:** `grand_total > ₹1,00,000` (incl. GST) requires Director approval before sending to supplier.
- **Landed Cost:** Freight, clearing, and customs duty (BCD + SWS) are capitalized into stock valuation via `Landed Cost Voucher` and must **not** remain in P&L. Recoverable GST (IGST/CGST/SGST) is **not** part of stock cost.
- **RCM Classification:**
  1. **Registered GTA (`SLR/1187`, Selvam Roadways, 5% RCM):** No self-invoice required (supplier is GST-registered). *Pending business confirmation (**WI-13**):* whether `Selvam Roadways` should also have `is_transporter = 1` for dispatch/e-Waybill `transporter` selection.
  2. **Unregistered Domestic Service (`RM/2026/31`, Adv. R. Meenakshi, 18% RCM):** Self-invoice `RCMD/26-27/0001` required within 30 days.
  3. **Import of Services (`CD-77120`, CloudDraft Software Inc., USA, 18% IGST RCM):** Self-invoice `RCMI/26-27/0001` required.
  - *Pending business confirmation (**WI-11**):* `Reverse Charge Register` receipt-date basis (`posting_date` vs `bill_date`) and post-self-bill `days_left` display (`"Raised"` vs `0`).

## 4. Manufacturing & Overhead Absorption
- **Two-Step Production:** Material is transferred from `Raw Material Store - PMPL` to `Shop Floor - PMPL`, then finished machines (`FG-MIX-100`, `FG-CNV-030`) are received into `Finished Goods Store - PMPL` with Serial Numbers (`PMB-0104..0106`, `PMC-0203..0204`).
- **Overhead Absorption:** Combined labour + power rate is **₹450/hr** (`FG-MIX-100`: 6 hrs = `₹2,700/unit`; `FG-CNV-030`: 4 hrs = `₹1,800/unit`). This must credit `Production Overhead Absorbed - PMPL` (appearing as a negative expense) because actual salaries and electricity are booked separately. (`Company.default_operating_cost_account = "Production Overhead Absorbed - PMPL"` configured per **WI-14**; GL verification pending Stage 4.)

## 5. Sales, Credit Control & Exports
- **Lead → Quotation → Sales Order → Delivery Note → Sales Invoice → Payment Entry.**
- **Credit Limits:** Enforced per customer (e.g., Thenmozhi `₹25,000`, Sri Vari `₹1,00,000`).
- **Quotation Approval:** Any line item with `discount_percentage > 5%` requires Director approval; printing/PDF is blocked until approved.
- **Exports (`Al Noor`, USD):** Zero GST under LUT (`AD330426001234X`), billed in USD, printed with LUT declaration.

## 6. Accounting, FX & Month-End Rules
- **GST:** 18% on all items; auto-select CGST+SGST (intra-state TN `33`) vs IGST (inter-state).
- **FX Ledgers:** Realized FX Gain/Loss (`Exchange Gain/Loss - PMPL`) strictly separated from Month-End Unrealized FX Gain/Loss (`Unrealized Exchange Gain/Loss - PMPL`).
- **Expenses:** Bank charges expensed in full (no GST credit). Tea/stationery → Miscellaneous. Travel food limit `₹650/trip` (Karthik's ₹1,000 food capped to ₹650 → ₹4,500 total). Insurance `₹24,000` split `₹2,000` Nov expense / `₹22,000` Prepaid Insurance.
- **Month-End (`30-Nov-2026`):** Pre-closing TB & P&L → `Period Closing Voucher` → `Accounts Frozen Upto = 2026-11-30` → Post-closing TB & P&L.

## 7. Service Visits (Post-Sale)
- **Warranty:** 12 months from dispatch/sale date (`visit_date <= add_months(sale_date, 12)`).
- **Stock & Billing:** Closing a visit (`Director` or `Accounts Manager` only, `work_done` mandatory) issues parts via `Stock Entry` (Material Issue) regardless of warranty. If `Out of Warranty`, creates a **Draft Sales Invoice** (parts at Standard Selling + `₹1,500` service charge + 18% GST) for Divya to review.

# Stage 1 Entries — Environment, Core Configuration & Customizations

**Last Updated:** 2026-12-22  
**Stage Status:** Partially Completed (`assess.localhost`)

---

## 1. Verified Created Records in `assess.localhost`

| DocType | Document Name / Identifier | Purpose / Scenario | Status | Standard / Custom |
| :--- | :--- | :--- | :--- | :--- |
| **Company** | `Parasan Machineries Private Limited` (`PMPL`) | Legal entity (`33PMPCP0000K1ZM`, INR, India); `default_operating_cost_account = 'Production Overhead Absorbed - PMPL'` (**WI-14**), Company Billing Address `Parasan Machineries Private Limited-Billing` (**WI-10**) | Created & Updated | Standard |
| **Account** | 105 Accounts (incl. `Production Overhead Absorbed - PMPL`, `Unrealized Exchange Gain/Loss - PMPL`, `Prepaid Insurance - PMPL`, `Kaveri Commercial Bank - Current A/c - PMPL`, `GST Payable - October 2026 - PMPL`, `Payroll Payable - PMPL`, `Expenses Included In Valuation - PMPL`) | Complete Chart of Accounts for PMPL | Created | Standard |
| **Sales Taxes and Charges Template** | `Output GST In-state - PMPL`, `Output GST Out-state - PMPL`, `Output GST RCM In-state - PMPL`, `Output GST RCM Out-state - PMPL` | Output GST 18% & RCM templates | Created | Standard (India Compliance) |
| **Purchase Taxes and Charges Template** | `Input GST In-state - PMPL`, `Input GST Out-state - PMPL`, `Input GST RCM In-state - PMPL`, `Input GST RCM Out-state - PMPL` | Input GST 18% & RCM templates | Created | Standard (India Compliance) |
| **User** | `parasan@parasanmachineries.in`, `divya@parasanmachineries.in`, `fathima@parasanmachineries.in`, `karthik@parasanmachineries.in`, `murugan@parasanmachineries.in` | 5 business user logins | Created | Standard |
| **Workflow** | `Quotation Approval`, `Purchase Order Approval`, `Machine Service Visit Workflow` | Approval & Service Visit lifecycle | Active (3) | Standard Workflow |
| **Property Setter** | `Sales Invoice-naming_series-*`, `Purchase Invoice-naming_series-*`, `disable_rounded_total`, `permlevel=1` (131 records) | Multi-series numbering & **WI-03** field-level rate/valuation confidentiality across PR/DN/SE/SR + child tables | Created | Standard |
| **Series (`tabSeries`)** | `26-27/` (`219`), `EXP/26-27/` (`14`), `CN/26-27/` (`0`) | Continue numbering from old software | Initialized | Standard |
| **Custom DocPerm** | `Item` (11), `Item Price` (4), `BOM` (11), `Stock Entry`, `Delivery Note`, `Purchase Receipt`, `Stock Reconciliation`, `Serial and Batch Bundle`, `Bin`, `Warehouse` | Role permission overrides including **WI-03** `permlevel=1` access (22 new + 2 existing `Stock Manager` records) and **WI-04** read-only restrictions for `Accounts Manager`/`Accounts User` on `Item`, `Item Price`, and `BOM` (`create`/`write`/`delete`/`submit`/`cancel` = `0`) | Created | Standard |
| **DocType** | `Machine Service Visit`, `Machine Service Visit Part`, `Machine Service Visit Photo` | Post-sales service & warranty register (supports ERPNext `Serial No` Link + `is_legacy_serial`/`legacy_serial_no` for pre-ERPNext machines like `PMB-0042` and manual `sale_date` fallback) | Created & Updated (WI-01 Resolved) | Custom (`parasan_erp`) |
| **Report** | `Machine Profit`, `Reverse Charge Register` | Per-serial profit & RCM 30-day register | Created | Custom (`parasan_erp`) |
| **Print Format** | `Parasan Tax Invoice` | A4 domestic & USD LUT export invoice | Created | Custom (`parasan_erp`) |
| **Page / Workspace** | `Parasan Home` (`parasan-home`) | Director KPI & Frankfurter FX dashboard | Created | Custom (`parasan_erp`) |
| **Doc Event Hook** | `Purchase Order.before_submit` (`parasan_erp/doc_events/purchase_order.py`) | Server-side Director approval enforcement for POs `> ₹1,00,000` (INR-normalized, workflow-verified) | Created & Registered (`WI-02` Resolved) | Custom (`parasan_erp`) |

## 2. Proposed / Missing Stage 1 Records (Not Yet Created)
| DocType | Proposed Identifier | Purpose | Status |
| :--- | :--- | :--- | :--- |
| **User** | `reviewer@parasanmachineries.in` | 6th login for external evaluator | Not Created (`WI-06`) |
| **Notification & Scheduler** | `Minimum Stock Material Request Alert` (`System Notification`) + `SystemSettings.enable_scheduler = 1` + `Stock Settings` (`auto_indent = 1`, `reorder_email_notify = 0`) | Auto Material Request & in-app Desk alert on min stock to `Director` & `Parasan Stores` (`WI-07` Resolved) | Created & Verified | Standard |

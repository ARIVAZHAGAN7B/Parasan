# Application Flow Documentation — Parasan ERPNext

**Last Updated:** 2026-12-22  
**Scope:** End-to-end business and system flows across Purchasing, Manufacturing, Sales, Post-Sales Service, Banking, Month-End, and GST.

---

## 1. Overall Business Process Map

```mermaid
flowchart LR
    subgraph Masters & Opening
        M[Masters CSV Import] --> OB[31-Oct-2026 Opening Balances]
    end
    subgraph Procure-to-Pay
        RFQ[Request for Quotation] --> SQ[Supplier Quotation]
        SQ --> PO[Purchase Order]
        PO -->|"> ₹1L: Director Approval"| PR[Purchase Receipt]
        PR --> PI[Purchase Invoice + LCV]
    end
    subgraph Plan-to-Produce
        WO[Work Order] --> SE_MT[Stock Entry: Material Transfer]
        SE_MT --> SE_MF[Stock Entry: Manufacture + Overhead]
    end
    subgraph Order-to-Cash
        LD[Lead / Enquiry] --> QTN[Quotation]
        QTN -->|">5% Disc: Director Approval"| SO[Sales Order]
        SO --> DN[Delivery Note]
        DN --> SI[Sales Invoice / Export LUT]
        SI --> PE[Payment Entry]
    end
    subgraph Post-Sales Service
        MSV[Machine Service Visit] -->|Close| SE_MI[Material Issue]
        MSV -->|"Out of Warranty"| SI_D[Draft Sales Invoice]
    end
    OB --> Procure-to-Pay
    OB --> Plan-to-Produce
    OB --> Order-to-Cash
    PI --> BRS[Bank Recon & Month-End Close]
    PE --> BRS
    SI --> GST[GSTR-1 / 2B / Draft GSTR-9]
    PI --> GST
```

---

## 2. Procure-to-Pay Workflow (Purchasing, Landed Cost & RCM)

1. **Initiation:** `Fathima` / `Murugan` identifies low stock (or Auto Material Request) → `Request for Quotation` sent to suppliers (`Kovai Steel`, `Nilgiri Steel`, `Bhavani Metals`).
2. **Comparison & Order:** `Supplier Quotation` rates compared side-by-side → `Purchase Order` created.
3. **Approval:** If `base_grand_total > ₹1,00,000`, `Purchase Order Approval` workflow routes to `Pending Director Approval`. `Mr. Parasan` (`Director`) approves.
4. **Receipt:** `Fathima` (`Parasan Stores`) creates `Purchase Receipt` into `Raw Material Store - PMPL` (assigning Batch `SHT-2611-C` or `PNT-2610-4` with expiry).
   - *Accounting:* Dr `Stock In Hand - PMPL`, Cr `Stock Received But Not Billed - PMPL`.
5. **Billing & Landed Cost:** `Divya` (`Accounts Manager`) creates `Purchase Invoice` from `Purchase Receipt` (and `Landed Cost Voucher` for Freight `SLR/1187` `₹6,500`, Customs BCD+SWS `₹9,900`, Clearing `BHC/2291` `₹12,500`).
   - *Accounting:* Reverses `Stock Received But Not Billed - PMPL`; capitalizes landed costs into `Stock In Hand - PMPL` via `Expenses Included In Valuation - PMPL`; books recoverable Input GST (`Input Tax CGST/SGST/IGST - PMPL`); books RCM Payable/Input if applicable.
6. **RCM Self-Invoice Branch:**
   - Registered GTA (`SLR/1187`): Normal PI with `Input GST RCM In-state - PMPL` (no self-bill).
   - Unregistered Domestic (`RM/2026/31`): PI with `RCMD/26-27/0001`.
   - Import of Service (`CD-77120`): PI with `RCMI/26-27/0001`.
7. **Exceptions:** Missing/mismatched GSTR-2B bills (`ABH/941` `₹360` diff, `BHC/2291` `₹2,250` missing) are booked in full for AP/valuation, while disputed ITC is held from claim.

---

## 3. Plan-to-Produce Workflow (Manufacturing & Overhead Absorption)

```mermaid
sequenceDiagram
    participant M as Murugan (Manufacturing User)
    participant S as Fathima (Parasan Stores)
    participant E as ERPNext Stock/GL
    M->>E: Create & Submit Work Order (FG-MIX-100 x3 / FG-CNV-030 x2)
    M->>E: Create Stock Entry (Material Transfer for Manufacture)
    S->>E: Issue RM from Raw Material Store (FIFO/LIFO/Avg) to Shop Floor
    M->>E: Create Stock Entry (Manufacture) with Serial Nos
    E->>E: Dr Finished Goods Store (RM + ₹2,700 or ₹1,800/unit)
    E->>E: Cr Shop Floor (RM) & Cr Production Overhead Absorbed - PMPL
```

1. **Initiation:** `Murugan P` creates `Work Order` against `BOM-FG-MIX-100-001` or `BOM-FG-CNV-030-001`.
2. **Material Transfer:** `Stock Entry` (`Material Transfer for Manufacture`) moves raw materials from `Raw Material Store - PMPL` to `Shop Floor - PMPL` (oldest batch first for `RM-SHT-304` and `RM-PNT-EPX`).
3. **Manufacture:** `Stock Entry` (`Manufacture`) receives finished machines (`PMB-0104..0106`, `PMC-0203..0204`) into `Finished Goods Store - PMPL`.
4. **Accounting & Stock:** Finished goods valuation = Raw Material cost + Operating cost (`₹450/hr` × 6 or 4 hrs). Operating cost credits `Production Overhead Absorbed - PMPL` (negative expense).

---

## 4. Order-to-Cash Workflow (CRM, Sales, Exports & Returns)

1. **Enquiry & Quote:** `Karthik` (`Sales User`) logs `Lead` (`Enquiries`) → creates `Quotation`.
2. **Discount Approval:** If any item has `discount_percentage > 5%` (or `rate < 0.95 * price_list_rate`), `Quotation Approval` routes to `Pending Director Approval`. Client + server hooks block PDF/Print until `Mr. Parasan` approves.
3. **Order & Dispatch:** `Sales Order` (checks Customer Credit Limit) → `Delivery Note` (assigns `Serial No`s) → `Sales Invoice` (`26-27/.####` domestic, `EXP/26-27/.####` USD export under LUT).
4. **Returns:** `Sales Invoice` (`is_return = 1`, series `CN/26-27/.####`, `update_stock = 1`) reverses revenue, GST, and restores stock.
5. **Payment:** `Payment Entry` (Receive) settles invoice(s), adjusts prior advances (`Sahya ₹40,000`), books `Write Off - PMPL` (`Malabar ₹350`), or records Realized FX Gain/Loss (`Al Noor`).

---

## 5. Post-Sales Service Workflow (`Machine Service Visit`)

```mermaid
stateDiagram-v2
    [*] --> Planned
    Planned --> Visited: Mark Visited (Technician / Divya / Director)
    Visited --> Closed: Close Visit (Director / Accounts Manager + work_done)
    Closed --> [*]: Material Issue SE + Draft SI (if Out of Warranty)
```

1. **Creation:** Technician/Sales logs `Machine Service Visit` (`Planned`). Entering `serial_no` fetches `item_code`, `item_name`, `customer`, `sale_date` (or manual entry for legacy `PMB-0042`). Entering `pincode` calls `api.postalpincode.in` (fallback to manual entry on error).
2. **Warranty Check:** `visit_date <= add_months(sale_date, 12)` → `In Warranty`, else `Out of Warranty`.
3. **Visit Execution:** Technician records `work_done`, `customer_remark`, `photos`, `parts_used` → `Visited`.
4. **Closure (`Closed`, `docstatus=1`):** Only `Director` or `Accounts Manager` can close; `work_done` required. `on_submit` idempotently creates & submits Material Issue `Stock Entry` (always if `parts_used` non-empty) and creates a **Draft** `Sales Invoice` (if `Out of Warranty`: parts + `₹1,500` service charge + 18% GST).

---

## 6. Banking, Month-End Close & GST Flow
1. **Bank Recon (`27-Nov-2026`):** Import/match `Kaveri Bank Statement 23-27 Nov 2026.csv`, book 3 missing entries (`₹354` bank charges, `₹11,800` Thenmozhi UPI, `₹412` sweep interest), reconcile `₹6,41,916` bank ↔ `₹6,67,686` book (unpresented chq `412302` `₹36,580`, uncleared chq `551200` `₹62,350`).
2. **Month-End (`30-Nov-2026`):** Post salary (`₹62,000`), depreciation (`₹12,500`), prepaid insurance split (`₹2,000` / `₹22,000`), `Exchange Rate Revaluation` (`USD=93.10`, `EUR=107.80` → `₹458.00` net unrealized FX loss). Export Pre-Closing TB/P&L → `Period Closing Voucher` → Freeze Accounts (`2026-11-30`) → Export Post-Closing TB/P&L.
3. **GST (`Dec 2026`):** Generate GSTR-1 Excel, GSTR-2B reconciliation (`₹72,655.20` claimable / `₹4,266.00` held / `₹8,825.32` RCM cash), and Draft GSTR-9 (Apr–Nov 2026).

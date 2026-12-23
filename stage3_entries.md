# Stage 3 Entries — Opening Balances (`31-Oct-2026`)

**Last Updated:** 2026-12-22  
**Stage Status:** **Not Started** (`0` records in `assess.localhost`)  
**Source:** `/home/arivu/southweave/parasan/2 Opening Balances/Opening Balances 31-Oct-2026.xlsx`

> All entries below are **Proposed (Yet to be Created)**. Actual ERPNext document IDs will be recorded after execution.

---

## Creation Sequence
1. **Opening Stock (`Stock Reconciliation` on `2026-10-31`)** — Total **₹5,79,080.00**
2. **Open Customer Bills (`Sales Invoice`, `is_opening = Yes`) + Sahya Advance (`Payment Entry`)** — Net Debtors **₹3,82,310.00**
3. **Open Supplier Bills (`Purchase Invoice`, `is_opening = Yes`)** — Total Creditors **₹5,17,080.00**
4. **Remaining Ledger Balances (`Journal Entry`, `voucher_type = Opening Entry` on `2026-10-31`)** — Trial Balance **₹39,87,440.00**, `Temporary Opening - PMPL = ₹0.00`

---

## 1. Proposed Opening Stock (`Stock Reconciliation`, Purpose: `Opening Stock`, Date: `2026-10-31`)
| Item Code | Warehouse | Batch / Serial Numbers | Expiry | Qty | Rate (INR) | Value (INR) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `RM-SHT-304` | `Raw Material Store - PMPL` | Batch `SHT-2608-A` | — | 120 Kg | 240.00 | 28,800.00 |
| `RM-SHT-304` | `Raw Material Store - PMPL` | Batch `SHT-2610-B` | — | 250 Kg | 252.00 | 63,000.00 |
| `RM-MTR-2HP` | `Raw Material Store - PMPL` | — | — | 12 Nos | 8,500.00 | 1,02,000.00 |
| `RM-GBX-030` | `Raw Material Store - PMPL` | — | — | 6 Nos | 11,200.00 | 67,200.00 |
| `RM-BRG-6205` | `Raw Material Store - PMPL` | — | — | 24 Nos | 145.00 | 3,480.00 |
| `RM-BLT-500` | `Raw Material Store - PMPL` | — | — | 60 Mtr | 620.00 | 37,200.00 |
| `RM-PNT-EPX` | `Raw Material Store - PMPL` | Batch `PNT-2609-1` | `2027-03-31` | 40 Ltr | 310.00 | 12,400.00 |
| `RM-FST-KIT` | `Raw Material Store - PMPL` | — | — | 50 Nos | 180.00 | 9,000.00 |
| `FG-MIX-100` | `Finished Goods Store - PMPL` | `PMB-0101`, `PMB-0102`, `PMB-0103` | — | 3 Nos | 37,500.00 | 1,12,500.00 |
| `FG-CNV-030` | `Finished Goods Store - PMPL` | `PMC-0201`, `PMC-0202` | — | 2 Nos | 33,000.00 | 66,000.00 |
| `SP-SEAL-KIT` | `Finished Goods Store - PMPL` | — | — | 30 Nos | 950.00 | 28,500.00 |
| `SP-VFD-2HP` | `Finished Goods Store - PMPL` | `VFD-7001`..`VFD-7005` | — | 5 Nos | 9,800.00 | 49,000.00 |
| **Total** | | | | | | **5,79,080.00** |

*Accounting Impact:* Dr `Stock In Hand - PMPL` ₹5,79,080 / Cr `Temporary Opening - PMPL` ₹5,79,080.

## 2. Proposed Open Customer Bills (`is_opening = Yes`) & Advance
| DocType | Customer | Reference / Bill No | Posting Date | Due Date | Currency & Rate | Amount (INR) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `Sales Invoice` | `Cauvery Agro Foods Private Limited` | `26-27/0187` | `2026-09-18` | `2026-10-18` | INR @ 1 | 84,960.00 |
| `Sales Invoice` | `Malabar Spice Works` | `26-27/0203` | `2026-10-05` | `2026-11-04` | INR @ 1 | 1,53,400.00 |
| `Sales Invoice` | `Deccan Bakes and Snacks Private Limited` | `26-27/0211` | `2026-10-14` | `2026-11-13` | INR @ 1 | 62,350.00 |
| `Sales Invoice` | `Al Noor Food Equipment Trading LLC` | `EXP/26-27/0014` | `2026-09-20` | `2026-11-04` | USD 1,200 @ 91.50 | 1,09,800.00 |
| `Sales Invoice` | `Thenmozhi Home Foods` | `26-27/0219` | `2026-10-28` | `2026-11-12` | INR @ 1 | 11,800.00 |
| `Payment Entry` | `Sahya Nutrients LLP` | `NEFT N301261187` (Advance) | `2026-10-29` | — | INR @ 1 | -40,000.00 |
| **Net Debtors** | | | | | | **3,82,310.00** |

## 3. Proposed Open Supplier Bills (`is_opening = Yes`)
| DocType | Supplier | Bill No | Bill Date | Due Date | Currency & Rate | Amount (INR) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `Purchase Invoice` | `Kovai Steel Traders` | `KST/1422` | `2026-10-12` | `2026-11-11` | INR @ 1 | 1,18,000.00 |
| `Purchase Invoice` | `Vindhya Motors and Drives Private Limited` | `VMD/26/0561` | `2026-10-25` | `2026-11-24` | INR @ 1 | 2,06,500.00 |
| `Purchase Invoice` | `Arul Bearings and Hardware` | `ABH/883` | `2026-10-20` | `2026-11-19` | INR @ 1 | 36,580.00 |
| `Purchase Invoice` | `Nordhafen Antriebe GmbH` | `NA-10381` | `2026-09-30` | `2026-11-14` | EUR 1,500 @ 104.00 | 1,56,000.00 |
| **Total Creditors** | | | | | | **5,17,080.00** |

## 4. Proposed Opening `Journal Entry` (`2026-10-31`, `Opening Entry`)
*Includes all non-Stock/non-AR/non-AP ledgers plus balancing offset to `Temporary Opening - PMPL` so that `Temporary Opening - PMPL` nets to **₹0.00** and Trial Balance totals **₹39,87,440.00**.*
- **Debits:** `Plants and Machineries - PMPL` (₹18,50,000), `Office Equipment - PMPL` (₹2,40,000), `Electricity Board Deposit - PMPL` (₹75,000), `Kaveri Commercial Bank - Current A/c - PMPL` (₹8,42,650), `Cash - PMPL` (₹18,400) + `Temporary Opening - PMPL` offset for AR/Stock/AP.
- **Credits:** `Accumulated Depreciations - PMPL` (₹6,20,000), `Shareholders Funds / Share Capital` (₹15,00,000), `Reserves and Surplus - PMPL` (₹7,13,760), `Term Loan - Kaveri Commercial Bank - PMPL` (₹5,40,000), `GST Payable - October 2026 - PMPL` (₹38,600), `Payroll Payable - PMPL` (₹58,000).

# Stage 4 Implementation Plan — November 2026 Transactions, Bank Reconciliation & Month-End Closing

**Last Updated:** 2026-12-22  
**Prerequisites:** Stage 1 (with `PO before_submit` & `Stock Settings` reorder alert), Stage 2 (Masters), **Stage 3 (`31-Oct-2026` Opening Balances)**

---

## 1. Stage 4 Business Objectives
1. Execute all **62 chronological November 2026 business events** (`November Diary.xlsx`) across Purchasing, Stores, Manufacturing, Sales, Exports, Returns, Expenses, and Treasury.
2. Enforce Director approval on high-value POs (`> ₹1,00,000`) and discounted Quotations (`> 5%`), and enforce customer credit limits.
3. Capitalize freight, clearing, and customs duty into inventory valuation (`Landed Cost Voucher`) without leaving them in P&L.
4. Absorb manufacturing labour & power (`₹450/hr`: `₹2,700` per Blender, `₹1,800` per Conveyor) into `Production Overhead Absorbed - PMPL`.
5. Reconcile `Kaveri Commercial Bank` (`23–27 Nov 2026`) from `₹6,41,916.00` bank closing to `₹6,67,686.00` book closing.
6. Close November 2026 (`30-Nov-2026`): post accruals, prepaid insurance split (`₹2,000` / `₹22,000`), `Exchange Rate Revaluation` (`-₹458.00` net unrealized FX loss), export Pre-Closing TB/P&L, submit `Period Closing Voucher`, freeze accounts (`2026-11-30`), and export Post-Closing TB/P&L.

## 2. Detailed Business Workflow & Execution Sequence
1. **Gate Check (`validate_stage4_prerequisites`):** Verify Stage 3 Opening Stock (`₹5,79,080`), Net AR (`₹3,82,310`), AP (`₹5,17,080`), Opening JE (`₹39,87,440`), and `Temporary Opening - PMPL = ₹0.00`.
2. **Week 1 (`02–07 Nov`):** Insurance (`₹24,000`), Nordhafen PO (`EUR 1,100`), Cash contra (`₹20,000`), Sahya SO, Steel RFQ/SQ/PO (`Kovai ₹1,54,580`), Cauvery SO, Oct Salary (`₹58,000`), Electricity (`₹18,450`), Vindhya PO (`₹1,05,020`), GreenHarvest Quote, `Stock Count 06-Nov-2026` Reconciliation, Cauvery DN/SI (`26-27/0220`), Malabar Receipt + `₹350` Write Off.
3. **Week 2 (`09–14 Nov`):** Kovai old bill payment, Vindhya PR/PI (`VMD/26/0644`), Kongu Masala Quote, Kovai PR/PI (`KST/1611`) + Selvam GTA PI (`SLR/1187`) + LCV (`₹275/kg`), Sahya Blender DN/SI (`26-27/0221`), Nordhafen Import PR/PI (`NA-10442` @ `106.50`) + Customs (`B/E 1123456`) + Blue Harbour (`BHC/2291`) + LCV (`₹13,955/unit`), Arul PO (`09-Nov`) + PR/PI (`ABH/941`), Cauvery NEFT (`₹1,50,000`), Adv. Meenakshi RCM PI (`RCMD/26-27/0001`), Karthik travel (`₹4,500`), Sri Vari VFD DN/SI, Work Order `3× FG-MIX-100` (`PMB-0104..0106`), Tea/Stationery (`₹1,240`).
4. **Week 3 (`16–21 Nov`):** Chennai Depot transfer (`5× SP-SEAL-KIT`), CloudDraft RCM PI (`RCMI/26-27/0001`), Sahya Seal Kit DN/SI, Arul Paint Return (`ABH/CN/27`), Counter Sale (`₹6,018`), Kongu Quote Lost, Al Noor Export (`EXP/26-27/0015`, LUT), Work Order `2× FG-CNV-030` (`PMC-0203..0204`), Oct GST Payment (`₹38,600`), Nordhafen `NA-10381` Payment (Realized FX Loss `₹4,800` + `₹590` bank charge), GreenHarvest Revised Quote & SO.
5. **Week 4 (`23–27 Nov`):** GreenHarvest Advance (`₹25,000`), Vindhya & Blue Harbour payments, Sahya 2-kit Credit Note (`CN/26-27/0001`), Meenakshi Chq `412301`, Cash deposit (`₹5,000`), Loan EMI (`₹36,200` + `₹8,800`), Karthik NEFT (`₹4,500`), Murugan expense (`₹2,300`), Sahya balance (`₹1,11,040` + `₹40,000` advance), Al Noor `EXP/26-27/0014` receipt (Realized FX Gain `₹1,740` + `₹750` charge), Arul Chq `412302` (`₹36,580`), Deccan Bakes Chq `551200` (`₹62,350`).
6. **Bank Reconciliation (`27-Nov-2026`):** Post 3 missing bank entries (`₹354`, `₹11,800`, `₹412`) and verify BRS (`₹6,41,916.00` bank ↔ `₹6,67,686.00` book).
7. **Month-End Close (`30-Nov-2026`):** Nov Salary (`₹62,000`), Depreciation (`₹12,500`), Prepaid Insurance split (`₹22,000` Prepaid / `₹2,000` Expense), `Exchange Rate Revaluation` (`-₹458.00`), Pre-Closing TB/P&L → `Period Closing Voucher` → `Accounts Frozen Upto = 2026-11-30` → Post-Closing TB/P&L.

## 3. Application Integration (`parasan_erp/parasan/stage4/`)
- **`reconciliation.py`:** Prerequisite gate check, BRS summary & live GL check, FX revaluation calculator, Prepaid insurance split calculator.
- **`gst_workings.py`:** GSTR-2B JSON vs Purchase Register reconciliation (`₹72,655.20` claimable, `₹4,266.00` held, `₹8,825.32` RCM cash) and Draft GSTR-9 (Apr–Nov 2026) aggregator.

## 4. Acceptance Criteria & Open Questions
- **Acceptance Criteria:** All 62 diary items posted on exact dates; BRS = `₹6,67,686.00`; FX Reval = `-₹458.00`; `Period Closing Voucher` submitted and books frozen up to `2026-11-30`.
- **Open Business Questions:** `Q-01` (`PPK/455`), `Q-02` (`ABH/941`), `Q-03` (`BHC/2291`), `Q-05` (Diary #61 Salary label), `Q-06` (`Stock Count 06-Nov-2026`).

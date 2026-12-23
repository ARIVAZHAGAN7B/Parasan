# AI Handover Guide — Parasan ERPNext Project

**Last Updated:** 2026-12-22  
**Read Order for New AI Sessions:**
1. `context/current_state.md` — Where the project stands right now.
2. `context/project_context.md` & `context/business_context.md` — Business rules and scope.
3. `wrong_implementaions.md` — Audited defects in Stage 1/2 (do not assume existing code is bug-free).
4. `stage.md` & `STAGE4_PLAN.md` — Stage-by-stage status and Stage 4 execution plan.

---

## 1. Environment Quick Reference
- **Bench:** `/home/arivu/southweave`
- **Python:** `/home/arivu/southweave/env/bin/python3`
- **Site:** `assess.localhost`
- **Custom App:** `/home/arivu/southweave/apps/parasan_erp` (branch `version-16`)
- **Source Files:** `/home/arivu/southweave/parasan/`

## 2. Critical Rules for Continuing Work
1. **Never** edit `apps/frappe`, `apps/erpnext`, or `apps/india_compliance`.
2. **Never** run tests (`bench run-tests`) and **never** write test code (`test_*.py`).
3. **Never** fabricate document IDs, GL balances, or results. Check `assess.localhost` directly.
4. **Opening Balances (Stage 3) MUST be posted before Stage 4 transactions** — `assess.localhost` currently has Masters only (`0` transactions).
5. **Update `context/current_state.md` and `context/change_log.md`** whenever any stage is executed or code is changed.
6. **Audit findings in `wrong_implementaions.md`** require explicit approval before fixing if they alter existing Stage 1/2 behavior.
7. **Post-Stage 3 BOM Cost Update (`WI-12`) & Stage 4 Overhead Verification (`WI-14`):** After Stage 3 Opening Stock (`Stock Reconciliation`) is posted, run standard `BOM.update_cost()` / `BOM Update Tool` on `BOM-FG-MIX-100-001` and `BOM-FG-CNV-030-001`. During Stage 4 Work Order execution, verify `Manufacture` Stock Entry GL credits `Production Overhead Absorbed - PMPL` (via `Company.default_operating_cost_account`).

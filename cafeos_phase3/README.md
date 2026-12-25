# CafeOS — Phase 03: Business Management

Phase 3 extends CafeOS Phase 2 with inventory, low-stock alerts, staff records, expense tracking and sales/expense analytics. Existing registration, menu, table links, customer ordering and kitchen workflows remain included.

## Run on macOS (VS Code)
Open this folder in VS Code and run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Open http://127.0.0.1:8000. API docs: http://127.0.0.1:8000/docs.

## Phase 3 modules
- Inventory: add/update/remove stock items, quantity, unit, unit cost and low-stock threshold.
- Low-stock warning: items at or below their configured threshold are labelled LOW STOCK.
- Staff: maintain employee name, role, phone and monthly salary information.
- Expenses: record and review expenses by category.
- Analytics: today and current-month sales, recorded expenses, order counts and estimated profit (sales minus recorded expenses).

## Upgrade from Phase 2
Back up your existing `cafeos.db` first. To retain café accounts, menu items, tables and orders, copy the Phase 2 `cafeos.db` into this Phase 3 folder before first launch. SQLAlchemy creates the new Phase 3 tables automatically. Do not overwrite your backup. If you do not have an existing database, register a new café account.

## Notes
- Keep `.venv` and `cafeos.db` private and out of public source control.
- Staff salary is stored as a reference field; payroll processing is not included.
- Inventory is tracked manually in this phase; order placement does not automatically deduct ingredients.
- Estimated profit is sales less expenses recorded in CafeOS; it is not a full accounting/tax report. Online payments, tax invoices, supplier purchase orders, payroll, and production deployment hardening are future work.

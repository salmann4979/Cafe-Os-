# CafeOS — Complete Unified Project

This is one combined CafeOS project, not separate phase folders. It brings together:
- Café registration and sign-in
- Menu management
- Tables and QR customer ordering
- Customer orders and kitchen display
- Inventory and low-stock warnings
- Staff management
- Expense tracking and analytics
- POS cart, discount/tax preview, and printable bill preview

## Run on macOS

```bash
cd ~/Downloads/CafeOS-Complete
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Open http://127.0.0.1:8000
API docs: http://127.0.0.1:8000/docs

## Important POS limitation
The included POS screen currently supports cart calculations and a printable bill preview only. It does not save counter sales, process payments, or create POS orders. The backend must be extended and tested before using it for live billing.

## Database
Local development uses SQLite (`cafeos.db` created by the app). Back up the database before replacing an existing project. For Vercel production, migrate to PostgreSQL; Vercel function local files are not persistent storage.

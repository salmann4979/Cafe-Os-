# CafeOS — Phase 02

Premium café operations starter by Vikastra Technologies. Phase 2 builds on Phase 1 and adds menu management, table setup, customer QR-menu ordering, and a kitchen order queue.

## Included
- Café registration/login and tenant-scoped workspace from Phase 1
- Menu item create, edit, delete, and availability toggle
- Table management with unique public menu links
- Customer-facing menu at `/c/{cafe_slug}`
- Public order placement with server-side item, availability, table, and price validation
- Orders dashboard and kitchen display with status changes: New → Preparing → Ready → Served (or Cancelled)
- SQLite persistence; each café's menu, tables, and orders are isolated by café ID

## Run on macOS
Open this folder in VS Code, then run in the integrated terminal:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Open `http://127.0.0.1:8000`. API documentation: `http://127.0.0.1:8000/docs`.

## First-use test
1. Register a café account.
2. Open **Menu** and add a few menu items with prices.
3. Open **Tables & QR** and add `Table 1`.
4. Copy the table menu link and open it in a private/incognito browser window (or another device).
5. Add items and place a test order.
6. Return to CafeOS → **Kitchen display** and update the order status.

## Notes
- The table link is QR-ready as a unique URL; use any trusted QR generator or print workflow to turn that URL into a physical QR sticker. Payment gateway integration, tax invoices, stock deduction, and production deployment hardening are not part of Phase 2.
- Keep the `.venv` folder and `cafeos.db` local; do not upload secrets or the database to a public repository.
- For an existing Phase 1 database, the new Phase 2 tables are created automatically on startup. Back up `cafeos.db` before upgrading.

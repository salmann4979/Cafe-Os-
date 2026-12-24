CafeOS Phase 4.1 – POS Starter Pack

IMPORTANT
This is a Phase 4.1 starter/patch pack, NOT a full replacement CafeOS project.
It does not include your cafeos.db or overwrite your existing Phase 3 files.
Keep your Phase 3 backup before applying any changes.

Included:
- pos_tab.js: POS user-interface module (menu search, category filtering, cart, quantity controls, tax/discount preview, cash/UPI choice and print receipt preview).
- INSTALL.txt: safe integration notes and required backend work.

The UI module is deliberately not wired to submit an order yet: your current Order schema has no payment/tax/discount fields and the current QR order endpoint is public-menu scoped. A safe production checkout requires a dedicated authenticated counter-order endpoint and a database migration. Do not take payments or mark UPI as paid based on a selection alone.

<<<<<<< HEAD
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
=======
# CafeOS — Phase 1: Foundation

A premium, responsive SaaS foundation for café operations by Vikastra Technologies.

## Included
- Premium responsive landing page and workspace preview
- Café owner registration and sign-in
- Private café workspace records (each café has its own tenant ID/slug)
- Password hashing using PBKDF2-HMAC-SHA256 (stdlib)
- Bearer-token sessions with 7-day expiry and logout
- SQLite database created automatically
- Health endpoint and authenticated dashboard endpoint

## Run locally (Mac / Windows / Linux)

```bash
cd cafeos-phase1
python3 -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open http://127.0.0.1:8000

API docs: http://127.0.0.1:8000/docs

## API endpoints
- `GET /api/health`
- `POST /api/auth/register` — `cafe_name`, `owner_name`, `email`, `password`
- `POST /api/auth/login` — `email`, `password`
- `GET /api/auth/me` — requires `Authorization: Bearer <token>`
- `POST /api/auth/logout` — requires bearer token
- `GET /api/dashboard` — requires bearer token

## Notes before production
This is Phase 1 starter software, not a production-hardened deployment. Before public launch add HTTPS, secure cookie-based auth or robust token rotation, rate limiting, email verification/password reset, database migrations, backups, audit logs, secrets management, automated tests, and a production database such as PostgreSQL. Tenant-scoped queries must remain enforced for every future module.

## Next phase
Phase 2 will add menu management, QR table ordering, order lifecycle, and the kitchen display system.
>>>>>>> 2c928cea9dba27234a01f6d840b8af0831759edd

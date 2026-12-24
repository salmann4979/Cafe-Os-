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

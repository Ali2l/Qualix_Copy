# Qualix Backend Multi‑Tenant Dev Reference

Last updated: 2025-08-13 13:42 (CEST)

This document summarizes the multi‑tenant backend design, local dev setup, seeding, auth bypass, and testing steps used to validate the Qualix backend.

## Overview
- __Model__: Database-per-tenant (DB-per-tenant)
- __Master DB__: `qualix`
- __Tenant DB name__: `<slug>_qualix` (e.g., `demo_qualix`)
- __Tenant registry__: `qualix.tenants` with `{ slug, name, db_name }`
- __Admin routes__: `/admin/*` use master DB and skip tenant lookup
- __Single Mongo client__: One shared `AsyncIOMotorClient` reused for all DBs

Key files:
- `app/db/tenant_router.py` — Motor client reuse, `get_master_db()`, `get_tenant_db()`, `get_tenant_db_from_request()`
- `app/middleware/tenant_context.py` — Resolves tenant, sets `request.state.tenant_info` (`{ tenant_id/slug, db_name }`)
- `app/main.py` — Middleware order, CORS setup, auth bypass in dev
- `scripts/setup_tenant_dbs.py` — Creates tenants and empty collections
- `scripts/seed_dummy_data.py` — Seeds realistic data for all tenants/collections

## Tenant resolution
- __Prod__: Map subdomain to tenant. Example: `<slug>.qualix.com` → `{ slug, db_name }` from `qualix.tenants`
- __Dev fallbacks (localhost)__: Tenant is taken from the first available source below:
  1) Header `X-Tenant-Slug` or `X-Tenant`
  2) Query param `?tenant=<slug>`
  3) Env var `DEV_DEFAULT_TENANT_SLUG`

On success, middleware sets `request.state.tenant_info` and attaches the tenant DB to the request via `tenant_router` helpers.

## Middleware order (important)
1) __TenantContextMiddleware__ — parses subdomain/dev headers, selects tenant, short-circuits `/admin/*` to master DB
2) __CORSMiddleware__ — ensures CORS on all responses; OPTIONS preflight handled and bypasses auth/tenant checks
3) __Auth middleware__ — respects `SKIP_AUTH=true` to inject a mock super_admin for local testing

## Environment (.env)
Recommended for local dev:
```
DEVELOPMENT_MODE=true
SKIP_AUTH=true
DEV_DEFAULT_TENANT_SLUG=demo
# Mongo (override as needed)
# MONGODB_URI=mongodb://localhost:27017
```
Notes:
- If not using Firebase in dev, `SKIP_AUTH=true` is enough for backend access. Frontend may still require login (client-side router guard).
- If Firebase is configured but keys are invalid, the backend will log an init error, but with `SKIP_AUTH=true` requests still work.

## Scripts
- __Initialize tenants/DBs__
  ```bash
  python3 scripts/setup_tenant_dbs.py
  # Seeds master. Creates tenants: tenant1, tenant2, demo
  # Creates empty collections in each tenant DB
  ```
- __Seed realistic dummy data__
  ```bash
  # Seed single tenant
  python3 scripts/seed_dummy_data.py --tenant demo --reset

  # Seed all tenants
  python3 scripts/seed_dummy_data.py --reset
  ```
Collections seeded per tenant: `projects`, `user_stories`, `generated_testcases`, `requests`, `sprint_mappings`, `users`.

## Running locally
```bash
python3 -m uvicorn app.main:app --reload
```
- CORS is configured for `http://localhost:3000` and `http://127.0.0.1:3000`.
- OPTIONS preflight returns 200 and bypasses auth and tenant checks.

## Verifying endpoints (examples)
- __Projects__
  ```bash
  curl -i -H "X-Tenant-Slug: demo" \
    "http://127.0.0.1:8000/api/v1/projects-simple/?limit=100"
  ```
  Note: some routes redirect to a trailing slash; use the path ending with `/` to avoid 307.

- __Dashboard metrics__
  ```bash
  curl -i -H "X-Tenant-Slug: demo" \
    "http://127.0.0.1:8000/api/v1/dashboard/metrics"
  ```

- __Dashboard releases__
  ```bash
  curl -i -H "X-Tenant-Slug: demo" \
    "http://127.0.0.1:8000/api/v1/dashboard/releases"
  ```

Expected demo counts after seeding:
- projects: 3
- user_stories: 2 (1 cleaned)
- generated_testcases: 2 (1 valid, 1 invalid)
- requests: 2
- sprint_mappings: 2
- users: 3 (includes a super_admin)

## Frontend notes
- `SKIP_AUTH=true` bypasses backend auth only. The frontend router may still require Firebase login.
- Options in dev:
  - Log in with your Firebase user to satisfy the frontend guard.
  - Or add a frontend dev flag (e.g., `REACT_APP_SKIP_AUTH=true`) to bypass client-side redirects.

## Troubleshooting
- __Python 3.9 union types__:
  - If you see `TypeError: unsupported operand type(s) for |: 'type' and 'NoneType'`, use `Optional[...]` instead of `|` in type hints (already applied in `scripts/seed_dummy_data.py`).
- __Trailing slash 307__:
  - Some routes redirect to a trailing slash variant; call the `/`-suffixed path directly to avoid redirects.
- __Firebase init error in dev__:
  - With `SKIP_AUTH=true`, the backend continues to serve requests even if Firebase credentials are not valid. The error is logged and can be ignored.

## Outstanding follow-ups
- Refactor any remaining legacy shared-DB usages (`get_database`, `mongodb`) in services and admin/test routes to use the tenant router pattern exclusively.
- Consider documenting frontend dev auth bypass toggle and wiring it into the router.

## Tenants created by setup script
```
tenant1 → tenant1_qualix
tenant2 → tenant2_qualix
demo    → demo_qualix
```

## Quick reference
- Start backend: `python3 -m uvicorn app.main:app --reload`
- Seed all tenants: `python3 scripts/seed_dummy_data.py --reset`
- Seed demo only: `python3 scripts/seed_dummy_data.py --tenant demo --reset`
- Default tenant in dev: set `DEV_DEFAULT_TENANT_SLUG=demo` in `.env`

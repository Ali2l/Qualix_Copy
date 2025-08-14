# Qualix Multi‑Tenant Auth, Super Admin, and Password Change/CORS Guide

This document captures the end‑to‑end changes and configuration for moving to Firebase‑only authentication, adding route guards, enabling the Super Admin tenant creation flow, and fixing CORS for the enforced password change process in a multi‑tenant environment.

## Overview
- Frontend uses Firebase exclusively (Keycloak paths removed).
- Guards protect routes by auth state, role, and approval claim.
- Super Admin can create tenants and set the initial admin password.
- Tenant Admin is forced to change password on first login.
- Backend CORS and middleware order fixed to support nip.io and production subdomains.
- Axios sends Firebase ID token and tenant slug for multi‑tenancy.

---

## Frontend

- **Firebase‑only Auth**
  - `AuthContext` exposes: `user`, `claims`, `token`, `login(email, password)`, `logout()`, `loading`.
  - Claims include: `role`, `tenant_id`, `approved`, and (initially) `require_password_change` for first‑time admin.
  - After password change completes, the app signs out and redirects to `/login` (required for claim refresh and security).

- **Guards**
  - `RequireAuth`: redirects unauthenticated users to `/login`.
  - `RequireRole`: checks `claims.role` (e.g., `super_admin`, `tenant_admin`, etc.).
  - `Approved` check: if `claims.approved !== true`, redirect to `/access-pending`.

- **Super Admin UI**
  - Sidebar surfaced with an Administration section.
  - Create Tenant page collects tenant info and initial admin password, shows onboarding URLs (local + prod).
  - Optional Tenants list page for visibility.

- **Password Change Flow**
  - File: `frontend/src/pages/auth/ChangePasswordPage.tsx`
  - Steps:
    1) Reauthenticate with current password (Firebase).
    2) Update password (Firebase).
    3) Call backend `POST /api/v1/auth/password-change/complete` to clear `require_password_change` claim.
    4) `logout()` and navigate to `/login`.

- **Axios Configuration**
  - File: `frontend/src/services/axiosConfig.ts`
  - Always attaches:
    - `Authorization: Bearer <idToken>` (Firebase ID token)
    - `X-Tenant-Slug: <slug>` derived from subdomain (or query param as fallback for local dev)
  - Works in dev (nip.io) and prod subdomains.

---

## Backend

### Routes
- File: `backend/app/routes/__init__.py`
  - Ensures all routers are registered, including `auth_api` so `/api/v1/auth/*` endpoints are exposed.
  - Password change completion endpoint: `POST /api/v1/auth/password-change/complete`.

### CORS and Middleware Order
- File: `backend/app/main.py`
- Key points:
  - **CORSMiddleware is outermost**: added after other middlewares so it always handles preflight and adds headers, even on early returns or errors.
  - **Base domains** are resolved from env and logged:
    - `LOCAL_BASE_DOMAINS` (or `LOCAL_BASE_DOMAIN`) defaults to `127.0.0.1.nip.io,qualix.local`
    - `PROD_BASE_DOMAINS` (or `PROD_BASE_DOMAIN`) defaults to `qualix.com`
    - `127.0.0.1.nip.io` is always included for local wildcard subdomains.
  - **Regex‑based origins** allow any depth of subdomains and optional ports:
    - Example regex (derived at runtime):
      ```
      ^https?://(?:[a-zA-Z0-9-]+\.)*(127\.0\.0\.1\.nip\.io|qualix\.local|qualix\.com)(?::\d+)?$
      ```
  - **CORS_ALLOW_ALL** is independent of environment:
    - If `CORS_ALLOW_ALL=true`, all http/https origins are allowed; `allow_credentials` is set to false per CORS spec.
    - Otherwise, `allow_credentials=true` and the regex restricts origins to configured domains.
  - Allowed methods: `GET, POST, PUT, DELETE, OPTIONS`. Allowed headers: `*`.
  - Logs show `CORS base domains` and `CORS allow_origin_regex` at startup.

### Tenant Context Middleware
- File: `backend/app/middleware/tenant_context.py`
- Responsibilities:
  - Extract `tenant_slug` from subdomain using the configured base domains.
  - Load tenant metadata from the master DB (`tenant_router`).
  - Attach `request.state.tenant_info` and `request.state.db`.
  - Skip validation for public endpoints and admin routes; pass through `OPTIONS`.
- Localhost/dev ergonomics:
  - For `localhost` or `127.0.0.1`, the middleware accepts `X-Tenant-Slug` (or `x-tenant`/`?tenant=`) as an override **even if** `DEVELOPMENT_MODE=false`.
  - As a last resort in dev mode (`DEVELOPMENT_MODE=true`), `DEV_DEFAULT_TENANT_SLUG` may be used.
- Error responses:
  - `400 Invalid or missing tenant` if slug cannot be resolved.
  - `404` if slug not found.
  - `500` if tenant config is invalid.

### Authentication
- File: `backend/app/middleware/auth_middleware.py` (used by `app.main`)
- Behavior:
  - If `SKIP_AUTH=true`, sets a dummy user context for testing.
  - Otherwise verifies Firebase ID token and populates `request.state.user` with claims.

### Password Change Completion Endpoint
- File: `backend/app/routes/auth_api.py`
- Behavior (conceptual):
  - Requires authentication.
  - Clears `require_password_change` from user’s custom claims in Firebase.
  - Returns updated claims.

---

## Environment Configuration

- Backend
  - `DEVELOPMENT_MODE` (true/false): affects dev fallbacks and logging.
  - `CORS_ALLOW_ALL` (true/false): allow any origin (credentials disabled). For troubleshooting only.
  - `LOCAL_BASE_DOMAINS`, `PROD_BASE_DOMAINS`: comma‑separated base domains for subdomain matching.
  - `DEV_DEFAULT_TENANT_SLUG`: optional fallback in dev.
  - `SKIP_AUTH` (true/false): bypass auth for testing only.
  - Firebase Admin for real users (Option B):
    - `GOOGLE_APPLICATION_CREDENTIALS` points to service account.
    - `FIREBASE_PROJECT_ID` must match frontend project.
    - Do not set `FIREBASE_AUTH_EMULATOR_HOST` when using real Firebase.

- Frontend
  - Firebase config: ensure prod creds and `REACT_APP_USE_FIREBASE_EMULATOR=false` for real users.
  - Axios base URL: see `frontend/src/services/axiosConfig.ts` for how baseURL is sourced (env or default). Adjust `.env.local` accordingly.

---

## DNS and Local Subdomains

- Local testing:
  - Preferred: `127.0.0.1.nip.io` allows wildcard subdomains without editing `/etc/hosts`.
    - Example tenant: `http://demo.127.0.0.1.nip.io:3000`
  - Alternative: add hosts entries, e.g., `127.0.0.1 demo.qualix.local`.
- Production: wildcard DNS (e.g., Route53) for `*.qualix.com`.
- If you see `DNS_PROBE_FINISHED_NXDOMAIN`, ensure your local domain choice matches configured onboarding URLs.

---

## Testing and Verification

- Preflight (CORS) check from nip.io origin:
  ```bash
  curl -i -X OPTIONS 'http://localhost:8000/api/v1/auth/password-change/complete' \
    -H 'Origin: http://demo.127.0.0.1.nip.io:3000' \
    -H 'Access-Control-Request-Method: POST' \
    -H 'Access-Control-Request-Headers: authorization, content-type, x-tenant-slug'
  ```
  Expected: `200 OK` with `access-control-allow-origin` set to the nip.io origin.

- Password change completion (replace `<ID_TOKEN>` and `<slug>`):
  ```bash
  curl -i 'http://localhost:8000/api/v1/auth/password-change/complete' \
    -X POST \
    -H 'Authorization: Bearer <ID_TOKEN>' \
    -H 'Origin: http://<slug>.127.0.0.1.nip.io:3000' \
    -H 'X-Tenant-Slug: <slug>'
  ```
  Expected: success and updated claims without `require_password_change`.

- Full Flow
  1) Super Admin creates tenant (initial admin password set).
  2) Tenant Admin logs in → sees enforced password change.
  3) Admin updates password → frontend calls backend completion endpoint.
  4) App signs out and redirects to `/login`.
  5) Admin logs in with new password → gains access to tenant portal.

---

## Troubleshooting

- **CORS errors**
  - Ensure backend restarted after changes. Check logs for `CORS base domains` and regex.
  - Temporarily set `CORS_ALLOW_ALL=true` to isolate issues (credentials will be disabled).

- **400 Invalid or missing tenant**
  - Verify the subdomain is correct and tenant exists in the master DB.
  - For `localhost`/`127.0.0.1`, send `X-Tenant-Slug: <slug>`; supported even if `DEVELOPMENT_MODE=false`.

- **401 Unauthorized**
  - Ensure the ID token is fresh (re-login) and target project matches backend Firebase Admin config.

---

## Security Notes

- Keep CORS restrictive in production; use allow‑all only for debugging.
- Enforce sign‑out and re‑login after password change to guarantee new tokens without the claim.
- Validate tenant slug and user claims on the backend for isolation.

---

## Summary of Key Files
- Backend
  - `backend/app/main.py` — App factory, CORS config, middleware ordering, logging.
  - `backend/app/middleware/tenant_context.py` — Tenant extraction, DB routing, localhost fallbacks.
  - `backend/app/middleware/auth_middleware.py` — Firebase token verification (or SKIP_AUTH for tests).
  - `backend/app/routes/__init__.py` — Registers routers including `auth_api`.
  - `backend/app/routes/auth_api.py` — Password change completion endpoint.
- Frontend
  - `frontend/src/pages/auth/ChangePasswordPage.tsx` — Enforced password change UX.
  - `frontend/src/services/axiosConfig.ts` — Axios auth and tenant headers.

---

## Operations

- Always restart backend after CORS or middleware changes:
  ```bash
  # macOS examples
  lsof -ti:8000 | xargs kill
  ./venv/bin/python -m uvicorn app.main:app --reload --port 8000
  ```

- For parallel testing, you can run a second instance on 8001:
  ```bash
  ./venv/bin/python -m uvicorn app.main:app --reload --port 8001
  ```

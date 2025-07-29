# 📚 Qualix Specification Prompts

Below is a full list of AI prompts to help implement Qualix step-by-step. Each spec provides full context, goals, structure, and expectations to generate production-quality code.

---

## 🟨 [Spec 1] Project Scaffolding & Folder Structure

**Goal:** Create a monorepo folder structure for Qualix with clean separation of backend and frontend layers.

**Prompt:**
```
Create a clean project folder structure for a full-stack SaaS app named `Qualix`, organized as a monorepo. It should contain:

- Backend: `backend/` using FastAPI (Python 3.11+) with subfolders:
  - `app/` with `main.py` entry point
  - `routes/` for API modules (e.g. projects, user stories, test cases, ai)
  - `models/` for Pydantic schemas
  - `services/` for business logic
  - `middleware/` for auth and role checks
  - `requirements.txt` listing FastAPI, Pydantic, Firebase Admin SDK, Uvicorn

- Frontend: `frontend/` using React 19.1.0 + TypeScript + Ant Design Pro
  - `src/` with:
    - `pages/` for views by route and role
    - `components/` for reusable elements
    - `services/` for API functions using Axios
    - `firebase.ts` for config
    - `App.tsx` for routing
  - `.env.example` for Firebase config vars
  - `package.json` for all required dependencies

- Add top-level `.gitignore` and `README.md` placeholder.
```

---

## 🟨 [Spec 2] Firebase Auth Integration (Frontend Only)

**Goal:** Implement Firebase Auth in the frontend to handle login, register, logout, and role claims.

**Prompt:**
```
Set up Firebase Authentication in the React frontend using TypeScript:

- Create a `firebase.ts` config file using environment variables
- Create `AuthProvider` context to wrap the app and expose:
  - `user`, `loading`, `login`, `register`, `logout`
  - fetch user's custom claims (e.g., role: 'qa_engineer') after login
- Implement protected routing with `RequireAuth` and `RequireRole` wrappers
- Create Ant Design-based login and register forms
- Store auth token in localStorage for API calls
- Redirect unauthenticated users to `/login`
```

---

## 🟨 [Spec 3] FastAPI Backend Skeleton

**Goal:** Scaffold the backend server and define the API structure.

**Prompt:**
```
Initialize a FastAPI backend in the `backend/app/` directory:

- Create `main.py` entry point that initializes FastAPI and enables CORS (localhost:3000)
- Create routers for:
  - `/projects`
  - `/user-stories`
  - `/test-cases`
  - `/generate-testcases`
- Create Pydantic models in `models/` for requests and responses
- Use dummy in-memory storage for now (Firebase Firestore will be added later)
- Add `requirements.txt` with fastapi, pydantic, firebase-admin, uvicorn, python-dotenv
```

---

## 🟨 [Spec 4] Firebase Token Validation (FastAPI)

**Goal:** Secure backend with Firebase JWT token verification.

**Prompt:**
```
Implement Firebase JWT token validation middleware in FastAPI:

- Install Firebase Admin SDK
- Use `Authorization: Bearer <token>` headers
- Decode token and validate it using Firebase Admin
- Extract `uid` and `role` from custom claims
- Store user info in `request.state.user`
- Reject invalid/expired tokens with 401
- Apply as a global dependency or route-level dependency
```

---

## 🟨 [Spec 5] Project CRUD API (FastAPI + Firestore)

**Goal:** Allow users to manage their QA projects.

**Prompt:**
```
Build a `/projects` module in FastAPI that connects to Firebase Firestore:

- Each document in `projects` has: id, name, description, status, created_by, tenant_id, created_at
- Support endpoints:
  - `GET /projects` → all for current tenant
  - `POST /projects` → create new
  - `PUT /projects/{id}` → update
  - `DELETE /projects/{id}` → archive
- Restrict access based on tenant (from JWT claims)
- Store documents under `projects/{project_id}` in Firestore
```

---

## 🟨 [Spec 6] Project Dashboard (Frontend)

**Goal:** Show a list of projects per tenant and allow managing them.

**Prompt:**
```
Create a dashboard page at `/projects` that lists the tenant’s projects:

- Fetch list from `/projects` backend
- Display using Ant Design `Table`
- Use Drawer modal for creating/editing projects
- Role restriction:
  - `project_manager`, `tenant_admin` can add/edit/delete
  - `qa_engineer` can view
  - `viewer` should not see this page
- Add project filter by name/status
```

---

## 🟨 [Spec 7] User Story CRUD Module

**Goal:** Allow adding user stories inside a selected project.

**Prompt:**
```
Add `/user-stories` route in backend with:
- Fields: id, project_id, title, description, status, created_by
- Add endpoints to:
  - Get all stories for a project
  - Add new story
  - Update story
  - Delete story
- Add basic validation with Pydantic

In frontend:
- Create story management tab inside each project page
- Show stories in `List` with inline edit/delete
- Allow adding new story using a form
```

---

## 🟨 [Spec 8] AI Test Case Generator Endpoint

**Goal:** Generate test cases using a local or mock LLM.

**Prompt:**
```
Create a FastAPI POST endpoint `/generate-testcases`:

- Accept input: user story object (title, description, etc.)
- Call a dummy function `generate_test_cases()` (mock AI for now)
- Return output: list of test cases with:
  - title, steps: [], expected_result
- Use Pydantic schemas for request and response
- Log inputs/outputs for debugging
```

---

## 🟨 [Spec 9] Test Case Review UI (Frontend)

**Goal:** Display generated test cases and allow QA to review them.

**Prompt:**
```
Create a test case review interface:

- Show a list of generated test cases grouped by user story
- For each test case, show:
  - Title
  - Steps (numbered)
  - Expected result
- Add buttons to approve/reject
- POST the decision to backend `/test-cases/{id}/status`
- Only QA engineers and PMs can approve/reject
```

---

## 🟨 [Spec 10] Role-Based UI Access Control

**Goal:** Enforce frontend role-specific UI and navigation.

**Prompt:**
```
Implement frontend RBAC for these roles:
- `super_admin`, `tenant_admin`, `project_manager`, `qa_engineer`, `viewer`

- Create `RequireRole` wrapper that takes an allowed role list
- On login, load role from Firebase custom claims
- Example routing logic:
  - `/admin` → super_admin only
  - `/projects` → all except viewer
  - `/generate` → qa_engineer+ only
  - `/review` → project_manager+ only

- Hide buttons and tabs if not allowed
- Redirect unauthorized users to `/403` page
```

---

Let me know if you'd like to:
- Add specs for test case versioning, comments, analytics
- Or convert these into separate files per spec for AI agents


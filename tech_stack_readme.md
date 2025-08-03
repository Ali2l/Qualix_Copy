# 🔧 Qualix — Tech Stack Overview

Qualix is built with a modern full-stack architecture using open-source technologies to ensure developer productivity, scalability, and clean modular design.

---

## 🖥️ Frontend Stack (React + TypeScript)

| Technology           | Purpose                                      |
|---------------------|----------------------------------------------|
| React 19.1.0        | Core UI library                              |
| TypeScript          | Type-safe component development              |
| Ant Design Pro      | UI component system & layout framework       |
| React Router DOM    | SPA routing                                  |
| Axios               | API requests with token interceptor support  |
| Tailwind CSS (optional) | Utility-first CSS styling (if needed)    |
| Firebase Auth SDK   | Auth session handling + token exchange       |
| React Testing Library | Component testing                          |

Frontend project lives under `/frontend`

---

## ⚙️ Backend Stack (FastAPI + Python)

| Technology        | Purpose                                         |
|------------------|-------------------------------------------------|
| FastAPI           | RESTful API server framework                    |
| Python 3.11+      | Backend programming language                    |
| Firebase Admin SDK| Token validation and Firestore client           |
| Pydantic          | Schema validation and type enforcement          |
| Uvicorn           | ASGI server for local + production              |
| python-dotenv     | Load `.env` secrets and configs                 |
| httpx             | Async HTTP client for backend API calls        |
| pytest            | Unit and async test coverage                    |
| python-jose       | JWT token handling and validation              |
| asyncio           | Async programming support                       |

Backend project lives under `/backend`

---

## 🔐 Authentication & Authorization

| Tool              | Purpose                                           |
|------------------|---------------------------------------------------|
| Firebase Auth     | JWT token-based login with email/password        |
| Firebase Custom Claims | Role-based access: `viewer`, `qa_engineer`, etc |
| Frontend Context  | React AuthContext for guarding components        |
| FastAPI Middleware| Secure backend using token decoding              |

---

## 🗃️ Database Layer (Hybrid: Firestore + MongoDB)

| Feature                 | Current State                                |
|-------------------------|----------------------------------------------|
| **Current Database**    | Firebase Firestore (all services use this) |
| **Migration Target**    | MongoDB (infrastructure ready, services need migration) |
| Document Structure      | `users/{id}`, `projects/{id}`, `user_stories/{id}`, `generated_testcases/{id}`, `requests/{id}` |
| Client SDKs             | Firebase Admin SDK (Python) + Web SDK (React) |
| Secure Access           | All queries filtered by `tenant_id` and role |
| Multi-tenant Isolation  | Strict tenant separation with role-based access |
| User Management         | Complete user lifecycle from registration to approval |
| **MongoDB Ready**       | Connection, indexes, and database classes implemented |

---

## 🤖 AI Integration (Test Case Generation)

| Module                | Purpose                                       |
|----------------------|-----------------------------------------------|
| FastAPI route `/generate-testcases` | Receives a user story and returns AI-generated test cases |
| Local LLM or OpenAI  | Pluggable — can be mocked, local, or remote   |
| Pydantic Schemas     | Defines format: title, steps, expected result |

---

## 🔄 Dev & Deployment Tools

| Tool            | Use Case                              |
|-----------------|----------------------------------------|
| Git + GitHub    | Source control                         |
| Docker (Planned)| Containerization for prod              |
| Postman         | API testing and sharing                |
| Vite/Webpack    | Frontend build tools (CRA fallback)   |
| Dotenv          | Env vars per service                   |
| Prettier + ESLint| Code formatting & linting             |

---

Let me know if you want this split into frontend/backend specific READMEs as well 📁


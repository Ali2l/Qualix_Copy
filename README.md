# 🧪 Qualix — Proof of Concept (PoC)

**Qualix** is a multi-tenant QA platform that helps teams generate, manage, and approve test cases using AI.

This is a fresh, minimal, scalable PoC implementation built from scratch — no shortcuts, no legacy bloat.

---

## 🚀 Stack Overview

| Layer     | Tech Stack                                 |
| --------- | ------------------------------------------ |
| Frontend  | React 19.1.0 + TypeScript + Ant Design Pro |
| Backend   | FastAPI + Python 3.11+                     |
| Auth      | Firebase Authentication                    |
| DB (PoC)  | Firebase Firestore / In-memory data        |
| AI Engine | Local LLM (via FastAPI)                    |

---

## 📂 Project Structure

```
qualix/
├── backend/                # FastAPI backend
│   ├── app/
│   │   ├── main.py         # Entry point
│   │   ├── routes/         # API routes (projects, stories, testcases)
│   │   ├── models/         # Pydantic schemas
│   │   └── services/       # Business logic (AI, validation)
│   └── requirements.txt    # Python dependencies
│
├── frontend/               # React + Ant Design Pro frontend
│   └── (coming soon)
│
└── README.md
```

---

## 🔑 Core Modules (PoC Phase)

| Module       | Description                                      |
| ------------ | ------------------------------------------------ |
| Auth         | Firebase login/register + RBAC via custom claims |
| Project CRUD | Create, update, delete QA projects per tenant    |
| User Stories | Add user stories inside each project             |
| Test Cases   | Generate test cases via AI and approve/reject    |
| AI Generator | `/generate-testcases` endpoint using LLM         |

---

## ⚙️ Backend Setup (FastAPI)

```bash
# Navigate to backend
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run FastAPI server
uvicorn app.main:app --reload --port 8000
```

> API will be available at: [http://localhost:8000](http://localhost:8000)\
> Swagger Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 🌐 Frontend Setup (React + AntD Pro)

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start dev server
npm start
```

> App runs on [http://localhost:3000](http://localhost:3000)\
> Make sure Firebase Auth is correctly initialized.

---

## 🔐 Firebase Configuration

Create a `.env` file in `frontend/`:

```env
REACT_APP_FIREBASE_API_KEY=your_firebase_key
REACT_APP_FIREBASE_AUTH_DOMAIN=your_project.firebaseapp.com
REACT_APP_FIREBASE_PROJECT_ID=your_project_id
REACT_APP_API_URL=http://localhost:8000
```

---

## 🤖 AI Test Generation (Backend)

The FastAPI backend will expose:

```http
POST /generate-testcases
```

Send a payload with user story content. The response will be a set of structured test cases (title, steps, expected result).

---

## 📌 Status

- ✅ Clean architecture defined
- ✅ Stack finalized
- 🔄 Firebase Auth integration in progress
- 🔄 Frontend scaffolding in progress
- 🔄 AI integration (local LLM or mock)

---

## 🧠 Developer Goals

This project is intentionally designed to:

- Be minimal, readable, and modern
- Build features incrementally, with clean boundaries
- Separate backend logic from frontend UI
- Use real auth and real data flows (no hardcoded hacks)

---

## 🛠 Todo (Next Steps)

-

---

Happy testing! 🚀\
**Qualix — Built right, from the start.**


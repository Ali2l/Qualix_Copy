# Technology Stack & Build System

## Frontend Stack
- **React 19.1.0** with TypeScript for type-safe development
- **Ant Design Pro** for UI components and layout framework
- **React Router DOM** for SPA routing
- **Axios** for API requests with token interceptor support
- **Firebase Auth SDK** for authentication session handling

## Backend Stack
- **FastAPI** as the RESTful API server framework
- **Python 3.11+** as the backend language
- **Firebase Admin SDK** for token validation and Firestore client
- **Pydantic** for schema validation and type enforcement
- **Uvicorn** as the ASGI server

## Database & Auth
- **Firebase Firestore** for NoSQL document storage
- **Firebase Authentication** with JWT tokens and custom claims for RBAC
- Document structure: `tenants/{id}`, `projects/{id}`, `user-stories/{id}`, `test-cases/{id}`

## AI Integration
- **Local LLM integration** via FastAPI `/generate-testcases` endpoint
- Pluggable architecture supporting local, remote, or mock AI services
- Structured output using Pydantic schemas

## Common Commands

### Backend Setup
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup
```bash
cd frontend
npm install
npm start
```

### Development URLs
- Backend API: http://localhost:8000
- Swagger Docs: http://localhost:8000/docs
- Frontend App: http://localhost:3000

## Code Quality
- Use **TypeScript** for all frontend code
- Follow **Pydantic** schemas for all API models
- Implement proper error handling and validation
- Use **async/await** patterns in Python
- Apply role-based access control at both frontend and backend levels
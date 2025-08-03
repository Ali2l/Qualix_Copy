---
inclusion: always
---

# Technology Stack & Development Environment

## Core Technologies

### Frontend Stack
- **React 19.1.0** with TypeScript - All components must use TypeScript
- **Ant Design Pro** - Use existing components, avoid custom UI implementations
- **React Router DOM** - Client-side routing with protected routes
- **Axios** - HTTP client with automatic JWT token injection
- **Firebase Auth SDK** - Session management and token refresh

### Backend Stack
- **FastAPI** - RESTful API with automatic OpenAPI documentation
- **Python 3.11+** - Use modern Python features (async/await, type hints)
- **Firebase Admin SDK** - JWT validation and Firestore operations
- **Pydantic v2** - Data validation and serialization for all API models
- **Uvicorn** - ASGI server for development and production

### Database Architecture
- **Firebase Firestore** - NoSQL document database with subcollections
- **MongoDB** - Alternative database implementation (migration in progress)
- Document paths: `tenants/{tenant_id}/projects/{project_id}/user-stories/{story_id}`
- Always include tenant isolation in queries

## Development Environment

### Required Ports
- Backend API: `http://localhost:8000`
- Frontend App: `http://localhost:3000`
- Swagger Docs: `http://localhost:8000/docs`

### Environment Setup Commands
```bash
# Backend
cd backend && python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt

# Frontend  
cd frontend && npm install

# Start services
uvicorn app.main:app --reload --port 8000  # Backend
npm start  # Frontend (from frontend/ directory)
```

## Code Standards & Patterns

### Python Backend Rules
- Use `async def` for all route handlers and service methods
- Import Pydantic models with `from pydantic import BaseModel`
- Validate all inputs with Pydantic schemas
- Use dependency injection pattern: `Depends(get_current_user)`
- Handle exceptions with FastAPI's `HTTPException`

### TypeScript Frontend Rules
- Use functional components with hooks (no class components)
- Import types explicitly: `import type { User } from './types'`
- Use Ant Design components instead of custom HTML elements
- Implement error boundaries for all page-level components
- Use React Query or similar for API state management

### Authentication Implementation
- JWT tokens stored in localStorage with automatic refresh
- Custom claims in Firebase tokens for role-based access
- Middleware validates tokens on every protected endpoint
- Frontend guards routes based on user roles

### AI Service Integration
- Use `/generate-testcases` endpoint for LLM integration
- Structure prompts with Pydantic schemas for consistent output
- Support multiple AI providers through service abstraction
- Always validate AI responses before storing in database
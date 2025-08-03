---
inclusion: always
---

# Project Structure & Architecture Guidelines

## File Organization Rules

### Backend Structure (`backend/app/`)
- **Routes**: Place in `routes/` with pattern `{domain}_routes.py` (e.g., `project_routes.py`)
- **Models**: Place in `models/` with pattern `{domain}.py` (e.g., `project.py`)
- **Services**: Place in `services/` with pattern `{domain}_service.py` or `mongodb_{domain}_service.py`
- **Middleware**: Auth and tenant isolation logic in `middleware/`

### Frontend Structure (`frontend/src/`)
- **Pages**: Organize by feature in `pages/{feature}/` (e.g., `pages/projects/`)
- **Components**: Reusable UI in `components/{category}/` (e.g., `components/auth/`)
- **Services**: API clients in `services/` with pattern `{domain}.ts`

## Code Organization Patterns

### Backend Service Layer
- Always separate business logic from route handlers
- Use dependency injection pattern for services
- Implement tenant isolation in all data services
- Follow pattern: Route → Service → Database

### Frontend Component Architecture
- Use role-based wrapper components (`RequireAuth`, `RequireRole`)
- Implement error boundaries for all major page components
- Separate API logic into service files, not components

## Naming Conventions (Strictly Enforce)

### Files & Directories
- **Python files**: `snake_case.py`
- **TypeScript files**: `PascalCase.tsx` for components, `camelCase.ts` for utilities
- **Directories**: `kebab-case` for all folders

### Code Identifiers
- **Python**: `snake_case` for variables, functions, and modules
- **TypeScript**: `camelCase` for variables/functions, `PascalCase` for components/types
- **API endpoints**: `/kebab-case` with plural nouns (e.g., `/user-stories`)

## Architecture Enforcement Rules

### Database Access
- **NEVER** access database directly from routes - always use services
- **ALWAYS** include tenant filtering in database queries
- Use MongoDB service pattern: `mongodb_{domain}_service.py`

### Authentication Flow
- JWT validation required on all protected endpoints
- Role checks must happen at both frontend (UI) and backend (data) levels
- Use Firebase custom claims for role information

### API Design Standards
- RESTful endpoints with consistent HTTP methods
- Pydantic models for all request/response schemas
- Structured error responses with proper status codes
- Include tenant context in all multi-tenant operations
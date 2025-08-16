---
inclusion: always
---

# Qualix Product Guidelines

Qualix is a multi-tenant QA platform for AI-powered test case generation and management. This is a clean, modern implementation with no legacy constraints.

## Critical Implementation Rules

### Multi-Tenancy (MANDATORY)
- **ALWAYS** include `tenant_id` filtering in database queries
- **NEVER** allow cross-tenant data access
- Use document path pattern: `tenants/{tenant_id}/projects/{project_id}/...`
- Validate tenant context in middleware before processing requests

### Role-Based Access Control
Available roles (enforce at both frontend and backend):
- `super_admin` - Platform-wide access
- `tenant_admin` - Organization management  
- `project_manager` - Project oversight, test case approval
- `qa_engineer` - Test case creation and validation
- `viewer` - Read-only access

**Rule**: Implement role checks in both UI (component visibility) and API (data filtering). Frontend-only role checks are insufficient.

### Authentication Flow
- Use Firebase JWT tokens with custom claims for roles
- Validate tokens on every protected endpoint
- Include tenant context in token claims
- Implement automatic token refresh in frontend

## Code Implementation Standards

### Backend (FastAPI + Python)
- Use `async def` for all route handlers and service methods
- Validate inputs with Pydantic v2 schemas
- Structure: Route → Service → Database (no direct DB access from routes)
- Return structured errors with proper HTTP status codes
- Use dependency injection: `Depends(get_current_user)`

### Frontend (React + TypeScript)
- Use functional components with hooks only
- Implement error boundaries for page-level components
- Use Ant Design components instead of custom HTML
- Separate API logic into service files
- Use role-based wrapper components (`RequireAuth`, `RequireRole`)

### AI Integration
- Use `/generate-testcases` endpoint for LLM operations
- Structure AI prompts with Pydantic schemas
- Always validate AI responses before database storage
- Support multiple AI providers through service abstraction

## Development Approach
- **Minimal Implementation**: Write only essential code, avoid over-engineering
- **Production Ready**: No mocks, hardcoded data, or shortcuts
- **Type Safety**: Use TypeScript and Pydantic for validation
- **Clean Separation**: Business logic in services, presentation in components
- **Incremental**: Build features with clear boundaries
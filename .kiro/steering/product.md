---
inclusion: always
---

# Product Overview & Development Guidelines

Qualix is a multi-tenant QA platform that helps teams generate, manage, and approve test cases using AI. This is a proof-of-concept implementation built from scratch with clean architecture and no legacy bloat.

## Core Features
- **Multi-tenant architecture** with role-based access control
- **AI-powered test case generation** from user stories
- **Project and user story management** with CRUD operations
- **Test case review and approval workflow**
- **Firebase authentication** with custom claims for roles

## User Roles & Access Control
- `super_admin`: Platform-wide access to all tenants
- `tenant_admin`: Organization-level management
- `project_manager`: Project oversight and test case approval
- `qa_engineer`: Test case creation and validation
- `viewer`: Read-only access for audit/compliance

**Implementation Rule**: Always enforce role-based access at both frontend (UI visibility) and backend (data filtering) levels. Never rely solely on frontend role checks.

## Development Philosophy
- **Clean Architecture**: Minimal, readable, and modern codebase with clear separation of concerns
- **Incremental Development**: Build features with clean boundaries and avoid over-engineering
- **Real Implementation**: Use actual auth flows and data persistence - no hardcoded mocks or shortcuts
- **Production Quality**: Write code that can scale and be maintained from day one
- **Type Safety**: Leverage TypeScript and Pydantic for compile-time validation

## Key Implementation Patterns
- **Tenant Isolation**: All database queries must include tenant filtering
- **Error Handling**: Use structured error responses with proper HTTP status codes
- **Validation**: Validate data at API boundaries using Pydantic schemas
- **Authentication**: JWT tokens with Firebase custom claims for role enforcement
- **API Design**: RESTful endpoints with consistent naming and response formats

## Code Quality Standards
- Use async/await patterns consistently in Python
- Implement proper error boundaries in React components
- Follow single responsibility principle in services and components
- Write self-documenting code with clear variable and function names
- Separate business logic from presentation logic
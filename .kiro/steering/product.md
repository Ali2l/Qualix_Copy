# Product Overview

Qualix is a multi-tenant QA platform that helps teams generate, manage, and approve test cases using AI. This is a proof-of-concept implementation built from scratch with clean architecture and no legacy bloat.

## Core Features
- **Multi-tenant architecture** with role-based access control
- **AI-powered test case generation** from user stories
- **Project and user story management** with CRUD operations
- **Test case review and approval workflow**
- **Firebase authentication** with custom claims for roles

## User Roles
- `super_admin`: Platform-wide access to all tenants
- `tenant_admin`: Organization-level management
- `project_manager`: Project oversight and test case approval
- `qa_engineer`: Test case creation and validation
- `viewer`: Read-only access for audit/compliance

## Development Philosophy
- Minimal, readable, and modern codebase
- Incremental feature development with clean boundaries
- Separation of backend logic from frontend UI
- Real auth and data flows (no hardcoded hacks)
- Production-quality code from the start
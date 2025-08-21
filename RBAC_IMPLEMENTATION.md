# RBAC Implementation Guide

## Overview

This document outlines the comprehensive Role-Based Access Control (RBAC) implementation for the Qualix platform, covering both backend and frontend security measures.

## Role Hierarchy

The system implements a 5-tier role hierarchy:

1. **viewer** (Level 1) - Read-only access
2. **qa_engineer** (Level 2) - Test case generation and approval
3. **project_manager** (Level 3) - Project and story management
4. **tenant_admin** (Level 4) - Tenant-level administration
5. **super_admin** (Level 5) - System-wide administration

## Backend Implementation

### Permission Matrix

The `PermissionMatrix` class in `/backend/app/middleware/authorization.py` defines granular permissions:

#### Test Case Permissions
- `TESTCASE_READ` - View test cases
- `TESTCASE_CREATE` - Create new test cases
- `TESTCASE_EDIT` - Modify existing test cases
- `TESTCASE_DELETE` - Remove test cases
- `TESTCASE_GENERATE` - AI-powered test generation
- `TESTCASE_APPROVE` - Approve test cases for execution
- `TESTCASE_REJECT` - Reject test cases

#### User Story Permissions
- `USERSTORY_READ` - View user stories
- `USERSTORY_CREATE` - Create user stories
- `USERSTORY_EDIT` - Modify user stories
- `USERSTORY_DELETE` - Remove user stories

#### Project Permissions
- `PROJECT_READ` - View projects
- `PROJECT_CREATE` - Create new projects
- `PROJECT_EDIT` - Modify project details
- `PROJECT_DELETE` - Remove projects

#### User Management Permissions
- `USER_READ` - View user lists
- `USER_CREATE` - Create new users
- `USER_EDIT` - Modify user details
- `USER_DELETE` - Remove users
- `USER_INVITE` - Send user invitations

#### Integration Permissions
- `INTEGRATION_READ` - View integrations
- `INTEGRATION_CREATE` - Set up new integrations
- `INTEGRATION_EDIT` - Modify integration settings
- `INTEGRATION_DELETE` - Remove integrations

#### Settings Permissions
- `SETTINGS_READ` - View system settings
- `SETTINGS_EDIT` - Modify system configuration

#### Tenant Management Permissions
- `TENANT_READ` - View tenant information
- `TENANT_CREATE` - Create new tenants
- `TENANT_EDIT` - Modify tenant settings
- `TENANT_DELETE` - Remove tenants

#### System Permissions
- `SYSTEM_BACKUP` - Perform system backups
- `SYSTEM_RESTORE` - Restore from backups
- `AUDIT_LOGS` - Access audit trail
- `DASHBOARD_VIEW` - Access dashboard

### Security Decorators

#### @require_permission(permission)
Enforces specific permission requirements on API endpoints:

```python
@router.get("/test-cases")
@require_permission("TESTCASE_READ")
async def get_test_cases(request: Request):
    # Only users with TESTCASE_READ permission can access
    pass
```

#### @require_role(minimum_role)
Enforces minimum role requirements:

```python
@router.get("/admin/users")
@require_role("tenant_admin")
async def admin_endpoint(request: Request):
    # Only tenant_admin or higher can access
    pass
```

#### @require_any_role([roles])
Allows access for any of the specified roles:

```python
@router.post("/approve")
@require_any_role(["qa_engineer", "project_manager"])
async def approve_action(request: Request):
    # QA engineers or project managers can access
    pass
```

#### @require_tenant_context
Validates tenant isolation:

```python
@router.get("/tenant-data")
@require_tenant_context
async def get_tenant_data(request: Request):
    # Ensures users only access their tenant's data
    pass
```

### Resource Access Validation

The `validate_resource_access()` function enforces:
- Tenant isolation (users only access their tenant's resources)
- Super admin bypass for cross-tenant access
- Permission-based resource filtering
- Audit logging for access attempts

### API Protection Coverage

The following endpoints have been protected:

#### Test Cases API (`/api/v1/test-cases`)
- `GET /` - Requires `TESTCASE_READ`
- Additional CRUD operations protected with respective permissions

#### Users API (`/api/v1/users`)
- `GET /` - Requires `USER_READ`
- `GET /pending` - Requires `USER_READ`
- Tenant isolation enforced

#### Settings API (`/api/settings`)
- `GET /` - Requires `SETTINGS_READ`
- Tenant context validation applied

## Frontend Implementation

### RBAC Utilities (`/frontend/src/utils/rbac.ts`)

#### PermissionMatrix Class
Frontend mirror of backend permission system with methods:
- `hasPermission(role, permission)` - Check specific permissions
- `getRolePermissions(role)` - Get all role permissions
- `getUserCapabilities(role)` - Get user capability flags

#### RBACUtils Class
Utility functions for:
- Route access checking
- Menu item filtering
- Action state management
- Tenant isolation validation

### Route Guards (`/frontend/src/components/guards/RouteGuard.tsx`)

#### RouteGuard Component
Protects routes based on:
- User authentication status
- Required permissions
- Minimum role requirements
- Route-specific access rules

#### Specialized Guards
- `PermissionGuard` - Permission-based protection
- `RoleGuard` - Role-based protection
- `TenantGuard` - Tenant isolation protection

### Component-Level Permissions

#### PermissionWrapper (`/frontend/src/components/permissions/PermissionWrapper.tsx`)
Conditional rendering based on permissions:

```tsx
<PermissionWrapper permission="USER_CREATE">
  <Button>Add User</Button>
</PermissionWrapper>
```

#### PermissionButton
Button component with built-in permission checking:

```tsx
<PermissionButton 
  permission="TESTCASE_DELETE" 
  onClick={handleDelete}
>
  Delete Test Case
</PermissionButton>
```

### Navigation Menu Integration

The sidebar navigation automatically filters menu items based on user permissions:
- Dashboard - Visible to all authenticated users
- Test Cases - Requires `TESTCASE_READ`
- Projects - Requires `PROJECT_READ`
- Users - Requires `USER_READ`
- Settings - Requires `SETTINGS_READ`
- Audit Logs - Requires `AUDIT_LOGS`

## Testing

### Unit Tests (`/backend/tests/test_rbac_authorization.py`)
Comprehensive test coverage for:
- Permission matrix validation
- Role hierarchy verification
- Decorator functionality
- Access control enforcement

### Integration Tests (`/backend/tests/test_rbac_integration.py`)
End-to-end testing of:
- API endpoint protection
- Role-based access scenarios
- Cross-tenant access prevention
- Error handling and logging

## Security Features

### Tenant Isolation
- Users can only access resources within their tenant
- Super admins can access cross-tenant resources
- 404 errors for cross-tenant attempts (prevents information disclosure)

### Audit Logging
All authorization events are logged with:
- User ID and role
- Action attempted
- Resource accessed
- Success/failure status
- Reason for denial

### Error Handling
- 403 Forbidden for insufficient permissions
- 404 Not Found for cross-tenant access attempts
- 500 Internal Server Error for system failures
- Graceful degradation for UI components

## Role Permissions Summary

| Feature | Viewer | QA Engineer | Project Manager | Tenant Admin | Super Admin |
|---------|---------|-------------|-----------------|--------------|-------------|
| View Test Cases | ✓ | ✓ | ✓ | ✓ | ✓ |
| Create Test Cases | ✗ | ✓ | ✓ | ✓ | ✓ |
| Generate Test Cases | ✗ | ✓ | ✓ | ✓ | ✓ |
| Approve Test Cases | ✗ | ✓ | ✓ | ✓ | ✓ |
| Manage Projects | ✗ | ✗ | ✓ | ✓ | ✓ |
| Manage User Stories | ✗ | ✗ | ✓ | ✓ | ✓ |
| Manage Users | ✗ | ✗ | ✗ | ✓ | ✓ |
| Manage Integrations | ✗ | ✗ | ✗ | ✓ | ✓ |
| Access Settings | ✗ | ✗ | ✗ | ✓ | ✓ |
| View Audit Logs | ✗ | ✗ | ✗ | ✓ | ✓ |
| Manage Tenants | ✗ | ✗ | ✗ | ✗ | ✓ |
| System Operations | ✗ | ✗ | ✗ | ✗ | ✓ |

## Implementation Status

### ✅ Completed
- Backend permission matrix and role hierarchy
- Authorization decorators and middleware
- API endpoint protection
- Frontend RBAC utilities
- Route guards and component wrappers
- Unit and integration tests
- Comprehensive documentation

### 🔄 In Progress
- Fine-tuning TypeScript interfaces for auth context
- Component-level permission integration in existing pages

### 📋 Recommended Next Steps
1. Update auth context interface to match RBAC expectations
2. Apply permission wrappers to all UI components
3. Run end-to-end tests across all role scenarios
4. Perform security audit and penetration testing
5. Update user training documentation

## Usage Examples

### Backend API Protection
```python
@router.post("/test-cases/generate")
@require_permission("TESTCASE_GENERATE")
@require_tenant_context
async def generate_test_cases(request: Request):
    # Only qa_engineer+ with TESTCASE_GENERATE permission
    pass
```

### Frontend Route Protection
```tsx
<Route 
  path="/admin/users" 
  element={
    <RouteGuard requiredPermission="USER_READ">
      <UsersPage />
    </RouteGuard>
  } 
/>
```

### Component Permission Checking
```tsx
const { hasPermission } = usePermissions(user.role);

return (
  <div>
    {hasPermission('TESTCASE_CREATE') && (
      <Button onClick={handleCreate}>Add Test Case</Button>
    )}
  </div>
);
```

## Security Considerations

1. **Principle of Least Privilege** - Users have minimum permissions required
2. **Defense in Depth** - Multiple layers of protection (API + UI)
3. **Tenant Isolation** - Strict separation of tenant data
4. **Audit Trail** - Complete logging of access attempts
5. **Graceful Degradation** - UI hides/disables unauthorized actions
6. **Secure Defaults** - Default deny policy for undefined permissions

This RBAC implementation provides enterprise-grade security for the Qualix platform while maintaining usability and performance.

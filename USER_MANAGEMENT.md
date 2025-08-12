# 👥 User Management & Role-Based Access Control

Qualix implements a comprehensive user management system with approval workflows, role assignments, and request handling. This document outlines the complete user lifecycle, role-based access control (RBAC), and administrative features.

## 🔄 User Registration & Approval Flow

### 1. User Registration
- New users sign up through the frontend signup form (`/signup`)
- User provides: display name, email, password, and password confirmation
- Firebase Authentication creates the user account
- User profile is created in Firestore with `status: "pending"` and `role: "pending"`
- User is immediately signed out and cannot login until approved

### 2. Admin Review Process
- Super admins can access the Requests Management page (`/requests`)
- Pending users appear in the "User Approvals" tab
- Admins can view user details including email, display name, and registration date
- Two actions available: **Approve** or **Reject**

### 3. User Approval
- Admin selects a role for the user (qa_engineer, project_manager, tenant_admin, viewer)
- Upon approval:
  - User status changes to "approved" in Firestore
  - Firebase custom claims are set automatically with the assigned role
  - User can now login and access features based on their role
  - Approval timestamp and approver information is recorded

### 4. User Rejection
- Admin can reject user registration
- User status changes to "rejected" in Firestore
- User cannot login and must contact administrator for reconsideration

## 🛡️ Role-Based Access Control

### Supported Roles

| Role            | Description                                      | Tenant-Specific | Hierarchy Level |
|-----------------|--------------------------------------------------|-----------------|------------------|
| `super_admin`   | Has platform-wide access to all tenants and users | ❌ (Global role) | 4 (Highest) |
| `tenant_admin`  | Manages organization-level settings, users, projects | ✅ | 3 |
| `project_manager` | Oversees one or more projects, handles assignments | ✅ | 2 |
| `qa_engineer`   | Writes and validates test cases                  | ✅ | 1 |
| `viewer`        | Read-only access for audit, compliance, or demo  | ✅ | 0 (Lowest) |

### Permissions Matrix

| Feature                          | super_admin | tenant_admin | project_manager | qa_engineer | viewer |
|----------------------------------|-------------|--------------|----------------|------------|--------|
| Dashboard access                 | ✅          | ✅           | ✅              | ✅         | ✅     |
| View global tenant list          | ✅          | ❌           | ❌              | ❌         | ❌     |
| Create/manage tenants            | ✅          | ❌           | ❌              | ❌         | ❌     |
| Manage user registrations        | ✅          | ❌           | ❌              | ❌         | ❌     |
| Approve/reject user accounts     | ✅          | ❌           | ❌              | ❌         | ❌     |
| Set Firebase custom claims       | ✅          | ❌           | ❌              | ❌         | ❌     |
| View pending users               | ✅          | ❌           | ❌              | ❌         | ❌     |
| Manage access requests           | ✅          | ❌           | ❌              | ❌         | ❌     |
| View requests management page    | ✅          | ❌           | ❌              | ❌         | ❌     |
| User approval page access        | ✅          | ❌           | ❌              | ❌         | ❌     |
| Create/manage users              | ✅          | ✅           | ❌              | ❌         | ❌     |
| View project list (tenant)       | ✅          | ✅           | ✅              | ✅         | ✅     |
| Project selection and viewing    | ✅          | ✅           | ✅              | ✅         | ✅     |
| Generate test cases              | ✅          | ✅           | ✅              | ✅         | ❌     |
| View user stories                | ✅          | ✅           | ✅              | ✅         | ✅     |
| Create/edit/delete user stories  | ✅          | ✅           | ✅              | ✅         | ❌     |
| API test page access             | ✅          | ✅           | ❌              | ❌         | ❌     |
| Generate AI test cases           | ✅          | ✅           | ✅              | ✅         | ❌     |
| Approve/reject test cases        | ✅          | ✅           | ✅              | ❌         | ❌     |
| View generated test cases       | ✅          | ✅           | ✅              | ✅         | ✅     |
| Comment on test cases           | ✅          | ✅           | ✅              | ✅         | ❌     |
| Access analytics dashboard      | ✅          | ✅            | ✅               | ❌           | ❌     |
| View dashboard metrics          | ✅          | ✅            | ✅               | ❌           | ❌     |
| Filter dashboard by project     | ✅          | ✅            | ✅               | ❌           | ❌     |

### UI Navigation Behavior

- **super_admin**: Has access to `/admin`, `/requests`, `/dashboard`, global user management, and all tenant data.
- **tenant_admin**: Sees `/projects`, `/users`, `/dashboard`, and all test data within their tenant.
- **project_manager**: Has access to test case approval workflows, `/dashboard`, and project management.
- **qa_engineer**: Can add user stories, generate test cases, comment, and view project data.
- **viewer**: Can only view lists (projects, user stories, test cases), no buttons to generate, approve, or manage will appear.

### Role Assignment
- Only super admins can assign roles to users
- Roles are stored as Firebase custom claims for secure validation
- Role changes require super admin privileges
- Each user belongs to a specific tenant (multi-tenant isolation)

## 📋 Request Management System

### Access Requests
- Users can submit access requests for role changes or additional permissions
- Requests include: requester information, requested role, and justification
- All requests are tracked with timestamps and status updates

### Request Statuses
- **pending**: Awaiting admin review
- **approved**: Request has been approved and processed
- **rejected**: Request has been denied

### Admin Dashboard
The Requests Management page provides:
- **User Approvals Tab**: Pending user registrations
- **All Requests Tab**: Complete request history
- **Status Filtering**: Filter by pending, approved, or rejected
- **Request Details**: View full request information and history
- **Bulk Actions**: Approve multiple requests efficiently

## 🔧 Administrative Features

### User Profile Management
- **Create Profile**: `POST /api/v1/users/profile`
- **Get Profile**: `GET /api/v1/users/profile/{uid}`
- **Update Status**: `PUT /api/v1/users/{uid}/status`
- **Approve User**: `POST /api/v1/users/{uid}/approve`
- **List Pending**: `GET /api/v1/users/pending`
- **List All Users**: `GET /api/v1/users/`
- **Delete Profile**: `DELETE /api/v1/users/{uid}`

### Firebase Claims Management
- **Set Role Claims**: `POST /api/v1/auth/set-role`
- **Verify Claims**: `GET /api/v1/auth/verify-claims/{uid}`
- Claims include: `role` and `tenant_id`
- Automatically set during user approval process

### Request Processing
- **List Requests**: `GET /api/v1/requests`
- **Get Counts**: `GET /api/v1/requests/counts`
- **Update Status**: `PUT /api/v1/requests/{id}/status`
- **Patch Status**: `PATCH /api/v1/requests/{id}`

## 🚀 Setup & Configuration

### Firebase User Claims Script
Use the provided script to manage user roles:

```bash
# Set user role and tenant
python scripts/set_user_claims.py set user@example.com super_admin tenant-001

# Get current user claims
python scripts/set_user_claims.py get user@example.com

# List all users and their claims
python scripts/set_user_claims.py list
```

### Database Seeding
The seeding scripts create realistic user data:

```bash
# Comprehensive seeding with user data
python scripts/seed_firestore_data.py

# Simple seeding for development
python scripts/seed_firestore_simple.py
```

### Environment Configuration
Ensure proper Firebase configuration in your `.env` files:

**Backend (.env)**
```env
FIREBASE_PROJECT_ID=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=path/to/service-account.json
```

**Frontend (.env.local)**
```env
REACT_APP_FIREBASE_API_KEY=your-api-key
REACT_APP_FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
REACT_APP_FIREBASE_PROJECT_ID=your-project-id
```

## 🔍 Monitoring & Auditing

### User Activity Tracking
- All user approvals are logged with timestamps
- Approver information is recorded for audit trails
- User status changes are tracked in Firestore

### Request Analytics
- Request counts by status (pending, approved, rejected)
- Historical request data for trend analysis
- User registration patterns and approval rates

### Security Features
- Multi-tenant isolation prevents cross-tenant access
- Role-based permissions enforced at API level
- Firebase custom claims provide secure role validation
- Audit logging for all administrative actions

### Security Enforcement
- **Frontend:**
  - Role-based routing via `<RequireRole roles={['qa_engineer']}>`
  - Conditional rendering of tabs, buttons, and menus

- **Backend:**
  - Firebase token decoded on each request
  - Middleware checks `request.state.user.role` to enforce authorization

## 🛠️ Development & Testing

### Testing User Management
```bash
# Run user management tests
python run_tests.py filter --filter "test_user"

# Test authorization system
python run_tests.py filter --filter "test_auth"

# Integration tests
python run_tests.py integration
```

### Mock Data for Development
The system includes mock endpoints for development:
- `GET /api/v1/mock/users` - Mock user data
- `GET /api/v1/mock/requests` - Mock request data

### Frontend Components
- **SignupForm**: User registration interface
- **RequestsManagementPage**: Admin dashboard for user and request management
- **RequireRole**: Component wrapper for role-based access control

## 📚 Best Practices

### Security
- Always validate user permissions on both frontend and backend
- Use Firebase custom claims for secure role validation
- Implement proper error handling to prevent information disclosure
- Regular audit of user roles and permissions

### User Experience
- Provide clear feedback during registration process
- Inform users about approval requirements
- Send email notifications for status changes (future enhancement)
- Maintain audit trails for compliance

### Administration
- Regularly review pending user requests
- Monitor user activity and access patterns
- Maintain proper role assignments based on organizational needs
- Document role changes and justifications

## 🔮 Future Enhancements

### Planned Features
- Email notifications for approval status changes
- Self-service role change requests
- Bulk user import/export functionality
- Advanced user analytics and reporting
- Integration with external identity providers
- Automated role assignment based on email domains

### API Improvements
- Webhook support for external integrations
- Advanced filtering and search capabilities
- Bulk operations for user management
- Rate limiting and throttling for security

This user management system provides a solid foundation for secure, scalable user administration in the Qualix platform while maintaining the flexibility to grow with organizational needs.
# 🧑‍💼 Qualix Roles & Permissions Matrix

Qualix implements strict Role-Based Access Control (RBAC) to ensure each user type has access to only the data and features they need. All roles are stored as Firebase custom claims and evaluated on both frontend and backend.

---

## 👥 Supported Roles

| Role            | Description                                      | Tenant-Specific | Hierarchy Level |
|-----------------|--------------------------------------------------|-----------------|-----------------|
| `super_admin`   | Has platform-wide access to all tenants and users | ❌ (Global role) | 4 (Highest) |
| `tenant_admin`  | Manages organization-level settings, users, projects | ✅ | 3 |
| `project_manager` | Oversees one or more projects, handles assignments | ✅ | 2 |
| `qa_engineer`   | Writes and validates test cases                  | ✅ | 1 |
| `viewer`        | Read-only access for audit, compliance, or demo  | ✅ | 0 (Lowest) |

---

## 🧾 Permissions Table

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

---

## 🧭 UI Navigation Behavior

- **super_admin**: Has access to `/admin`, `/requests`, `/dashboard`, global user management, and all tenant data.
- **tenant_admin**: Sees `/projects`, `/users`, `/dashboard`, and all test data within their tenant.
- **project_manager**: Has access to test case approval workflows, `/dashboard`, and project management.
- **qa_engineer**: Can add user stories, generate test cases, comment, and view project data.
- **viewer**: Can only view lists (projects, user stories, test cases), no buttons to generate, approve, or manage will appear.

## 🔐 New User Registration Flow

1. **User Registration**: New users sign up through the frontend signup form
2. **Profile Creation**: User profile is created in Firestore with `status: "pending"`
3. **Admin Review**: Super admins can view pending users in the Requests Management page
4. **Approval Process**: Super admins approve users and assign roles
5. **Firebase Claims**: Upon approval, Firebase custom claims are set automatically
6. **Access Granted**: Users can now login and access features based on their assigned role

---

## 🛡️ Security Enforcement

- **Frontend:**
  - Role-based routing via `<RequireRole roles={['qa_engineer']}>`
  - Conditional rendering of tabs, buttons, and menus

- **Backend:**
  - Firebase token decoded on each request
  - Middleware checks `request.state.user.role` to enforce authorization

Let me know if you want to:
- Add permission examples per endpoint or component
- Expand support for custom roles or invite flows


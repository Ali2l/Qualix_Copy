# Design Document

## Overview

The Project Dashboard Frontend feature provides a comprehensive React-based user interface for managing QA projects within the Qualix platform. The design leverages the existing Ant Design Pro layout system, integrates with the Project CRUD API backend, and implements role-based access control to provide appropriate functionality based on user permissions. The dashboard follows established UI patterns and maintains consistency with the existing application architecture.

The design builds upon the current ProjectsListPage implementation, enhancing it with full CRUD capabilities, advanced filtering, role-based UI controls, and proper error handling. The solution integrates seamlessly with the existing authentication system, API client, and component library.

## Architecture

### High-Level Architecture

```mermaid
graph TB
    User[User] --> Router[React Router]
    Router --> Auth[RequireAuth Wrapper]
    Auth --> Role[RequireRole Wrapper]
    Role --> Page[ProjectsListPage]
    Page --> Table[Ant Design Table]
    Page --> Drawer[Create/Edit Drawer]
    Page --> Filter[Search & Filter Controls]
    
    Page --> Service[Projects Service]
    Service --> API[API Client]
    API --> Backend[FastAPI Backend]
    
    Page --> Context[Auth Context]
    Context --> Firebase[Firebase Auth]
    
    subgraph "UI Components"
        Table
        Drawer
        Filter
    end
    
    subgraph "Data Layer"
        Service
        API
        Context
    end
    
    subgraph "External Services"
        Backend
        Firebase
    end
```

### Component Hierarchy

```mermaid
graph TB
    App[App.tsx] --> Layout[ProLayout]
    Layout --> Projects[ProjectsListPage]
    Projects --> Container[PageContainer]
    Container --> Controls[Filter Controls]
    Container --> ProjectTable[Projects Table]
    Container --> CreateDrawer[Create Project Drawer]
    Container --> EditDrawer[Edit Project Drawer]
    
    Projects --> Service[projectsService]
    Projects --> Auth[useAuth Hook]
    
    CreateDrawer --> Form[Project Form]
    EditDrawer --> Form
    
    subgraph "Shared Components"
        Form
        ConfirmDialog[Confirm Dialog]
        LoadingSpinner[Loading Spinner]
    end
```

### Data Flow Patterns

1. **Page Load Flow**: Component Mount → Auth Check → Role Validation → API Call → Data Display
2. **Create Flow**: Button Click → Drawer Open → Form Submit → API Call → Success/Error → Refresh List
3. **Edit Flow**: Edit Button → Drawer Open → Pre-populate Form → Submit → API Call → Success/Error → Refresh List
4. **Delete Flow**: Delete Button → Confirmation Dialog → API Call → Success/Error → Refresh List
5. **Filter Flow**: Input Change → State Update → API Call → Table Update

## Components and Interfaces

### 1. Enhanced ProjectsListPage Component

**File**: `/frontend/src/pages/projects/ProjectsListPage.tsx`

**Responsibilities:**
- Main dashboard page rendering and state management
- API integration for CRUD operations
- Role-based UI rendering
- Filter and search functionality
- Error handling and loading states

**Key Features:**
- Ant Design Table with pagination and sorting
- Search input for real-time filtering
- Status filter dropdown
- Role-based action buttons
- Create/Edit drawer modals
- Delete confirmation dialogs

**State Management:**
```typescript
interface ProjectsPageState {
  projects: Project[];
  loading: boolean;
  pagination: PaginationConfig;
  filters: {
    search: string;
    status: string;
  };
  drawers: {
    create: boolean;
    edit: boolean;
  };
  selectedProject: Project | null;
}
```

### 2. Project Form Component

**File**: `/frontend/src/components/projects/ProjectForm.tsx`

**Responsibilities:**
- Reusable form for create and edit operations
- Form validation using Ant Design form rules
- API integration for form submission
- Error display and handling

**Form Fields:**
- Name (required, max 255 characters)
- Description (optional, max 2000 characters)
- Status (dropdown: active, draft, archived)
- Priority (dropdown: low, medium, high, critical)

**Validation Rules:**
```typescript
const formRules = {
  name: [
    { required: true, message: 'Project name is required' },
    { max: 255, message: 'Name cannot exceed 255 characters' },
    { whitespace: true, message: 'Name cannot be empty' }
  ],
  description: [
    { max: 2000, message: 'Description cannot exceed 2000 characters' }
  ],
  status: [
    { required: true, message: 'Status is required' }
  ]
};
```

### 3. Enhanced Projects Service

**File**: `/frontend/src/services/projects.ts`

**Enhancements:**
- Add search and filter parameters to getProjects method
- Implement proper error handling with typed responses
- Add retry logic for failed requests
- Cache management for improved performance

**Updated Interface:**
```typescript
interface GetProjectsParams {
  page?: number;
  limit?: number;
  search?: string;
  status?: 'active' | 'draft' | 'archived';
  sortBy?: 'name' | 'created_at' | 'updated_at';
  sortOrder?: 'asc' | 'desc';
}
```

### 4. Role-Based UI Controls

**Implementation:**
- Use existing `useAuth` hook for role checking
- Conditional rendering based on user permissions
- Hide/show buttons and actions based on roles
- Redirect unauthorized users appropriately

**Role Permissions:**
- `viewer`: No access to projects page
- `qa_engineer`: Read-only access, view projects only
- `project_manager`: Create, edit projects (no delete)
- `tenant_admin`: Full CRUD access including delete
- `super_admin`: Full CRUD access including delete

## Data Models

### Enhanced Project Interface

```typescript
interface Project {
  id: string;
  name: string;
  description?: string;
  status: 'active' | 'draft' | 'archived';
  priority: 'low' | 'medium' | 'high' | 'critical';
  tenant_id: string;
  created_by: string;
  created_at: string;
  updated_at: string;
  updated_by?: string;
  archived_at?: string;
  archived_by?: string;
  
  // Computed fields for display
  total_stories?: number;
  total_test_cases?: number;
  team_size?: number;
}
```

### Form Data Interfaces

```typescript
interface CreateProjectFormData {
  name: string;
  description?: string;
  status: 'active' | 'draft';
  priority: 'low' | 'medium' | 'high' | 'critical';
}

interface EditProjectFormData {
  name?: string;
  description?: string;
  status?: 'active' | 'draft' | 'archived';
  priority?: 'low' | 'medium' | 'high' | 'critical';
}
```

### Filter State Interface

```typescript
interface ProjectFilters {
  search: string;
  status: 'all' | 'active' | 'draft' | 'archived';
  sortBy: 'name' | 'created_at' | 'updated_at';
  sortOrder: 'asc' | 'desc';
}
```

## User Interface Design

### Layout Structure

```
┌─────────────────────────────────────────────────────────────┐
│ ProLayout Header (with user info and logout)               │
├─────────────────────────────────────────────────────────────┤
│ Sidebar │ PageContainer: Projects                          │
│ Menu    │ ┌─────────────────────────────────────────────┐   │
│         │ │ Title: Projects                             │   │
│         │ │ Subtitle: Manage your QA projects           │   │
│         │ │ Extra: [New Project] (role-based)           │   │
│         │ └─────────────────────────────────────────────┘   │
│         │ ┌─────────────────────────────────────────────┐   │
│         │ │ Card                                        │   │
│         │ │ ┌─────────────────────────────────────────┐ │   │
│         │ │ │ Search: [___________] Status: [____▼] │ │   │
│         │ │ └─────────────────────────────────────────┘ │   │
│         │ │ ┌─────────────────────────────────────────┐ │   │
│         │ │ │ Projects Table                          │ │   │
│         │ │ │ Name │ Desc │ Status │ Actions          │ │   │
│         │ │ │ ──────────────────────────────────────── │ │   │
│         │ │ │ Proj1│ ...  │ Active │ [View][Edit]     │ │   │
│         │ │ │ Proj2│ ...  │ Draft  │ [View][Edit]     │ │   │
│         │ │ └─────────────────────────────────────────┘ │   │
│         │ │ Pagination: [< 1 2 3 >] 1-10 of 25         │   │
│         │ └─────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### Drawer Modal Design

```
┌─────────────────────────────────────────────────────────────┐
│ Create/Edit Project                                    [×]  │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ Project Name *                                              │
│ [_________________________________________________]         │
│                                                             │
│ Description                                                 │
│ [_________________________________________________]         │
│ [_________________________________________________]         │
│ [_________________________________________________]         │
│                                                             │
│ Status *                    Priority                        │
│ [Active        ▼]          [Medium     ▼]                  │
│                                                             │
│                                                             │
│                                    [Cancel] [Save Project] │
└─────────────────────────────────────────────────────────────┘
```

### Table Column Configuration

| Column | Width | Sortable | Filterable | Role Visibility |
|--------|-------|----------|------------|-----------------|
| Name | 200px | Yes | Yes (search) | All |
| Description | 300px | No | Yes (search) | All |
| Status | 100px | Yes | Yes (dropdown) | All |
| Priority | 100px | Yes | Yes (dropdown) | All |
| Created | 120px | Yes | No | All |
| Actions | 150px | No | No | Role-based |

### Action Buttons by Role

| Role | View | Edit | Delete | Create |
|------|------|------|--------|--------|
| viewer | ❌ | ❌ | ❌ | ❌ |
| qa_engineer | ✅ | ❌ | ❌ | ❌ |
| project_manager | ✅ | ✅ | ❌ | ✅ |
| tenant_admin | ✅ | ✅ | ✅ | ✅ |
| super_admin | ✅ | ✅ | ✅ | ✅ |

## Error Handling

### Error Categories and Handling

1. **Network Errors**
   - Display: "Connection failed. Please check your internet connection."
   - Action: Retry button, automatic retry after 5 seconds
   - UI: Error banner at top of page

2. **Authentication Errors (401)**
   - Display: "Session expired. Please log in again."
   - Action: Redirect to login page
   - UI: Modal dialog with login redirect

3. **Authorization Errors (403)**
   - Display: "You don't have permission to perform this action."
   - Action: Hide action buttons, show info message
   - UI: Disabled buttons with tooltip explanation

4. **Validation Errors (422)**
   - Display: Field-specific error messages
   - Action: Highlight problematic fields, prevent form submission
   - UI: Red border on fields, error text below inputs

5. **Not Found Errors (404)**
   - Display: "Project not found or has been deleted."
   - Action: Refresh list, remove from local state
   - UI: Notification message, update table

6. **Server Errors (500)**
   - Display: "Something went wrong. Please try again later."
   - Action: Retry button, error reporting option
   - UI: Error page with retry and support contact

### Error Recovery Strategies

```typescript
const errorHandling = {
  retry: {
    maxAttempts: 3,
    backoffDelay: [1000, 2000, 4000], // Progressive backoff
    retryableErrors: ['NETWORK_ERROR', 'TIMEOUT', 'SERVER_ERROR']
  },
  
  fallback: {
    showCachedData: true,
    offlineMode: false,
    gracefulDegradation: true
  },
  
  userFeedback: {
    showProgress: true,
    explainErrors: true,
    provideActions: true
  }
};
```

## Performance Considerations

### Optimization Strategies

1. **Data Loading**
   - Implement pagination with reasonable page sizes (10-25 items)
   - Use skeleton loading for better perceived performance
   - Cache API responses for 5 minutes to reduce server load

2. **Search and Filtering**
   - Debounce search input (300ms delay)
   - Client-side filtering for small datasets (<100 items)
   - Server-side filtering for larger datasets

3. **Component Optimization**
   - Use React.memo for table rows to prevent unnecessary re-renders
   - Implement virtual scrolling for very large lists (>1000 items)
   - Lazy load drawer components until needed

4. **State Management**
   - Minimize re-renders by using proper dependency arrays
   - Use local state for UI-only data (drawer open/close)
   - Implement optimistic updates for better UX

### Bundle Size Optimization

- Import only needed Ant Design components
- Use dynamic imports for drawer components
- Implement code splitting at the page level
- Optimize images and icons

## Testing Strategy

### Unit Testing

**Component Tests:**
- Test role-based rendering logic
- Verify form validation rules
- Test error handling scenarios
- Mock API calls and test responses

**Service Tests:**
- Test API integration methods
- Verify request parameter handling
- Test error response parsing
- Validate retry logic

### Integration Testing

**User Flow Tests:**
- Test complete CRUD workflows
- Verify role-based access control
- Test search and filtering functionality
- Validate pagination behavior

**API Integration Tests:**
- Test real API endpoints with test data
- Verify authentication token handling
- Test error scenarios with backend
- Validate data transformation

### End-to-End Testing

**User Journey Tests:**
- Login → Navigate to Projects → Create Project → Edit Project → Delete Project
- Test different user roles and their permissions
- Verify responsive design on different screen sizes
- Test error recovery scenarios

### Accessibility Testing

**WCAG Compliance:**
- Keyboard navigation support
- Screen reader compatibility
- Color contrast validation
- Focus management in modals

**Testing Tools:**
- Jest for unit tests
- React Testing Library for component tests
- Cypress for E2E tests
- axe-core for accessibility testing

### Performance Testing

**Metrics to Monitor:**
- Initial page load time (<2 seconds)
- Table rendering time with 100+ items
- Search response time (<300ms)
- Memory usage during extended use

**Testing Scenarios:**
- Large datasets (1000+ projects)
- Slow network conditions
- Concurrent user interactions
- Mobile device performance
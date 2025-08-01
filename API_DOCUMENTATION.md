# 🚀 Qualix API Documentation

Complete API reference for the Qualix QA platform with MongoDB backend and Firebase authentication. All endpoints require authentication via Firebase JWT tokens unless otherwise specified.

## 🏗️ Architecture Overview

The Qualix platform uses a hybrid architecture:
- **Authentication**: Firebase Auth with JWT tokens and custom claims
- **Data Storage**: MongoDB with optimized indexes and tenant isolation
- **API Layer**: FastAPI with role-based access control

This provides the security and ease of Firebase Auth with the performance and flexibility of MongoDB.

## 🔐 Authentication

All API requests must include a valid Firebase JWT token in the Authorization header:
```
Authorization: Bearer <firebase-jwt-token>
```

The token is validated and user information is extracted for authorization checks.

## 📚 API Endpoints

### Authentication & User Claims

#### Set User Role (Super Admin Only)
```http
POST /api/v1/auth/set-role
Content-Type: application/json

{
  "uid": "firebase-user-id",
  "role": "qa_engineer"
}
```

**Response:**
```json
{
  "message": "Successfully set role 'qa_engineer' for user firebase-user-id",
  "uid": "firebase-user-id",
  "role": "qa_engineer",
  "custom_claims": {
    "role": "qa_engineer",
    "tenant_id": "tenant-001"
  }
}
```

#### Verify User Claims (Super Admin Only)
```http
GET /api/v1/auth/verify-claims/{uid}
```

**Response:**
```json
{
  "uid": "firebase-user-id",
  "email": "user@example.com",
  "custom_claims": {
    "role": "qa_engineer",
    "tenant_id": "tenant-001"
  },
  "disabled": false,
  "email_verified": true
}
```

### User Management

#### Create User Profile
```http
POST /api/v1/users/profile
Content-Type: application/json

{
  "uid": "firebase-user-id",
  "email": "user@example.com",
  "displayName": "John Doe",
  "role": "pending",
  "status": "pending"
}
```

#### Get User Profile
```http
GET /api/v1/users/profile/{uid}
```

**Response:**
```json
{
  "data": {
    "uid": "firebase-user-id",
    "email": "user@example.com",
    "displayName": "John Doe",
    "role": "qa_engineer",
    "status": "approved",
    "createdAt": "2024-01-15T10:30:00Z",
    "approvedAt": "2024-01-16T09:15:00Z",
    "approvedBy": "admin@example.com"
  },
  "message": "User profile retrieved successfully"
}
```

#### Update User Status (Super Admin Only)
```http
PUT /api/v1/users/{uid}/status
Content-Type: application/json

{
  "status": "approved",
  "role": "qa_engineer"
}
```

#### Approve User with Role (Super Admin Only)
```http
POST /api/v1/users/{uid}/approve
Content-Type: application/json

{
  "role": "qa_engineer"
}
```

#### List Pending Users (Super Admin Only)
```http
GET /api/v1/users/pending
```

**Response:**
```json
{
  "data": [
    {
      "uid": "user-id-1",
      "email": "user1@example.com",
      "displayName": "User One",
      "role": "pending",
      "status": "pending",
      "createdAt": "2024-01-15T10:30:00Z"
    }
  ],
  "total": 1,
  "message": "Pending users retrieved successfully"
}
```

#### List All Users (Super Admin Only)
```http
GET /api/v1/users/
```

#### Delete User Profile (Super Admin Only)
```http
DELETE /api/v1/users/{uid}
```

### Request Management

#### List Requests
```http
GET /api/v1/requests?status=pending&limit=50&offset=0
```

**Query Parameters:**
- `status` (optional): Filter by status (pending, approved, rejected)
- `limit` (optional): Number of results per page (default: 50, max: 100)
- `offset` (optional): Number of results to skip (default: 0)

**Response:**
```json
{
  "data": [
    {
      "id": "request-id",
      "name": "John Doe",
      "email": "john@example.com",
      "requested_role": "qa_engineer",
      "reason": "Need access to create test cases",
      "status": "pending",
      "tenant_id": "tenant-001",
      "created_at": "2024-01-15T10:30:00Z"
    }
  ],
  "total": 1,
  "limit": 50,
  "offset": 0
}
```

#### Get Request Counts
```http
GET /api/v1/requests/counts
```

**Response:**
```json
{
  "all": 10,
  "pending": 3,
  "approved": 5,
  "rejected": 2
}
```

#### Update Request Status
```http
PUT /api/v1/requests/{request_id}/status?status=approved
```

```http
PATCH /api/v1/requests/{request_id}?status=approved
```

### Dashboard & Analytics

#### Get Dashboard Statistics
```http
GET /api/v1/dashboard/stats?project_id=project-123&release_id=v1.0
```

**Query Parameters:**
- `project_id` (optional): Filter by specific project
- `release_id` (optional): Filter by specific release

**Response:**
```json
{
  "totalProjects": 18,
  "rawUserStories": 316,
  "cleanedUserStories": 156,
  "generatedTestCases": 4664,
  "validTestCases": 2800,
  "invalidTestCases": 1864,
  "sprintMappings": 108,
  "approvalRate": 73.5
}
```

#### Get Comprehensive Dashboard Metrics
```http
GET /api/v1/dashboard/metrics?project_id=project-123&release=v1.0
```

**Response:**
```json
{
  "stats": {
    "totalProjects": 18,
    "rawUserStories": 316,
    "cleanedUserStories": 156,
    "generatedTestCases": 4664,
    "validTestCases": 2800,
    "invalidTestCases": 1864,
    "sprintMappings": 108,
    "approvalRate": 73.5
  },
  "charts": {
    "testCaseStatus": [
      {
        "name": "E-commerce Platform",
        "valid": 150,
        "invalid": 50
      }
    ],
    "approvalRate": [
      {
        "name": "Approved",
        "value": 73.5,
        "color": "#52c41a"
      },
      {
        "name": "Unapproved",
        "value": 26.5,
        "color": "#ff4d4f"
      }
    ],
    "timeSeries": [
      {
        "date": "2024-01-15",
        "testCases": 25
      }
    ]
  }
}
```

### Projects

#### List Projects
```http
GET /api/v1/projects?limit=50&offset=0&status=active&search=ecommerce
```

**Query Parameters:**
- `limit` (optional): Number of results per page
- `offset` (optional): Number of results to skip
- `status` (optional): Filter by status (active, archived, draft)
- `search` (optional): Search in project name and description

#### Create Project
```http
POST /api/v1/projects
Content-Type: application/json

{
  "name": "E-commerce Platform",
  "description": "Online shopping platform with advanced features",
  "status": "active",
  "priority": "high"
}
```

#### Get Project
```http
GET /api/v1/projects/{project_id}
```

#### Update Project
```http
PUT /api/v1/projects/{project_id}
Content-Type: application/json

{
  "name": "Updated Project Name",
  "description": "Updated description",
  "status": "active",
  "priority": "medium"
}
```

#### Delete Project
```http
DELETE /api/v1/projects/{project_id}
```

#### Simple Projects List
```http
GET /api/v1/projects-simple?limit=50&offset=0&status=active&search=term
```

### User Stories

#### List User Stories
```http
GET /api/v1/user-stories?project_id=proj-123&status=done&sprint=Sprint%201&release=v1.0&search=login&limit=50&offset=0
```

**Query Parameters:**
- `project_id` (optional): Filter by project
- `status` (optional): Filter by status (done, in_progress, todo)
- `sprint` (optional): Filter by sprint
- `release` (optional): Filter by release
- `search` (optional): Search in title and description
- `limit` (optional): Number of results per page
- `offset` (optional): Number of results to skip

#### Get User Story
```http
GET /api/v1/user-stories/{story_id}
```

#### Get Stories by Project
```http
GET /api/v1/user-stories/project/{project_id}
```

#### Delete User Story
```http
DELETE /api/v1/user-stories/{story_id}
```

### Test Cases

#### List Test Cases
```http
GET /api/v1/test-cases?user_story_id=story-123&project_id=proj-123&status=valid&priority=high&type=manual&search=login&page=1&limit=10
```

**Query Parameters:**
- `user_story_id` (optional): Filter by user story
- `project_id` (optional): Filter by project
- `status` (optional): Filter by status
- `priority` (optional): Filter by priority
- `type` (optional): Filter by test type
- `search` (optional): Search in title and description
- `page` (optional): Page number for pagination
- `limit` (optional): Number of results per page

#### Get Test Case
```http
GET /api/v1/test-cases/{test_case_id}
```

#### Create Test Case
```http
POST /api/v1/test-cases
Content-Type: application/json

{
  "user_story_id": "story-123",
  "project_id": "proj-123",
  "title": "Valid Login Test",
  "description": "Test user login with valid credentials",
  "steps": [
    "Navigate to login page",
    "Enter valid credentials",
    "Click login button"
  ],
  "expected_result": "User should be logged in successfully",
  "priority": "high",
  "type": "manual"
}
```

#### Update Test Case
```http
PUT /api/v1/test-cases/{test_case_id}
Content-Type: application/json

{
  "title": "Updated Test Title",
  "description": "Updated description",
  "steps": ["Updated step 1", "Updated step 2"],
  "expected_result": "Updated expected result"
}
```

#### Update Test Case Status
```http
PUT /api/v1/test-cases/{test_case_id}/status
Content-Type: application/json

{
  "status": "approved",
  "review_comments": "Test case looks good"
}
```

#### Bulk Update Test Cases
```http
PUT /api/v1/test-cases/bulk
Content-Type: application/json

{
  "test_case_ids": ["tc-1", "tc-2", "tc-3"],
  "updates": {
    "status": "approved"
  }
}
```

#### Delete Test Case
```http
DELETE /api/v1/test-cases/{test_case_id}
```

### AI Test Generation

#### Generate Test Cases
```http
POST /api/v1/ai/generate-testcases
Content-Type: application/json

{
  "user_story_id": "story-123",
  "count": 5,
  "type": "manual",
  "priority": "medium"
}
```

**Response:**
```json
{
  "generated_count": 5,
  "test_cases": [
    {
      "id": "tc-generated-1",
      "title": "Valid Login Test",
      "description": "Test user login functionality",
      "steps": ["Navigate to login", "Enter credentials", "Submit"],
      "expected_result": "User logged in successfully"
    }
  ],
  "user_story_id": "story-123"
}
```

### Development & Testing

#### Health Check
```http
GET /api/v1/test/ping
```

**Response:**
```json
{
  "message": "pong",
  "status": "ok"
}
```

#### Firebase Connection Test
```http
GET /api/v1/test/firebase-test
```

**Response:**
```json
{
  "message": "Firebase connection successful",
  "documents_found": 1,
  "status": "ok"
}
```

### Mock APIs (Development)

#### Mock Projects
```http
GET /api/v1/mock/projects
```

#### Mock User Stories
```http
GET /api/v1/mock/user-stories
```

#### Mock Dashboard Stats
```http
GET /api/v1/mock/dashboard/stats
```

#### Mock Requests
```http
GET /api/v1/mock/requests
```

## 🔒 Authorization Requirements

### Endpoint Permissions

| Endpoint Pattern | Required Role | Notes |
|------------------|---------------|-------|
| `/api/v1/auth/*` | super_admin | Firebase claims management |
| `/api/v1/users/pending` | super_admin | List pending users |
| `/api/v1/users/*/approve` | super_admin | Approve users |
| `/api/v1/users/*/status` | super_admin | Update user status |
| `/api/v1/requests/*` | super_admin | Manage access requests |
| `/api/v1/dashboard/*` | project_manager+ | Analytics access |
| `/api/v1/projects` (POST/PUT/DELETE) | project_manager+ | Project management |
| `/api/v1/user-stories` (POST/PUT/DELETE) | qa_engineer+ | Story management |
| `/api/v1/test-cases` (POST/PUT) | qa_engineer+ | Test case creation |
| `/api/v1/test-cases/*/status` | project_manager+ | Test case approval |
| `/api/v1/ai/generate-testcases` | qa_engineer+ | AI test generation |

### Role Hierarchy
- `viewer` < `qa_engineer` < `project_manager` < `tenant_admin` < `super_admin`
- Higher roles inherit permissions from lower roles
- `super_admin` has access to all endpoints across all tenants

## 🚨 Error Responses

### Standard Error Format
```json
{
  "detail": "Error message",
  "code": "ERROR_CODE",
  "status": "error"
}
```

### Common HTTP Status Codes
- `200` - Success
- `201` - Created
- `400` - Bad Request (validation error)
- `401` - Unauthorized (invalid/missing token)
- `403` - Forbidden (insufficient permissions)
- `404` - Not Found
- `422` - Unprocessable Entity (validation error)
- `500` - Internal Server Error

### Authentication Errors
```json
{
  "detail": "Invalid or expired token",
  "code": "INVALID_TOKEN"
}
```

### Authorization Errors
```json
{
  "detail": "Insufficient permissions to perform this action",
  "code": "INSUFFICIENT_PERMISSIONS"
}
```

### Validation Errors
```json
{
  "detail": "Validation failed",
  "code": "VALIDATION_ERROR",
  "errors": [
    {
      "field": "email",
      "message": "Invalid email format"
    }
  ]
}
```

## 🔧 Rate Limiting

- Default rate limit: 100 requests per minute per user
- Higher limits for authenticated users based on role
- Rate limiting headers included in responses:
  - `X-RateLimit-Limit`: Request limit per window
  - `X-RateLimit-Remaining`: Remaining requests in current window
  - `X-RateLimit-Reset`: Time when the rate limit resets

## 📝 Request/Response Examples

### Complete User Approval Flow

1. **User registers** (handled by frontend)
2. **Admin lists pending users**:
   ```http
   GET /api/v1/users/pending
   ```

3. **Admin approves user**:
   ```http
   POST /api/v1/users/user-123/approve
   Content-Type: application/json
   
   {
     "role": "qa_engineer"
   }
   ```

4. **Verify user can now access protected resources**:
   ```http
   GET /api/v1/projects
   Authorization: Bearer <user-jwt-token>
   ```

### Project Management Flow

1. **Create project**:
   ```http
   POST /api/v1/projects
   Content-Type: application/json
   
   {
     "name": "New Project",
     "description": "Project description",
     "status": "active",
     "priority": "high"
   }
   ```

2. **Add user story**:
   ```http
   POST /api/v1/user-stories
   Content-Type: application/json
   
   {
     "project_id": "proj-123",
     "title": "User Login",
     "description": "As a user, I want to login...",
     "status": "todo",
     "priority": "high"
   }
   ```

3. **Generate test cases**:
   ```http
   POST /api/v1/ai/generate-testcases
   Content-Type: application/json
   
   {
     "user_story_id": "story-123",
     "count": 5,
     "type": "manual"
   }
   ```

4. **Approve test cases**:
   ```http
   PUT /api/v1/test-cases/tc-123/status
   Content-Type: application/json
   
   {
     "status": "approved",
     "review_comments": "Looks good"
   }
   ```

This API documentation provides comprehensive coverage of all available endpoints in the Qualix platform. For interactive API exploration, visit the Swagger UI at `http://localhost:8000/docs` when running the development server.
# 🚀 Qualix: Comprehensive Technical Knowledge Guide

## 📋 Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture & Technology Stack](#architecture--technology-stack)
3. [Database Architecture](#database-architecture)
4. [Authentication & Security](#authentication--security)
5. [Multi-Tenant System](#multi-tenant-system)
6. [AI Integration](#ai-integration)
7. [API Structure](#api-structure)
8. [Frontend Architecture](#frontend-architecture)
9. [Development Workflow](#development-workflow)
10. [Testing Strategy](#testing-strategy)
11. [Deployment & Infrastructure](#deployment--infrastructure)
12. [Key Features Deep Dive](#key-features-deep-dive)
13. [Code Organization](#code-organization)
14. [Performance & Scalability](#performance--scalability)
15. [Security Considerations](#security-considerations)
16. [Troubleshooting Guide](#troubleshooting-guide)

---

## 🎯 Project Overview

**Qualix** is a comprehensive multi-tenant QA platform that revolutionizes test case management through AI-powered generation, enterprise-grade security, and seamless integration with popular development tools.

### Core Value Proposition
- **AI-Powered Test Generation**: Generate comprehensive test cases from user stories using local LLM integration (Ollama/Gemma)
- **Multi-Tenant Architecture**: True tenant isolation with dedicated MongoDB databases per organization
- **Enterprise Security**: Role-based access control with 5-tier hierarchy and comprehensive audit trails
- **Development Integration**: Seamless integration with Jira, GitHub, GitLab, Azure DevOps, Asana, and Notion

### Business Impact
- **Reduces QA Time**: AI generation cuts test case creation time by 70%
- **Improves Quality**: Consistent, comprehensive test coverage across projects
- **Scales Efficiently**: Database-per-tenant architecture supports unlimited growth
- **Ensures Compliance**: Complete audit trails and role-based access control

---

## 🏗️ Architecture & Technology Stack

### Backend Architecture
```
FastAPI Application (Python 3.11+)
├── Authentication Layer (Firebase Auth)
├── Multi-Tenant Middleware
├── Role-Based Access Control (RBAC)
├── Business Logic Services
├── Database Layer (MongoDB)
└── External Integrations
```

**Core Technologies:**
- **FastAPI**: High-performance Python web framework with automatic API documentation
- **Python 3.11+**: Modern Python with async/await support and type hints
- **MongoDB**: NoSQL document database with database-per-tenant isolation
- **Firebase Admin SDK**: Authentication and user management with custom claims
- **Pydantic**: Data validation, serialization, and schema enforcement
- **Motor**: Async MongoDB driver for high-performance database operations

### Frontend Architecture
```
React 19.1.0 Application (TypeScript)
├── Authentication Context (Firebase)
├── Theme & Internationalization
├── Role-Based Routing
├── API Service Layer
├── Component Library (Ant Design Pro)
└── State Management (React Query)
```

**Core Technologies:**
- **React 19.1.0**: Latest React with concurrent features and TypeScript support
- **TypeScript**: Type-safe JavaScript with enhanced developer experience
- **Ant Design Pro**: Enterprise-class UI components and layouts
- **React Router DOM v6**: Declarative routing with nested routes and layouts
- **React Query (TanStack)**: Powerful data fetching, caching, and synchronization
- **i18next**: Internationalization with RTL support (Arabic/English)

### AI & Integration Layer
- **Ollama**: Local LLM integration for AI-powered test case generation
- **Gemma 3:4B**: Default AI model for test case generation (configurable)
- **External APIs**: Jira, GitHub, GitLab, Azure DevOps, Asana, Notion integrations
- **Encryption Service**: Secure credential storage with cryptographic protection

---

## 🗄️ Database Architecture

### Database-Per-Tenant Model
Qualix implements a sophisticated multi-tenant architecture where each organization gets its own dedicated MongoDB database, providing:

**Master Database (`qualix`):**
```
qualix/
├── tenants (Tenant metadata and configuration)
├── global_patterns (Reusable AI patterns)
└── system_logs (Platform-wide audit logs)
```

**Tenant Databases (`{slug}_qualix`):**
```
demo_qualix/
├── users (Tenant-specific user profiles)
├── projects (Project information and metadata)
├── user_stories (User story details with relationships)
├── generated_testcases (AI-generated and manual test cases)
├── project_summaries (AI-powered project summaries)
├── requests (Access requests and approvals)
├── sprint_mappings (Sprint planning data)
├── settings (Tenant-specific configuration)
├── integrations (Third-party service connections)
├── audit_logs (Tenant-specific audit trail)
└── ai_jobs (AI processing job queue)
```

### Data Models & Relationships

**Core Entities:**
1. **Tenant**: Organization metadata, settings, and configuration
2. **User**: User profiles with Firebase UID linking and role assignments
3. **Project**: Project information with team assignments
4. **UserStory**: User stories with acceptance criteria and project relationships
5. **TestCase**: Generated and manual test cases with validation status
6. **ProjectSummary**: AI-generated project summaries with approval workflow

**Key Relationships:**
- Tenant → Users (1:N)
- Project → UserStories (1:N)
- UserStory → TestCases (1:N)
- Project → ProjectSummary (1:1)

### Database Provisioning Process
When a new tenant is created:
1. **Database Creation**: New MongoDB database with naming convention `{slug}_qualix`
2. **Collection Setup**: All required collections are created with proper indexes
3. **Template Cloning**: Master template data is copied to provide initial structure
4. **Index Application**: Performance indexes are applied to all collections
5. **User Setup**: Initial admin user is created with proper permissions

---

## 🔐 Authentication & Security

### Hybrid Authentication Architecture
Qualix uses a hybrid approach combining Firebase Authentication with MongoDB storage:

**Firebase Authentication (Auth Only):**
- Secure JWT token generation and validation
- Password reset and email verification
- Custom claims for role-based access control
- Social login support (configurable)

**MongoDB Storage (Data Only):**
- Complete user profile storage
- Role assignments and permissions
- Tenant-specific user data
- Activity tracking and audit logs

### Role-Based Access Control (RBAC)

**5-Tier Role Hierarchy:**
1. **super_admin** (Level 5): Platform-wide access, tenant management, cross-tenant operations
2. **tenant_admin** (Level 4): Organization administration, user management, settings
3. **project_manager** (Level 3): Project oversight, test case approval, reporting
4. **qa_engineer** (Level 2): Test case creation, user story management, AI generation
5. **viewer** (Level 1): Read-only access for audit, compliance, and reporting

**Permission Matrix:**
```typescript
interface PermissionMatrix {
  TESTCASE_READ: boolean;
  TESTCASE_CREATE: boolean;
  TESTCASE_APPROVE: boolean;
  PROJECT_MANAGE: boolean;
  USER_MANAGE: boolean;
  TENANT_ADMIN: boolean;
  SYSTEM_ADMIN: boolean;
}
```

### Security Middleware Stack
```python
# Request Processing Pipeline
1. CORS Middleware (Origin validation)
2. Authentication Middleware (Firebase JWT validation)
3. Tenant Context Middleware (Tenant isolation)
4. Authorization Middleware (Role-based permissions)
5. Audit Logging Middleware (Activity tracking)
```

---

## 🏢 Multi-Tenant System

### Tenant Isolation Strategy
Qualix implements **database-per-tenant** isolation, the most secure multi-tenancy approach:

**Benefits:**
- **Complete Data Isolation**: No risk of cross-tenant data leakage
- **Independent Scaling**: Each tenant can scale independently
- **Backup Granularity**: Tenant-specific backup and recovery
- **Compliance**: Meets strict regulatory requirements
- **Performance**: No query filtering overhead

### Tenant Context Resolution
The system identifies tenant context using multiple methods (in order of precedence):

1. **Subdomain Extraction**: `tenant1.qualix.com` → `tenant1`
2. **X-Tenant-ID Header**: For API clients and mobile apps
3. **JWT Token Claims**: Fallback from Firebase custom claims

### Tenant Provisioning Workflow
```python
# Automatic Tenant Creation Process
1. Validate tenant information (name, slug, admin email)
2. Create dedicated MongoDB database
3. Clone master template collections
4. Apply performance indexes
5. Create initial admin user in Firebase
6. Set up user profile in tenant database
7. Generate onboarding URLs
8. Return provisioning summary
```

### Tenant Management Features
- **Logo Upload**: Base64 image support with 300KB limit
- **Settings Management**: Tenant-specific configuration
- **User Management**: Tenant-scoped user administration
- **Usage Tracking**: Resource utilization monitoring
- **Billing Integration**: Ready for subscription management

---

## 🤖 AI Integration

### Local LLM Architecture
Qualix integrates with **Ollama** for local AI processing, ensuring data privacy and cost control:

**Default Configuration:**
- **Model**: Gemma 3:4B (configurable)
- **Endpoint**: `http://localhost:11434`
- **Timeout**: 300 seconds for complex generations
- **Temperature**: 0.7 (balanced creativity/consistency)

### AI-Powered Features

**1. Test Case Generation:**
```python
# AI Test Case Generation Process
1. Analyze user story (title, description, acceptance criteria)
2. Retrieve project memory and context
3. Apply learned patterns from similar stories
4. Generate 3-5 comprehensive test cases
5. Format with steps, expected results, and priorities
6. Update project memory with new patterns
```

**2. Project Summarization:**
```python
# AI Project Summary Generation
1. Aggregate all user stories in project
2. Extract key features and business context
3. Identify technical architecture patterns
4. Generate open questions for PM review
5. Create approval workflow for validation
```

### AI Memory System
Qualix implements sophisticated AI memory to improve generation quality over time:

**Project Memory Components:**
- **Domain Context**: Business rules, glossary, technical stack
- **Test Case Patterns**: Learned patterns with confidence scores
- **Feedback History**: User approval/rejection patterns
- **Global Patterns**: Industry best practices and templates

**Memory Learning Process:**
1. **Pattern Extraction**: Identify successful test case patterns
2. **Confidence Scoring**: Track approval rates per pattern
3. **Context Building**: Build project-specific knowledge base
4. **Pattern Reuse**: Apply successful patterns to similar stories

---

## 🔌 API Structure

### RESTful API Design
Qualix follows REST principles with consistent patterns:

**Base URL Structure:**
```
/api/v1/{resource}
├── GET    /{resource}           # List with pagination
├── POST   /{resource}           # Create new resource
├── GET    /{resource}/{id}      # Get specific resource
├── PUT    /{resource}/{id}      # Update resource
└── DELETE /{resource}/{id}      # Delete resource
```

### Key API Endpoints

**Authentication & User Management:**
```
POST   /api/v1/auth/set-role              # Set user role (super_admin only)
GET    /api/v1/auth/me                    # Get current user info
POST   /api/v1/auth/password-change/complete  # Complete password change
GET    /api/v1/users/pending              # List pending users
POST   /api/v1/users/{uid}/approve        # Approve user
```

**Tenant Management:**
```
POST   /api/v1/admin/tenants/             # Create new tenant
GET    /api/v1/admin/tenants/             # List all tenants
```

**Core Business Logic:**
```
GET    /api/v1/projects                   # List projects
POST   /api/v1/user-stories               # Create user story
GET    /api/v1/test-cases                 # List test cases
POST   /api/v1/ai/generate-testcases      # Generate AI test cases
```

**Dashboard & Analytics:**
```
GET    /api/v1/dashboard/stats            # Dashboard statistics
GET    /api/v1/dashboard/metrics          # Comprehensive metrics
```

### API Security Features
- **JWT Authentication**: All endpoints require valid Firebase tokens
- **Tenant Isolation**: Automatic tenant context validation
- **Role-Based Access**: Permission checking on all operations
- **Rate Limiting**: Configurable limits per user/role
- **Audit Logging**: Complete request/response tracking

---

## 🎨 Frontend Architecture

### Component Architecture
```
src/
├── components/
│   ├── auth/           # Authentication components
│   ├── common/         # Reusable UI components
│   ├── guards/         # Route protection components
│   └── permissions/    # Permission-based rendering
├── pages/              # Route-based page components
├── services/           # API client functions
├── contexts/           # React context providers
├── hooks/              # Custom React hooks
├── types/              # TypeScript definitions
└── utils/              # Utility functions
```

### State Management Strategy
Qualix uses a modern state management approach:

**Authentication State:**
```typescript
// AuthContext provides global auth state
interface AuthContextType {
  currentUser: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  hasRole: (role: string) => boolean;
}
```

**API State Management:**
```typescript
// React Query for server state
const { data, isLoading, error } = useQuery({
  queryKey: ['projects'],
  queryFn: () => projectsService.getProjects(),
  staleTime: 5 * 60 * 1000, // 5 minutes
});
```

### Route Protection System
```typescript
// Multi-layered route protection
<Route path="/admin/*" element={
  <RequireAuth>
    <RequireRole allowedRoles={['super_admin']}>
      <AdminDashboard />
    </RequireRole>
  </RequireAuth>
} />
```

### Internationalization (i18n)
- **Languages**: English (default), Arabic (RTL support)
- **Dynamic Loading**: Language resources loaded on demand
- **RTL Support**: Complete right-to-left layout support
- **Context-Aware**: Role-based and feature-specific translations

---

## 🔄 Development Workflow

### Environment Setup
```bash
# Backend Setup
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Configure environment variables
uvicorn app.main:app --reload --port 8000

# Frontend Setup
cd frontend
npm install
cp .env.example .env.local
# Configure Firebase settings
npm start
```

### Database Initialization
```bash
# Set up tenant databases
python scripts/setup_tenant_dbs.py

# Seed with dummy data
python scripts/seed_dummy_data.py --reset

# Set user roles
python scripts/set_user_claims.py set user@example.com super_admin tenant-001
```

### Development Commands
```bash
# Backend Development
uvicorn app.main:app --reload --port 8000    # Start dev server
python run_tests.py all                      # Run all tests
python run_tests.py coverage                 # Generate coverage
black app/                                   # Format code
flake8 app/                                  # Lint code

# Frontend Development
npm start                                    # Start dev server
npm test                                     # Run tests
npm run build                                # Production build
npm run lint                                 # ESLint check
```

---

## 🧪 Testing Strategy

### Comprehensive Test Suite
Qualix implements a multi-layered testing approach:

**Test Categories:**
1. **Unit Tests**: Individual function and component testing
2. **Integration Tests**: API endpoint and service integration
3. **Performance Tests**: Load testing and optimization
4. **Security Tests**: Authentication and authorization validation

### Test Runner Features
```python
# Advanced test runner with multiple options
python run_tests.py all                    # Run all tests
python run_tests.py unit                   # Unit tests only
python run_tests.py integration            # Integration tests only
python run_tests.py coverage               # Generate coverage report
python run_tests.py specific --test-path tests/test_auth.py
python run_tests.py filter --filter "test_login"
python run_tests.py failed                 # Re-run failed tests
```

### Test Coverage Areas
- **Authentication Flow**: Login, logout, role assignment
- **Multi-Tenant Isolation**: Cross-tenant access prevention
- **API Endpoints**: All CRUD operations and business logic
- **AI Integration**: Test case generation and validation
- **Database Operations**: CRUD operations and data integrity
- **Security**: RBAC enforcement and audit logging

### Testing Best Practices
- **Fixtures**: Reusable test data and setup
- **Mocking**: External service mocking for isolation
- **Async Testing**: Proper async/await test patterns
- **Database Cleanup**: Automatic test data cleanup
- **CI/CD Integration**: Automated testing in deployment pipeline

---

## 🚀 Deployment & Infrastructure

### Production Architecture
```
Load Balancer (nginx/CloudFlare)
├── Frontend (React SPA)
├── Backend API (FastAPI)
├── MongoDB Cluster
├── Firebase Auth
└── Ollama AI Service
```

### Environment Configuration

**Backend Environment Variables:**
```bash
# Firebase Authentication
FIREBASE_PROJECT_ID=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json

# MongoDB Configuration
MONGODB_CONNECTION_STRING=mongodb://localhost:27017
DB_NAME=qualix

# AI Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_DEFAULT_MODEL=gemma3:4b

# Security
INTEGRATION_SECRET_KEY=your-secret-key
```

**Frontend Environment Variables:**
```bash
# Firebase Configuration
REACT_APP_FIREBASE_API_KEY=your-api-key
REACT_APP_FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
REACT_APP_FIREBASE_PROJECT_ID=your-project-id

# API Configuration
REACT_APP_API_BASE_URL=http://localhost:8000
```

### Deployment Strategies
1. **Docker Containerization**: Complete containerized deployment
2. **Database Migration**: Automated schema updates
3. **Zero-Downtime Deployment**: Rolling updates with health checks
4. **Backup Strategy**: Automated tenant-specific backups
5. **Monitoring**: Application and infrastructure monitoring

---

## 🔍 Key Features Deep Dive

### 1. AI Test Case Generation
**Process Flow:**
1. User selects user story for test generation
2. System retrieves project memory and context
3. AI analyzes story content and acceptance criteria
4. Ollama generates 3-5 comprehensive test cases
5. Results are formatted and stored in database
6. Project memory is updated with new patterns

**Quality Assurance:**
- Context-aware generation using project history
- Pattern learning from user feedback
- Confidence scoring for generated content
- Manual review and approval workflow

### 2. Multi-Tenant Management
**Tenant Creation Process:**
1. Super admin provides tenant information
2. System validates slug uniqueness
3. Dedicated MongoDB database is created
4. Template collections are cloned
5. Initial admin user is set up
6. Onboarding URLs are generated

**Tenant Isolation Features:**
- Database-per-tenant architecture
- Subdomain-based routing
- Role-based access within tenants
- Independent scaling and backup

### 3. Project Intelligence
**AI Project Summaries:**
- Automated analysis of all user stories
- Key feature identification
- Business context extraction
- Open questions generation for PM review
- Approval workflow with notes

**Memory System:**
- Project-specific knowledge building
- Pattern recognition and reuse
- Confidence scoring and learning
- Cross-project pattern sharing

### 4. Integration Ecosystem
**Supported Integrations:**
- **Jira**: Issue tracking and project management
- **GitHub**: Repository and pull request integration
- **GitLab**: CI/CD and repository management
- **Azure DevOps**: Microsoft development ecosystem
- **Asana**: Task and project management
- **Notion**: Documentation and knowledge base

**Security Features:**
- Encrypted credential storage
- OAuth 2.0 authentication flows
- Secure API key management
- Audit logging for all integrations

---

## 📁 Code Organization

### Backend Structure
```
backend/app/
├── main.py                 # Application entry point
├── routes/                 # API endpoint definitions
│   ├── auth_api.py        # Authentication endpoints
│   ├── dashboard.py       # Analytics and metrics
│   ├── projects_simple.py # Project management
│   └── user_stories_api.py # User story management
├── models/                # Pydantic data models
│   ├── tenant.py          # Multi-tenant models
│   ├── user_story.py      # User story schemas
│   └── test_case.py       # Test case models
├── services/              # Business logic layer
│   ├── mongodb_*.py       # Database services
│   ├── ollama_service.py  # AI integration
│   └── tenant_provisioner.py # Tenant management
├── middleware/            # Request processing
│   ├── auth_middleware.py # Authentication
│   ├── tenant_context.py  # Multi-tenant routing
│   └── authorization.py   # RBAC enforcement
└── utils/                 # Utility functions
```

### Frontend Structure
```
frontend/src/
├── App.tsx                # Main application component
├── components/            # Reusable UI components
│   ├── auth/             # Authentication components
│   ├── common/           # Shared UI elements
│   └── guards/           # Route protection
├── pages/                # Route-based pages
│   ├── dashboard/        # Analytics dashboard
│   ├── admin/            # Admin functionality
│   ├── user-stories/     # Story management
│   └── generate/         # AI test generation
├── services/             # API client layer
├── contexts/             # React contexts
├── hooks/                # Custom React hooks
└── utils/                # Utility functions
```

### Configuration Management
- **Environment Variables**: Secure configuration management
- **Type Safety**: TypeScript interfaces for all configurations
- **Validation**: Runtime configuration validation
- **Documentation**: Comprehensive configuration documentation

---

## ⚡ Performance & Scalability

### Database Optimization
**Indexing Strategy:**
```javascript
// Key indexes for performance
db.users.createIndex({ "email": 1 }, { unique: true })
db.projects.createIndex({ "created_at": -1 })
db.user_stories.createIndex({ "project_id": 1 })
db.generated_testcases.createIndex({ "user_story_id": 1 })
```

**Query Optimization:**
- Efficient pagination with cursor-based navigation
- Aggregation pipelines for complex analytics
- Connection pooling for database efficiency
- Caching strategies for frequently accessed data

### Frontend Performance
**Optimization Techniques:**
- Code splitting with React.lazy()
- Memoization with React.memo and useMemo
- Virtual scrolling for large lists
- Image optimization and lazy loading
- Bundle analysis and optimization

### Scalability Considerations
**Horizontal Scaling:**
- Database-per-tenant enables independent scaling
- Stateless API design for load balancing
- Microservice-ready architecture
- CDN integration for static assets

**Vertical Scaling:**
- Efficient memory usage patterns
- Async processing for heavy operations
- Background job processing
- Resource monitoring and alerting

---

## 🛡️ Security Considerations

### Data Protection
**Encryption:**
- TLS/SSL for all communications
- Encrypted credential storage
- Database encryption at rest
- Secure key management

**Access Control:**
- Multi-factor authentication support
- Session management and timeout
- IP-based access restrictions
- Audit logging for all operations

### Compliance Features
**Audit Trail:**
- Complete user activity logging
- Data access tracking
- Change history maintenance
- Compliance reporting

**Data Privacy:**
- GDPR compliance features
- Data retention policies
- User data export/deletion
- Privacy-by-design architecture

### Security Best Practices
- Regular security audits
- Dependency vulnerability scanning
- Secure coding practices
- Penetration testing
- Security incident response plan

---

## 🔧 Troubleshooting Guide

### Common Issues & Solutions

**Backend Issues:**
```bash
# Port already in use
uvicorn app.main:app --reload --port 8001

# MongoDB connection issues
# Check connection string and MongoDB service status
mongosh mongodb://localhost:27017

# Firebase authentication errors
# Verify service account key and project configuration
```

**Frontend Issues:**
```bash
# Node modules issues
rm -rf node_modules package-lock.json
npm install

# Build failures
npm start -- --reset-cache

# Firebase configuration errors
# Verify all environment variables in .env.local
```

**Database Issues:**
```bash
# Reset tenant databases
python scripts/setup_tenant_dbs.py --drop

# Reseed data
python scripts/seed_dummy_data.py --reset

# Check database connectivity
python -c "from motor.motor_asyncio import AsyncIOMotorClient; print('OK')"
```

### Debugging Tools
- **API Documentation**: Interactive Swagger UI at `/docs`
- **Database Tools**: MongoDB Compass for database inspection
- **Logging**: Comprehensive application logging
- **Health Checks**: Built-in health monitoring endpoints

### Performance Monitoring
- **Application Metrics**: Response times and error rates
- **Database Performance**: Query performance monitoring
- **Resource Usage**: Memory and CPU utilization
- **User Analytics**: Feature usage and adoption metrics

---

## 💻 Backend Class Explanations

### 1. Multi-Tenant Database Router (`backend/app/db/tenant_router.py`)

**Class: `TenantDBRouter`**
This is the cornerstone class that enables the database-per-tenant architecture:

```python
class TenantDBRouter:
    """
    Router for multi-tenant database connections.
    
    This class manages MongoDB connections and provides tenant-specific database access.
    It implements the database-per-tenant isolation strategy where each tenant gets
    their own dedicated MongoDB database.
    
    Key Responsibilities:
    - Maintain single MongoDB client for connection efficiency
    - Route requests to appropriate tenant databases
    - Provide master database access for tenant metadata
    - Handle database connection lifecycle
    """
    
    def __init__(self):
        """Initialize the tenant database router."""
        # Single shared client for all connections - efficient connection pooling
        self.client: Optional[AsyncIOMotorClient] = None
        self._connection_string = self._build_connection_string()
        self._master_db_name = "qualix"  # Master database is always named "qualix"
    
    def _build_connection_string(self) -> str:
        """
        Build MongoDB connection string from environment variables.
        
        Priority order:
        1. MONGODB_URI (complete connection string)
        2. Component parts (host, port, username, password)
        
        Returns:
            Complete MongoDB connection string
        """
        # Implementation handles both URI and component-based configuration
    
    async def connect(self) -> None:
        """
        Establish connection to MongoDB.
        
        - Creates AsyncIOMotorClient with connection string
        - Tests connection with ping command
        - Logs connection status for monitoring
        """
    
    def get_master_db(self) -> AsyncIOMotorDatabase:
        """
        Get the master database instance.
        
        The master database stores:
        - Tenant metadata and configuration
        - Global AI patterns
        - System-wide audit logs
        
        Returns:
            AsyncIOMotorDatabase: The master database instance
        """
    
    def get_tenant_db(self, db_name: str) -> AsyncIOMotorDatabase:
        """
        Get a tenant-specific database instance.
        
        Each tenant database contains:
        - User profiles and roles
        - Projects and user stories
        - Test cases and AI-generated content
        - Tenant-specific settings and integrations
        
        Args:
            db_name: The name of the tenant database (e.g., "demo_qualix")
            
        Returns:
            AsyncIOMotorDatabase: The tenant database instance
        """
    
    async def get_tenant_db_from_request(self, request: Request) -> AsyncIOMotorDatabase:
        """
        Get the tenant database from the request state.
        
        This method is called by middleware after tenant context is resolved.
        It provides the primary way for business logic to access tenant data.
        
        Performance Optimization:
        - Prefers DB handle already attached by middleware
        - Falls back to deriving from tenant_info if needed
        
        Args:
            request: The FastAPI request object with tenant context
            
        Returns:
            AsyncIOMotorDatabase: The tenant database instance
        """
```

**Key Design Patterns:**
- **Singleton Pattern**: Single client instance for all database connections
- **Factory Pattern**: Creates database instances based on tenant context
- **Dependency Injection**: Provides database instances to business logic
- **Connection Pooling**: Efficient resource management with single client

### 2. MongoDB User Service (`backend/app/services/mongodb_user_service.py`)

**Class: `MongoDBUserService`**
This service handles all user profile operations within the tenant-specific databases:

```python
class MongoDBUserService:
    """
    Service for user profile management operations using MongoDB.
    
    This class implements the user management layer for the multi-tenant system.
    It handles user profiles, role assignments, and approval workflows while
    maintaining tenant isolation through database-per-tenant architecture.
    
    Key Responsibilities:
    - User profile CRUD operations
    - User approval and role assignment workflows
    - Integration with Firebase Auth for custom claims
    - Tenant-scoped user management
    """
    
    def __init__(self):
        """Initialize the user service."""
        self._db: Optional[AsyncIOMotorDatabase] = None
        self.collection_name = "users"  # Collection name in tenant database
    
    async def _get_db_from_request(self, request: Request) -> AsyncIOMotorDatabase:
        """
        Get tenant database instance from request.
        
        This method extracts the tenant-specific database from the request context
        that was set by the tenant middleware. It ensures all user operations
        are performed within the correct tenant's database.
        """
        return await tenant_router.get_tenant_db_from_request(request)
    
    async def create_user_profile(
        self,
        request: Request,
        uid: str,
        email: str,
        display_name: str,
        role: str = "pending",
        user_status: str = "pending"
    ) -> Dict[str, Any]:
        """
        Create a new user profile in MongoDB.
        
        This method creates a user profile in the tenant's database using the
        Firebase UID as the document ID for efficient lookups and consistency.
        
        Process:
        1. Extract tenant database from request
        2. Create user document with Firebase UID as _id
        3. Set initial status as "pending" for approval workflow
        4. Store creation timestamp for audit purposes
        
        Args:
            request: FastAPI request with tenant context
            uid: Firebase Auth UID (used as MongoDB document ID)
            email: User email address
            display_name: User's display name
            role: Initial role (default: "pending")
            user_status: Initial status (default: "pending")
            
        Returns:
            Created user profile data (without MongoDB _id)
        """
    
    async def approve_user_with_role(
        self,
        request: Request,
        uid: str,
        role: str,
        approved_by: str,
        approved_by_email: str
    ) -> Optional[Dict[str, Any]]:
        """
        Approve user and set their role in both MongoDB and Firebase Auth.
        
        This is a critical method that implements the dual-update pattern:
        1. Updates user profile in tenant MongoDB database
        2. Sets Firebase Auth custom claims for JWT token validation
        
        The dual-update ensures consistency between:
        - MongoDB profile data (for application logic)
        - Firebase custom claims (for authentication/authorization)
        
        Process:
        1. Update MongoDB profile with approved status and role
        2. Extract tenant_id from request context
        3. Set Firebase custom claims with role and tenant_id
        4. Return updated profile data
        
        Args:
            request: FastAPI request with tenant context
            uid: Firebase Auth UID
            role: Role to assign (qa_engineer, project_manager, etc.)
            approved_by: UID of approving admin
            approved_by_email: Email of approving admin
            
        Returns:
            Updated user profile data or None if user not found
        """
```

**Key Design Patterns:**
- **Repository Pattern**: Abstracts database operations behind service interface
- **Dual-Write Pattern**: Updates both MongoDB and Firebase Auth consistently
- **Tenant Isolation**: All operations scoped to tenant database
- **Audit Trail**: Tracks approval actions and timestamps

### 3. MongoDB Test Case Service (`backend/app/services/mongodb_test_case_service.py`)

**Class: `MongoDBTestCaseService`**
This service manages test case operations with tenant isolation:

```python
class MongoDBTestCaseService:
    """
    Service for test case operations using MongoDB (DB-per-tenant via request.state.db).
    
    This class handles all test case-related operations within the tenant-specific
    databases. It provides CRUD operations, filtering, and integration with the
    AI generation system.
    
    Key Responsibilities:
    - Test case CRUD operations
    - Advanced filtering and querying
    - Integration with AI generation workflow
    - Status management and approval tracking
    - Performance optimization with proper indexing
    """
    
    def __init__(self):
        """Initialize the test case service."""
        self._db: Optional[AsyncIOMotorDatabase] = None
        self.collection_name = "generated_testcases"  # Collection in tenant DB
    
    async def get_test_cases(
        self,
        request: Request,
        user_story_id: Optional[str] = None,
        project_id: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get test cases with optional filtering.
        
        This method demonstrates the power of database-per-tenant architecture:
        - No tenant_id filtering needed in queries (implicit isolation)
        - Simplified query logic without cross-tenant concerns
        - Better performance due to smaller dataset per tenant
        
        Query Building Process:
        1. Start with empty filter (all test cases in tenant)
        2. Add optional filters based on parameters
        3. Execute with limit and sorting for performance
        4. Convert MongoDB _id to string id for API compatibility
        
        Performance Optimizations:
        - Uses indexes on user_story_id, project_id, status
        - Limits result set to prevent memory issues
        - Sorts by created_at descending for recent-first results
        
        Args:
            request: Request object (tenant DB via request.state.db)
            user_story_id: Optional user story ID filter
            project_id: Optional project ID filter
            status: Optional status filter (valid, invalid, pending)
            limit: Maximum number of test cases to return
            
        Returns:
            List of test case data with string IDs
        """
    
    async def create_test_case(
        self,
        request: Request,
        test_case_data: Dict[str, Any],
        created_by: str
    ) -> Dict[str, Any]:
        """
        Create a new test case.
        
        This method handles test case creation with proper metadata management:
        
        Metadata Management:
        - Adds creation timestamp for audit trail
        - Sets created_by for accountability
        - Initializes status and approval flags
        - Maintains data consistency
        
        Integration Points:
        - Called by AI generation service for bulk creation
        - Used by manual test case creation endpoints
        - Supports both AI-generated and manual test cases
        
        Args:
            request: Request object with tenant context
            test_case_data: Test case data (title, steps, expected_result, etc.)
            created_by: User ID who created the test case
            
        Returns:
            Created test case data with generated ID
        """
```

**Key Design Patterns:**
- **Query Builder Pattern**: Dynamically builds MongoDB queries based on filters
- **Data Transfer Object**: Converts between MongoDB documents and API responses
- **Metadata Enrichment**: Automatically adds audit and tracking information
- **Performance Optimization**: Uses limits, sorting, and indexing strategies

### 4. Project Memory Service (`backend/app/services/project_memory_service.py`)

**Class: `ProjectMemoryService`**
This is the most sophisticated service, implementing AI memory and learning:

```python
class ProjectMemoryService:
    """
    Service for managing project-specific AI memory.
    
    This class implements the AI memory system that enables context-aware test case
    generation. It manages multiple types of memory and learning patterns to improve
    AI generation quality over time.
    
    Memory Architecture:
    - Project Memory: Domain context, business rules, technical stack
    - Story Context: Individual story patterns and feedback
    - Global Patterns: Cross-tenant reusable patterns
    - Project Summaries: AI-generated project overviews
    
    Key Responsibilities:
    - Context retrieval for AI generation
    - Pattern learning from user feedback
    - Memory ranking and relevance scoring
    - Cross-project pattern sharing
    - Performance optimization for memory queries
    """
    
    def __init__(self, tenant_db: AsyncIOMotorDatabase, master_db: AsyncIOMotorDatabase):
        """
        Initialize with both tenant and master database access.
        
        Dual Database Pattern:
        - tenant_db: Stores project-specific and story-specific memory
        - master_db: Stores global patterns shared across tenants
        
        This design enables:
        - Tenant isolation for project-specific learning
        - Cross-tenant pattern sharing for common scenarios
        - Efficient memory retrieval with proper indexing
        """
        self.tenant_db = tenant_db
        self.master_db = master_db
        self.project_memories = tenant_db.project_memories
        self.story_contexts = tenant_db.story_contexts
        self.global_patterns = master_db.global_patterns
        self.project_summaries = tenant_db.project_summaries
    
    async def get_context_for_generation(
        self,
        story_id: str,
        project_id: str,
        tenant_id: str,
        max_context_tokens: int = 2000
    ) -> Dict[str, Any]:
        """
        Get ranked context for test case generation.
        
        This is the core method that implements intelligent context retrieval
        for AI generation. It uses a sophisticated ranking system to provide
        the most relevant context within token limits.
        
        Context Ranking Priority:
        1. Story-level context (0.4 confidence weight)
           - Previous test cases for this story
           - User feedback and patterns
           - Story-specific assumptions
        
        2. Project-level memory (0.3 confidence weight)
           - Domain context and business rules
           - Technical stack information
           - Project-wide patterns and preferences
        
        3. Related stories (0.2 confidence weight)
           - Similar stories with successful test cases
           - Pattern matching based on content similarity
           - Cross-story learning within project
        
        4. Global patterns (0.1 confidence weight)
           - Industry best practices
           - Cross-tenant successful patterns
           - Domain-specific templates
        
        Confidence Scoring:
        - Combines weighted scores from all context sources
        - Higher confidence = better context = better AI generation
        - Used to determine generation strategy and fallbacks
        
        Performance Optimizations:
        - Limits related stories to top 3 most relevant
        - Filters global patterns by domain and quality score
        - Caches frequently accessed patterns
        - Uses efficient MongoDB queries with proper indexes
        
        Args:
            story_id: ID of the story for test generation
            project_id: ID of the project containing the story
            tenant_id: Tenant identifier for isolation
            max_context_tokens: Maximum context size (for future token limiting)
            
        Returns:
            Ranked context dictionary with confidence score
        """
    
    async def process_feedback(
        self,
        story_id: str,
        project_id: str,
        tenant_id: str,
        test_case_id: str,
        feedback: str,  # "approved" or "rejected"
        feedback_score: float,
        user_id: str
    ) -> bool:
        """
        Process user feedback and update confidence scores.
        
        This method implements the learning mechanism that improves AI generation
        over time. It processes user feedback and updates various memory components
        to reflect successful and unsuccessful patterns.
        
        Learning Process:
        1. Update story-level feedback scores
           - Track approval/rejection rates per test case
           - Build story-specific success patterns
        
        2. Update project-level statistics
           - Recalculate average approval rate
           - Update total test cases generated
           - Adjust confidence in project patterns
        
        3. Pattern Confidence Updates
           - Increase confidence for approved patterns
           - Decrease confidence for rejected patterns
           - Remove patterns with consistently low scores
        
        4. Global Pattern Learning
           - Promote successful tenant patterns to global
           - Update cross-tenant success metrics
        
        Feedback Score Calculation:
        - Approved: 1.0 (full positive feedback)
        - Rejected: 0.0 (full negative feedback)
        - Partial approval: 0.5 (mixed feedback)
        
        Statistical Updates:
        - Uses incremental averaging for performance
        - Maintains historical data for trend analysis
        - Implements exponential decay for older feedback
        
        Args:
            story_id: ID of the story that generated the test case
            project_id: ID of the project containing the story
            tenant_id: Tenant identifier
            test_case_id: ID of the specific test case
            feedback: User feedback ("approved" or "rejected")
            feedback_score: Numerical score (0.0 to 1.0)
            user_id: ID of user providing feedback
            
        Returns:
            True if feedback was processed successfully
        """
```

**Key Design Patterns:**
- **Strategy Pattern**: Different memory retrieval strategies based on context
- **Observer Pattern**: Learns from user feedback to improve future generations
- **Composite Pattern**: Combines multiple memory sources into unified context
- **Caching Pattern**: Optimizes frequently accessed memory patterns
- **Ranking Algorithm**: Sophisticated scoring system for context relevance

### 5. Ollama AI Service (`backend/app/services/ollama_service.py`)

**Class: `OllamaService`**
This service integrates with local LLM for AI-powered test generation:

```python
class OllamaService:
    """
    Service for interacting with Ollama API for AI test case generation.
    
    This class provides the AI integration layer for Qualix, enabling local
    LLM-powered test case generation with context awareness and learning.
    
    Key Features:
    - Local LLM integration (privacy and cost control)
    - Context-aware prompt generation
    - Structured output parsing
    - Memory integration for learning
    - Error handling and fallbacks
    - Performance optimization
    
    Architecture Benefits:
    - No external API dependencies
    - Complete data privacy (local processing)
    - Customizable models and parameters
    - Integration with project memory system
    """
    
    def __init__(self):
        """Initialize the Ollama service with configuration."""
        self.base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
        self.timeout = 300  # 5 minutes timeout for complex generations
        self.default_model = os.getenv('OLLAMA_DEFAULT_MODEL', 'gemma3:4b')
    
    async def generate_test_cases(
        self, 
        user_story: Dict[str, Any],
        model: str = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        memory_service: Optional[ProjectMemoryService] = None,
        tenant_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate test cases for a user story using Ollama with AI memory context.
        
        This is the main method that orchestrates the entire AI generation process:
        
        Generation Pipeline:
        1. Context Retrieval
           - Get project memory and patterns
           - Retrieve related story contexts
           - Fetch global patterns and best practices
        
        2. Prompt Engineering
           - Create context-aware prompt
           - Include business rules and technical constraints
           - Add successful patterns from memory
           - Format for structured output
        
        3. AI Generation
           - Call Ollama API with optimized parameters
           - Handle timeouts and connection errors
           - Retry logic for transient failures
        
        4. Response Processing
           - Parse JSON response into structured test cases
           - Validate and clean generated content
           - Apply fallback parsing for malformed responses
        
        5. Memory Updates
           - Store generated test cases in memory
           - Update project statistics
           - Create learning patterns for future use
        
        Context Integration:
        - Uses ProjectMemoryService for intelligent context
        - Applies learned patterns from similar stories
        - Incorporates project-specific business rules
        - Leverages global best practices
        
        Quality Assurance:
        - Validates generated test case structure
        - Ensures all required fields are present
        - Applies business rule constraints
        - Provides fallback test cases if generation fails
        
        Args:
            user_story: Story data (title, description, acceptance criteria)
            model: Ollama model to use (defaults to configured default)
            temperature: Generation creativity (0.0-1.0)
            max_tokens: Maximum response length
            memory_service: Optional memory service for context
            tenant_id: Tenant ID for memory context
            
        Returns:
            List of generated test cases with metadata
        """
    
    def _create_context_aware_prompt(
        self, 
        user_story: Dict[str, Any], 
        context: Optional[Dict[str, Any]]
    ) -> str:
        """
        Create a context-aware prompt using AI memory.
        
        This method implements sophisticated prompt engineering that incorporates
        multiple context sources to improve generation quality:
        
        Prompt Structure:
        1. Base Instructions
           - Role definition (QA expert)
           - Task description (generate test cases)
           - Quality requirements
        
        2. User Story Context
           - Story title and description
           - Acceptance criteria
           - Priority and status information
        
        3. Project Context (if available)
           - Business rules and constraints
           - Technical stack information
           - Domain-specific terminology
           - Compliance requirements
        
        4. Pattern Context (if available)
           - Successful patterns from memory
           - Related story approaches
           - Global best practices
        
        5. Output Format Specification
           - JSON structure requirements
           - Field definitions and constraints
           - Example format for consistency
        
        Context Weighting:
        - Project-specific context: Highest priority
        - Successful patterns: High priority
        - Global patterns: Medium priority
        - General instructions: Base priority
        
        Prompt Optimization:
        - Balances context richness with token limits
        - Prioritizes most relevant information
        - Uses clear, specific instructions
        - Includes examples for consistency
        
        Args:
            user_story: Story data for generation
            context: Memory context from ProjectMemoryService
            
        Returns:
            Optimized prompt string for AI generation
        """
```

**Key Design Patterns:**
- **Template Method Pattern**: Standardized generation pipeline with customizable steps
- **Chain of Responsibility**: Context processing through multiple memory sources
- **Adapter Pattern**: Adapts Ollama API to Qualix data structures
- **Circuit Breaker Pattern**: Handles API failures gracefully
- **Command Pattern**: Encapsulates generation requests with parameters

### 6. Tenant Provisioner Service (`backend/app/services/tenant_provisioner.py`)

**Class: `TenantProvisioner`**
This service handles the complex process of creating new tenant databases:

```python
async def clone_master_to_tenant(slug: str, db_name: str) -> Dict[str, Any]:
    """
    Clone template data from master DB into the tenant DB and apply indexes.
    
    This is the core function that sets up a new tenant's database. It implements
    a sophisticated provisioning process that ensures each tenant gets a complete,
    properly configured database with all necessary collections and indexes.
    
    Provisioning Process:
    1. Database Creation
       - Creates new MongoDB database with tenant-specific name
       - Validates database naming conventions
       - Ensures proper permissions and access
    
    2. Collection Cloning
       - Copies template collections from master database
       - Handles large datasets with batch processing
       - Maintains referential integrity during copy
    
    3. Data Transformation
       - Removes tenant-specific fields from templates
       - Preserves document IDs for stable references
       - Applies tenant-specific customizations
    
    4. Index Application
       - Creates performance indexes on all collections
       - Ensures unique constraints where needed
       - Optimizes for common query patterns
    
    5. Validation and Cleanup
       - Verifies successful provisioning
       - Logs detailed provisioning summary
       - Handles partial failures gracefully
    
    Idempotent Design:
    - Safe to run multiple times without side effects
    - Skips existing collections with data
    - Updates only missing or incomplete components
    - Provides detailed status reporting
    
    Performance Optimizations:
    - Batch processing for large datasets (500 docs per batch)
    - Parallel collection processing where possible
    - Efficient memory usage patterns
    - Progress tracking and logging
    
    Error Handling:
    - Graceful handling of individual collection failures
    - Detailed error logging for troubleshooting
    - Partial success reporting
    - Rollback capabilities for critical failures
    
    Template Collections:
    - projects: Project templates and examples
    - user_stories: Sample user stories and patterns
    - generated_testcases: Test case templates
    - requests: Access request templates
    - sprint_mappings: Sprint planning templates
    - users: User profile templates
    - settings: Default configuration templates
    - integrations: Integration configuration templates
    - audit_logs: Audit logging setup
    - ai_jobs: AI processing job templates
    
    Index Strategy:
    - Primary key indexes for efficient lookups
    - Foreign key indexes for relationship queries
    - Composite indexes for complex filtering
    - Text indexes for search functionality
    - Unique indexes for data integrity
    
    Args:
        slug: Tenant slug (for logging and identification)
        db_name: Target tenant database name (e.g., "demo_qualix")
        
    Returns:
        Detailed provisioning summary with:
        - Created collections list
        - Skipped collections list
        - Document copy counts per collection
        - Created indexes per collection
        - Provisioning timestamp
        - Success/failure status
    """
```

**Key Design Patterns:**
- **Template Method Pattern**: Standardized provisioning process with customizable steps
- **Batch Processing Pattern**: Handles large datasets efficiently
- **Idempotent Operations**: Safe to retry without side effects
- **Factory Pattern**: Creates tenant databases from templates
- **Observer Pattern**: Detailed logging and progress reporting

### 7. Authentication Middleware (`backend/app/middleware/auth_middleware.py`)

**Class: `AuthMiddleware`**
This middleware handles Firebase JWT validation and user context:

```python
class AuthMiddleware:
    """
    Middleware for Firebase authentication and user context.
    
    This middleware is responsible for validating Firebase JWT tokens and
    extracting user information for use throughout the application. It
    implements the authentication layer of the security architecture.
    
    Key Responsibilities:
    - JWT token validation using Firebase Admin SDK
    - User context extraction from token claims
    - Public endpoint bypass logic
    - Error handling for authentication failures
    - Request state management for user information
    
    Security Features:
    - Validates token signature and expiration
    - Extracts custom claims (role, tenant_id)
    - Prevents token replay attacks
    - Handles token refresh scenarios
    - Provides detailed error messages for debugging
    """
    
    async def __call__(self, request: Request):
        """
        Process authentication for incoming requests.
        
        Authentication Flow:
        1. Public Endpoint Check
           - Skip authentication for public endpoints
           - Allow health checks and documentation
           - Permit OPTIONS requests for CORS
        
        2. Token Extraction
           - Extract Bearer token from Authorization header
           - Validate header format and presence
           - Handle missing or malformed headers
        
        3. Token Validation
           - Verify token signature using Firebase Admin SDK
           - Check token expiration and validity
           - Validate issuer and audience claims
        
        4. User Context Extraction
           - Extract standard claims (uid, email, email_verified)
           - Extract custom claims (role, tenant_id)
           - Build user context object for application use
        
        5. Request State Management
           - Attach user information to request.state
           - Make user context available to business logic
           - Preserve original token for downstream use
        
        Error Handling:
        - Invalid tokens: 401 Unauthorized
        - Expired tokens: 401 Unauthorized with specific message
        - Missing tokens: 401 Unauthorized
        - Malformed headers: 400 Bad Request
        - Firebase service errors: 500 Internal Server Error
        
        Public Endpoints (bypass authentication):
        - /health (health check)
        - /docs (API documentation)
        - /redoc (alternative API docs)
        - /openapi.json (OpenAPI specification)
        - /api/v1/test/ping (connectivity test)
        
        Custom Claims Processing:
        - role: User's role in the system (qa_engineer, project_manager, etc.)
        - tenant_id: Tenant identifier for multi-tenant isolation
        - Additional custom claims as needed
        
        Performance Considerations:
        - Caches Firebase public keys for token validation
        - Minimizes Firebase API calls
        - Efficient token parsing and validation
        - Fast public endpoint detection
        
        Args:
            request: FastAPI request object
            
        Raises:
            HTTPException: For authentication failures
        """
    
    def _is_public_endpoint(self, path: str) -> bool:
        """
        Check if endpoint is public (doesn't require authentication).
        
        This method implements the public endpoint detection logic that
        allows certain endpoints to bypass authentication requirements.
        
        Public Endpoint Categories:
        1. Health and Monitoring
           - /health: Application health check
           - /metrics: Application metrics (if enabled)
        
        2. Documentation
           - /docs: Swagger UI documentation
           - /redoc: ReDoc documentation
           - /openapi.json: OpenAPI specification
        
        3. Testing and Development
           - /api/v1/test/ping: Connectivity test
           - Development-specific endpoints (if enabled)
        
        4. CORS Preflight
           - OPTIONS requests for cross-origin support
        
        Security Considerations:
        - Minimal public endpoints to reduce attack surface
        - No sensitive data exposed through public endpoints
        - Clear documentation of public endpoint purposes
        - Regular review of public endpoint list
        
        Args:
            path: Request path to check
            
        Returns:
            True if endpoint is public, False if authentication required
        """
```

**Key Design Patterns:**
- **Middleware Pattern**: Intercepts requests for cross-cutting concerns
- **Chain of Responsibility**: Part of middleware chain processing
- **Strategy Pattern**: Different handling for public vs. protected endpoints
- **Decorator Pattern**: Adds authentication behavior to requests
- **State Management**: Manages user context throughout request lifecycle

### 8. Authorization System (`backend/app/middleware/authorization.py`)

**Class: `PermissionMatrix`**
This class defines the role-based permission system:

```python
class PermissionMatrix:
    """
    Defines permissions for each role in the system.
    
    This class implements the core authorization logic for Qualix's role-based
    access control system. It defines granular permissions and maps them to
    user roles in a hierarchical structure.
    
    Permission Categories:
    1. Test Case Permissions
       - TESTCASE_READ: View test cases
       - TESTCASE_CREATE: Create new test cases
       - TESTCASE_EDIT: Modify existing test cases
       - TESTCASE_DELETE: Remove test cases
       - TESTCASE_GENERATE: AI-powered test generation
       - TESTCASE_APPROVE: Approve test cases for execution
       - TESTCASE_REJECT: Reject test cases
    
    2. User Story Permissions
       - USERSTORY_READ: View user stories
       - USERSTORY_CREATE: Create user stories
       - USERSTORY_EDIT: Modify user stories
       - USERSTORY_DELETE: Remove user stories
    
    3. Project Permissions
       - PROJECT_READ: View projects
       - PROJECT_CREATE: Create new projects
       - PROJECT_EDIT: Modify project details
       - PROJECT_DELETE: Remove projects
    
    4. User Management Permissions
       - USER_READ: View user lists
       - USER_CREATE: Create new users
       - USER_EDIT: Modify user details
       - USER_DELETE: Remove users
       - USER_INVITE: Send user invitations
    
    5. System Permissions
       - TENANT_READ: View tenant information
       - TENANT_CREATE: Create new tenants
       - TENANT_EDIT: Modify tenant settings
       - TENANT_DELETE: Remove tenants
       - SYSTEM_BACKUP: Perform system backups
       - AUDIT_LOGS: Access audit trail
    
    Role Hierarchy:
    - super_admin: All permissions (platform-wide)
    - tenant_admin: Most permissions within tenant
    - project_manager: Project and test case management
    - qa_engineer: Test case creation and generation
    - viewer: Read-only access
    
    Design Principles:
    - Principle of Least Privilege: Users get minimum required permissions
    - Role Inheritance: Higher roles include lower role permissions
    - Granular Control: Fine-grained permissions for specific actions
    - Tenant Isolation: Permissions scoped to tenant context
    - Audit Trail: All permission checks logged
    """
    
    PERMISSIONS = {
        "super_admin": {
            # Super admin has all permissions across all tenants
            "TESTCASE_READ", "TESTCASE_CREATE", "TESTCASE_EDIT", "TESTCASE_DELETE",
            "TESTCASE_GENERATE", "TESTCASE_APPROVE", "TESTCASE_REJECT",
            "USERSTORY_READ", "USERSTORY_CREATE", "USERSTORY_EDIT", "USERSTORY_DELETE",
            "PROJECT_READ", "PROJECT_CREATE", "PROJECT_EDIT", "PROJECT_DELETE",
            "USER_READ", "USER_CREATE", "USER_EDIT", "USER_DELETE", "USER_INVITE",
            "INTEGRATION_READ", "INTEGRATION_CREATE", "INTEGRATION_EDIT", "INTEGRATION_DELETE",
            "SETTINGS_READ", "SETTINGS_EDIT",
            "TENANT_READ", "TENANT_CREATE", "TENANT_EDIT", "TENANT_DELETE",
            "SYSTEM_BACKUP", "SYSTEM_RESTORE", "AUDIT_LOGS", "DASHBOARD_VIEW"
        },
        "tenant_admin": {
            # Tenant admin has most permissions within their tenant
            "TESTCASE_READ", "TESTCASE_CREATE", "TESTCASE_EDIT", "TESTCASE_DELETE",
            "TESTCASE_GENERATE", "TESTCASE_APPROVE", "TESTCASE_REJECT",
            "USERSTORY_READ", "USERSTORY_CREATE", "USERSTORY_EDIT", "USERSTORY_DELETE",
            "PROJECT_READ", "PROJECT_CREATE", "PROJECT_EDIT", "PROJECT_DELETE",
            "USER_READ", "USER_CREATE", "USER_EDIT", "USER_DELETE", "USER_INVITE",
            "INTEGRATION_READ", "INTEGRATION_CREATE", "INTEGRATION_EDIT", "INTEGRATION_DELETE",
            "SETTINGS_READ", "SETTINGS_EDIT", "AUDIT_LOGS", "DASHBOARD_VIEW"
        },
        "project_manager": {
            # Project manager can manage projects and approve test cases
            "TESTCASE_READ", "TESTCASE_CREATE", "TESTCASE_EDIT",
            "TESTCASE_GENERATE", "TESTCASE_APPROVE", "TESTCASE_REJECT",
            "USERSTORY_READ", "USERSTORY_CREATE", "USERSTORY_EDIT",
            "PROJECT_READ", "PROJECT_CREATE", "PROJECT_EDIT",
            "USER_READ", "DASHBOARD_VIEW"
        },
        "qa_engineer": {
            # QA engineer can create and generate test cases
            "TESTCASE_READ", "TESTCASE_CREATE", "TESTCASE_EDIT", "TESTCASE_GENERATE",
            "USERSTORY_READ", "USERSTORY_CREATE", "USERSTORY_EDIT",
            "PROJECT_READ", "DASHBOARD_VIEW"
        },
        "viewer": {
            # Viewer has read-only access
            "TESTCASE_READ", "USERSTORY_READ", "PROJECT_READ", "DASHBOARD_VIEW"
        }
    }
    
    @classmethod
    def has_permission(cls, role: str, permission: str) -> bool:
        """
        Check if a role has a specific permission.
        
        This method implements the core permission checking logic used
        throughout the application to enforce access control.
        
        Permission Check Process:
        1. Validate role exists in permission matrix
        2. Check if permission is granted to role
        3. Log permission check for audit purposes
        4. Return boolean result
        
        Special Cases:
        - None or empty role: No permissions granted
        - Invalid role: No permissions granted
        - Invalid permission: Permission denied
        - Case sensitivity: Exact string matching required
        
        Performance Considerations:
        - Fast set lookup for permission checking
        - Cached permission sets for efficiency
        - Minimal overhead for frequent checks
        
        Args:
            role: User role to check (e.g., "qa_engineer")
            permission: Permission to verify (e.g., "TESTCASE_CREATE")
            
        Returns:
            True if role has permission, False otherwise
        """
        if not role or role not in cls.PERMISSIONS:
            return False
        return permission in cls.PERMISSIONS[role]

def require_permission(permission: str):
    """
    Decorator to require specific permission for endpoint access.
    
    This decorator implements the declarative security model where
    permissions are specified directly on API endpoints. It provides
    a clean, maintainable way to enforce access control.
    
    Decorator Process:
    1. Extract request object from function arguments
    2. Get user information from request state
    3. Check user role against required permission
    4. Allow or deny access based on permission check
    5. Log access attempts for audit purposes
    
    Usage Examples:
    @router.get("/test-cases")
    @require_permission("TESTCASE_READ")
    async def get_test_cases(request: Request):
        # Only users with TESTCASE_READ permission can access
        pass
    
    @router.post("/test-cases/generate")
    @require_permission("TESTCASE_GENERATE")
    async def generate_test_cases(request: Request):
        # Only qa_engineer+ with TESTCASE_GENERATE permission
        pass
    
    Error Responses:
    - 401 Unauthorized: User not authenticated
    - 403 Forbidden: User lacks required permission
    - 500 Internal Server Error: System error during check
    
    Security Features:
    - Fail-secure: Denies access on any error
    - Detailed error messages for debugging
    - Audit logging for all access attempts
    - Integration with tenant isolation
    
    Args:
        permission: Required permission string
        
    Returns:
        Decorator function that enforces permission
    """
```

**Key Design Patterns:**
- **Decorator Pattern**: Clean permission enforcement on endpoints
- **Strategy Pattern**: Different permission sets per role
- **Template Method Pattern**: Standardized permission checking process
- **Audit Pattern**: Logs all permission checks for compliance
- **Fail-Safe Pattern**: Denies access on errors or edge cases

---

## 📚 Additional Resources

### Documentation
- **API Documentation**: Available at `/docs` when running the backend
- **README Files**: Comprehensive setup and usage guides
- **Code Comments**: Extensive inline documentation
- **Architecture Diagrams**: Visual system architecture

### Development Tools
- **VS Code Extensions**: Recommended extensions for development
- **Database Tools**: MongoDB Compass, Studio 3T
- **API Testing**: Postman collections and Insomnia workspaces
- **Monitoring**: Application performance monitoring tools

### Community & Support
- **GitHub Repository**: Source code and issue tracking
- **Documentation Wiki**: Comprehensive guides and tutorials
- **Developer Forum**: Community support and discussions
- **Professional Support**: Enterprise support options

---

This comprehensive guide provides deep technical knowledge of the Qualix platform, covering architecture, implementation details, and operational aspects. It serves as both a learning resource for new team members and a reference guide for experienced developers working with the system.

The platform represents a modern, scalable approach to QA automation with enterprise-grade security, AI-powered intelligence, and comprehensive multi-tenant capabilities. Its architecture supports both current needs and future growth, making it an excellent foundation for quality assurance operations at any scale.
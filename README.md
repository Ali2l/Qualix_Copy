# Qualix

A comprehensive multi-tenant QA platform for AI-powered test case generation and management with enterprise-grade security and scalability.

## Overview

Qualix is a modern Quality Assurance platform that revolutionizes test case management through AI-powered generation, multi-tenant architecture, and comprehensive project management capabilities. Built with a robust monorepo structure, it provides enterprise-level security, role-based access control, and seamless integration with popular development tools.

### 🚀 Key Features

#### Core Platform
- **AI-Powered Test Generation**: Generate comprehensive test cases from user stories using local LLM integration (Ollama/Gemma)
- **AI Project Summarization**: Generate intelligent project summaries with key features, open questions, and recommendations based on user stories
- **Multi-Tenant Architecture**: True tenant isolation with dedicated MongoDB databases per organization
- **Role-Based Access Control**: Granular permissions across 5 user roles with secure authentication
- **Project Management**: Complete project lifecycle management with user stories and test case organization
- **Real-time Dashboard**: Analytics and metrics with filtering, reporting, and activity tracking

#### Enterprise Features
- **Tenant Management**: Super admin portal for creating and managing tenant organizations
- **User Management**: Complete user registration, approval, and role assignment workflows
- **Access Control**: Request management system with admin oversight and approval workflows
- **Audit Logging**: Comprehensive activity tracking and audit trails
- **Profile Management**: User profiles with secure password management and forced password changes

#### Integrations & AI
- **Development Tools**: Jira, GitHub, GitLab, Azure DevOps, Asana, Notion integrations
- **AI Providers**: Support for multiple AI models and providers (Ollama, OpenAI, Anthropic)
- **Project Intelligence**: AI-powered project analysis with automated summaries, feature identification, and strategic recommendations
- **API-First Design**: RESTful APIs with comprehensive documentation and testing tools
- **Search & Discovery**: Global search across projects, user stories, and test cases

#### Security & Compliance
- **Database-Per-Tenant**: Complete data isolation for enterprise security
- **Firebase Authentication**: Secure JWT-based authentication with custom claims
- **Encryption**: Secure credential storage and data encryption
- **CORS Protection**: Configurable CORS policies for secure cross-origin requests

### 👥 User Roles & Permissions

| Role | Description | Key Permissions |
|------|-------------|-----------------|
| `super_admin` | Platform administrator | Full system access, tenant management, global oversight, cross-tenant project summaries |
| `tenant_admin` | Organization administrator | Tenant configuration, user management, integrations |
| `project_manager` | Project oversight | Project management, test case approval, reporting |
| `qa_engineer` | QA specialist | Test case creation, user story management, AI generation |
| `viewer` | Read-only access | Dashboard viewing, audit compliance, reporting |

## 🛠️ Technology Stack

### Backend Architecture
- **FastAPI** - High-performance Python web framework with automatic API documentation
- **Python 3.11+** - Modern Python with async/await support and type hints
- **MongoDB** - NoSQL document database with database-per-tenant isolation
- **Firebase Admin SDK** - Authentication and user management with custom claims
- **Pydantic** - Data validation, serialization, and schema enforcement
- **Uvicorn** - Lightning-fast ASGI server with auto-reload for development
- **Motor** - Async MongoDB driver for high-performance database operations
- **httpx** - Modern async HTTP client for external API integrations

### Frontend Architecture
- **React 19.1.0** - Latest React with concurrent features and TypeScript support
- **TypeScript** - Type-safe JavaScript with enhanced developer experience
- **Ant Design Pro** - Enterprise-class UI components and layouts
- **React Router DOM v6** - Declarative routing with nested routes and layouts
- **React Query (TanStack)** - Powerful data fetching, caching, and synchronization
- **Axios** - HTTP client with request/response interceptors and error handling
- **i18next** - Internationalization with RTL support (Arabic/English)

### Database & Authentication
- **MongoDB Atlas/Local** - Scalable NoSQL database with automatic sharding
- **Database-Per-Tenant** - Complete data isolation with dedicated databases per organization
- **Firebase Authentication** - Secure JWT tokens with custom claims for RBAC
- **Pure MongoDB Architecture** - Complete data storage in MongoDB with Firebase Auth for authentication only
- **Connection Pooling** - Efficient database connection management with Motor
- **Automatic Provisioning** - Dynamic tenant database creation and seeding

### AI & Integrations
- **Ollama** - Local LLM integration for AI-powered test case generation and project summarization
- **Gemma 3:4B** - Default AI model for test case generation and project analysis (configurable)
- **Project Intelligence** - AI-powered project analysis with automated summaries, feature identification, and recommendations
- **Multiple AI Providers** - Support for OpenAI, Anthropic, and other providers
- **External APIs** - Jira, GitHub, GitLab, Azure DevOps, Asana, Notion integrations
- **Encryption Service** - Secure credential storage with cryptographic protection

### Development & DevOps
- **Docker** - Containerization for consistent development and deployment
- **Firebase Auth Emulator** - Local development environment for authentication testing (Firestore emulator disabled)
- **Pytest** - Comprehensive testing framework with async support
- **Black & isort** - Code formatting and import organization
- **ESLint & Prettier** - Frontend code quality and formatting
- **GitHub Actions** - CI/CD pipeline for automated testing and deployment

## 📁 Project Structure

```
qualix/
├── backend/                          # FastAPI Backend Application
│   ├── app/
│   │   ├── main.py                   # Application entry point with CORS & middleware
│   │   ├── routes/                   # API endpoint modules
│   │   │   ├── auth_api.py           # Authentication endpoints
│   │   │   ├── dashboard.py          # Dashboard metrics & analytics
│   │   │   ├── user_stories_api.py   # User story management
│   │   │   ├── projects_simple.py    # Project management
│   │   │   ├── project_memory_api.py # AI project summaries & intelligence
│   │   │   ├── admin_*.py            # Admin functionality
│   │   │   └── *_api.py              # Feature-specific APIs
│   │   ├── models/                   # Pydantic data schemas & validation
│   │   │   ├── tenant.py             # Multi-tenant data models
│   │   │   ├── user_story.py         # User story schemas
│   │   │   ├── test_case.py          # Test case models
│   │   │   ├── project_memory.py     # Project intelligence & summary models
│   │   │   └── common.py             # Shared models & enums
│   │   ├── services/                 # Business logic layer
│   │   │   ├── mongodb_*.py          # MongoDB service implementations (pure MongoDB)
│   │   │   ├── ollama_service.py     # AI/LLM integration & project summarization
│   │   │   ├── project_memory_service.py # Project intelligence & memory management
│   │   │   ├── *_service.py          # External API integrations
│   │   │   ├── tenant_provisioner.py # Tenant database management
│   │   │   ├── user_service.py.disabled # Legacy Firestore user service (disabled)
│   │   │   └── seed_service.py.disabled # Legacy Firestore seed service (disabled)
│   │   ├── middleware/               # Request processing middleware
│   │   │   ├── auth_middleware.py    # Firebase authentication
│   │   │   ├── tenant_context.py     # Multi-tenant routing
│   │   │   └── audit_middleware.py   # Activity logging
│   │   ├── db/                       # Database connection & routing
│   │   │   └── tenant_router.py      # Dynamic tenant DB routing
│   │   ├── api/                      # External API integrations
│   │   │   ├── jira_integration.py   # Jira API integration
│   │   │   ├── github_integration.py # GitHub API integration
│   │   │   └── *_integration.py      # Other tool integrations
│   │   └── utils/                    # Utility functions & helpers
│   ├── tests/                        # Comprehensive test suite
│   │   ├── test_*.py                 # Unit & integration tests
│   │   └── conftest.py               # Test configuration & fixtures
│   ├── scripts/                      # Development & deployment scripts
│   │   ├── setup_tenant_dbs.py       # MongoDB database provisioning
│   │   ├── seed_dummy_data.py        # MongoDB test data generation
│   │   ├── dev_helper.py             # Development utilities
│   │   ├── seed_firestore*.py.disabled # Legacy Firestore seeding scripts (disabled)
│   │   └── quick_seed.py.disabled    # Legacy Firestore quick seed (disabled)
│   ├── requirements.txt              # Python dependencies
│   ├── requirements-dev.txt          # Development dependencies
│   ├── pyproject.toml                # Python project configuration
│   └── .env.example                  # Environment variables template
│
├── frontend/                         # React TypeScript Frontend
│   ├── src/
│   │   ├── App.tsx                   # Main application with routing & layout
│   │   ├── index.tsx                 # Application entry point
│   │   ├── firebase.ts               # Firebase configuration & initialization
│   │   ├── pages/                    # Route-based page components
│   │   │   ├── dashboard/            # Analytics dashboard & metrics
│   │   │   ├── admin/                # Super admin functionality
│   │   │   │   ├── AdminDashboardPage.tsx
│   │   │   │   ├── TenantsPage.tsx   # Tenant management
│   │   │   │   └── ActivityLogsPage.tsx
│   │   │   ├── tenant-management/    # Tenant administration
│   │   │   ├── users-management/     # User management & permissions
│   │   │   ├── user-stories/         # User story management
│   │   │   ├── generate/             # AI test case generation
│   │   │   ├── projects/             # Project management
│   │   │   ├── ProjectSummariesPage.tsx # AI-powered project summaries (super admin)
│   │   │   ├── api-integrations/     # External tool integrations
│   │   │   ├── settings/             # Application settings
│   │   │   ├── profile/              # User profile management
│   │   │   ├── auth/                 # Authentication pages
│   │   │   ├── reports/              # Analytics & reporting
│   │   │   └── test/                 # API testing tools
│   │   ├── components/               # Reusable UI components
│   │   │   ├── auth/                 # Authentication components
│   │   │   ├── common/               # Shared UI components
│   │   │   ├── dashboard/            # Dashboard-specific components
│   │   │   └── search/               # Search functionality
│   │   ├── contexts/                 # React context providers
│   │   │   ├── AuthContext.tsx       # Authentication state management
│   │   │   └── ThemeContext.tsx      # Theme & UI state
│   │   ├── services/                 # API client functions
│   │   │   ├── api.ts                # Base API configuration
│   │   │   ├── authService.ts        # Authentication services
│   │   │   └── *Service.ts           # Feature-specific API clients
│   │   ├── hooks/                    # Custom React hooks
│   │   ├── types/                    # TypeScript type definitions
│   │   ├── utils/                    # Utility functions
│   │   ├── styles/                   # CSS & theme configuration
│   │   └── i18n/                     # Internationalization (i18n)
│   ├── public/                       # Static assets
│   ├── package.json                  # Frontend dependencies & scripts
│   ├── tsconfig.json                 # TypeScript configuration
│   ├── .env.local                    # Environment variables
│   └── .eslintrc.json                # ESLint configuration
│
├── terraform/                        # Infrastructure as Code
│   ├── environments/                 # Environment-specific configurations
│   └── modules/                      # Reusable Terraform modules
│
├── docs/                             # Documentation
├── scripts/                          # Project-level scripts
├── .kiro/                            # Kiro AI assistant configuration
├── firebase.json.disabled             # Firebase project configuration (disabled)
├── firestore.rules.disabled           # Firestore security rules (disabled)
├── package-lock.json                 # Root project dependencies
└── README.md                         # This comprehensive guide
```

## 🚀 Getting Started

### Prerequisites

Before setting up the project, ensure you have the following installed:

- **Python 3.11+** - Backend development with async support
- **Node.js 18+** - Frontend development with modern React features
- **MongoDB 6.0+** - Database server (local installation or MongoDB Atlas)
- **Firebase Project** - Authentication service (free tier sufficient)
- **Git** - Version control system
- **Ollama** (Optional) - Local AI model server for test case generation

### System Requirements

- **Memory**: 8GB RAM minimum (16GB recommended for AI features)
- **Storage**: 5GB free space for dependencies and databases
- **Network**: Internet connection for Firebase and external integrations
- **OS**: macOS, Linux, or Windows with WSL2

### 🔧 Backend Setup

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create Python virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Development tools
   ```

4. **Configure environment variables**:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` with your configuration:
   ```bash
   # Firebase Authentication
   FIREBASE_PROJECT_ID=your-project-id
   GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account-key.json
   
   # MongoDB Configuration
   MONGODB_CONNECTION_STRING=mongodb://localhost:27017
   DB_NAME=qualix
   
   # AI Configuration (Optional)
   OLLAMA_BASE_URL=http://localhost:11434
   OLLAMA_DEFAULT_MODEL=gemma3:4b
   
   # Security
   INTEGRATION_SECRET_KEY=your-secret-key-for-encryption
   ```

5. **Set up MongoDB**:
   ```bash
   # Start MongoDB service (macOS with Homebrew)
   brew services start mongodb-community
   
   # Or start manually
   mongod --config /usr/local/etc/mongod.conf
   ```

6. **Initialize tenant databases**:
   ```bash
   python scripts/setup_tenant_dbs.py
   python scripts/seed_dummy_data.py --reset
   ```

7. **Start development server**:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

**Backend Services Available**:
- **API Server**: http://localhost:8000
- **Interactive API Docs**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

### 🎨 Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install Node.js dependencies**:
   ```bash
   npm install
   ```

3. **Configure environment variables**:
   ```bash
   cp .env.example .env.local
   ```
   
   Edit `.env.local` with your Firebase configuration:
   ```bash
   # Firebase Configuration
   REACT_APP_FIREBASE_API_KEY=your-api-key
   REACT_APP_FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
   REACT_APP_FIREBASE_PROJECT_ID=your-project-id
   REACT_APP_FIREBASE_STORAGE_BUCKET=your-project.appspot.com
   REACT_APP_FIREBASE_MESSAGING_SENDER_ID=123456789
   REACT_APP_FIREBASE_APP_ID=1:123456789:web:abcdef123456
   
   # API Configuration
   REACT_APP_API_BASE_URL=http://localhost:8000
   REACT_APP_USE_FIREBASE_EMULATOR=false
   ```

4. **Start development server**:
   ```bash
   npm start
   ```

**Frontend Application Available**:
- **Main Application**: http://localhost:3000
- **Development Build**: Includes hot reload and debugging tools
- **Production Build**: `npm run build` for optimized production bundle

### 🗄️ Database & Authentication Setup

#### MongoDB Configuration

**Option 1: Local MongoDB Installation**
```bash
# macOS with Homebrew
brew tap mongodb/brew
brew install mongodb-community@7.0
brew services start mongodb-community@7.0

# Ubuntu/Debian
wget -qO - https://www.mongodb.org/static/pgp/server-7.0.asc | sudo apt-key add -
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list
sudo apt-get update
sudo apt-get install -y mongodb-org
sudo systemctl start mongod

# Verify installation
mongosh --eval "db.adminCommand('ping')"
```

**Option 2: MongoDB Atlas (Cloud)**
1. Create account at https://cloud.mongodb.com
2. Create a new cluster (free tier available)
3. Configure network access and database user
4. Get connection string and update `MONGODB_CONNECTION_STRING` in `.env`

#### Firebase Authentication Setup

1. **Create Firebase Project**:
   - Go to https://console.firebase.google.com
   - Click "Create a project" and follow the setup wizard
   - Enable Google Analytics (optional)

2. **Enable Authentication**:
   - Navigate to Authentication > Sign-in method
   - Enable "Email/Password" provider
   - Configure authorized domains for production

3. **Generate Service Account Key**:
   - Go to Project Settings > Service accounts
   - Click "Generate new private key"
   - Download the JSON file and update `GOOGLE_APPLICATION_CREDENTIALS` path

4. **Get Web App Configuration**:
   - Go to Project Settings > General
   - Add a web app and copy the configuration
   - Update frontend `.env.local` with the Firebase config values

5. **Configure Custom Claims** (for RBAC):
   ```bash
   cd backend
   python scripts/set_user_claims.py set user@example.com super_admin tenant-001
   ```

#### Database Architecture

**Multi-Tenant Database Structure**:
```
MongoDB Instance
├── qualix (Master Database)
│   ├── tenants (Tenant metadata)
│   └── system_users (Global user data)
├── qualix_tenant_demo (Tenant Database)
│   ├── users (Tenant-specific users)
│   ├── projects (Projects)
│   ├── user_stories (User stories)
│   ├── generated_testcases (Test cases)
│   └── requests (Access requests)
└── qualix_tenant_[subdomain] (Additional tenant databases)
```

**Architecture Benefits**:
- **Firebase Auth**: Secure JWT tokens, social login, password reset (authentication only)
- **MongoDB**: Complete data storage, flexible data modeling, powerful queries, tenant isolation
- **Performance**: Optimized data operations with MongoDB, secure authentication with Firebase
- **Scalability**: Independent scaling of auth and data layers
- **Simplified Stack**: Eliminated Firestore dependency, pure MongoDB for all data operations

## Development Workflow

### Code Organization

- **Backend**: Follow FastAPI best practices with clear separation between routes, models, services, and middleware
- **Frontend**: Use React functional components with TypeScript, organized by pages and reusable components
- **API Design**: RESTful endpoints with consistent naming and response formats
- **Database**: Pure MongoDB with database-per-tenant model for strong isolation
- **Legacy Files**: Firestore-related files are disabled with `.disabled` extension (preserved for reference)

### Recent Feature Additions

#### Architecture Simplification
- **Firestore Removal**: Eliminated Firestore dependency, migrated all data operations to pure MongoDB
- **Simplified Stack**: Streamlined architecture with Firebase Auth for authentication only
- **Performance Optimization**: Improved data operations with unified MongoDB storage
- **Legacy Service Cleanup**: Disabled Firestore-based services and scripts (.disabled files)

#### AI Project Summarization System
- **Intelligent Analysis**: AI-powered project summaries generated from user stories using Ollama/Gemma models
- **Cross-Tenant Overview**: Super admin interface to view and manage project summaries across all tenants
- **Smart Insights**: Automated identification of key features, open questions, and strategic recommendations
- **Approval Workflow**: Project manager approval system with notes and status tracking
- **Memory Management**: Project intelligence storage with versioning and confidence scoring

#### Tenant Management System
- **Admin UI**: Complete tenant creation and management interface for super admins
- **Logo Upload**: Base64 image upload with 300KB size limit and MIME type validation
- **Automatic Provisioning**: Database creation, user setup, and template cloning
- **Onboarding URLs**: Production and local development access URLs generated automatically

#### Profile Management
- **User Profile Page**: Display user information, role details, and account status
- **Password Change**: Secure password update flow with Firebase re-authentication
- **Security Enhancement**: Forced password change requirement for new tenant admins

### Development Environment Setup

#### Prerequisites Verification
Before starting development, ensure you have the required tools installed:

```bash
# Check Python version (3.11+ required)
python3 --version

# Check Node.js version (18+ required)
node --version

# Check npm version
npm --version

# Check Git version
git --version
```

#### Environment Variables Setup

**Backend Environment (.env)**
```bash
# Copy the example file
cd backend
cp .env.example .env

# Required variables:
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_PRIVATE_KEY_ID=your-private-key-id
FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
FIREBASE_CLIENT_EMAIL=your-service-account@your-project.iam.gserviceaccount.com
FIREBASE_CLIENT_ID=your-client-id
FIREBASE_AUTH_URI=https://accounts.google.com/o/oauth2/auth
FIREBASE_TOKEN_URI=https://oauth2.googleapis.com/token
```

**Frontend Environment (.env.local)**
```bash
# Copy the example file
cd frontend
cp .env.example .env.local

# Required variables:
REACT_APP_FIREBASE_API_KEY=your-api-key
REACT_APP_FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
REACT_APP_FIREBASE_PROJECT_ID=your-project-id
REACT_APP_FIREBASE_STORAGE_BUCKET=your-project.appspot.com
REACT_APP_FIREBASE_MESSAGING_SENDER_ID=123456789
REACT_APP_FIREBASE_APP_ID=1:123456789:web:abcdef123456
REACT_APP_API_BASE_URL=http://localhost:8000
```

### Development Commands

#### Backend Development
```bash
# Navigate to backend directory
cd backend

# Create virtual environment (first time only)
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate     # Windows

# Install/update dependencies
pip install -r requirements.txt

# Start development server with auto-reload
uvicorn app.main:app --reload --port 8000

# Start with specific host (for network access)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Run with debug logging
uvicorn app.main:app --reload --port 8000 --log-level debug
```

#### Frontend Development
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm start

# Start on specific port
PORT=3001 npm start

# Build for production
npm run build

# Serve production build locally
npm run serve
```

### Common Development Tasks

#### Running Tests
```bash
# Backend tests using the comprehensive test runner
cd backend
source venv/bin/activate

# Use the comprehensive test runner
python run_tests.py all                    # Run all tests
python run_tests.py unit                   # Run unit tests only
python run_tests.py integration            # Run integration tests only
python run_tests.py coverage               # Generate coverage report
python run_tests.py emulator               # Run emulator-dependent tests
python run_tests.py performance            # Run performance tests
python run_tests.py specific --test-path tests/test_auth.py
python run_tests.py filter --filter "test_login"
python run_tests.py failed                 # Re-run failed tests
python run_tests.py list                   # List all available tests

# MongoDB integration tests
python verify_mongodb_integration.py       # Verify MongoDB integration
python test_frontend_user_stories.py       # Test frontend integration

# Traditional pytest commands
python -m pytest                    # Run all tests
python -m pytest -v                 # Verbose output
python -m pytest tests/test_auth.py # Run specific test file
python -m pytest -k "test_login"    # Run tests matching pattern

# Frontend tests
cd frontend
npm test                            # Interactive test runner
npm test -- --coverage             # Run with coverage report
npm test -- --watchAll=false       # Run once and exit
```

#### Code Quality and Formatting
```bash
# Backend code quality
cd backend
source venv/bin/activate

# Install development tools (if not in requirements.txt)
pip install black isort flake8 mypy

# Format code
black app/                          # Format Python code
isort app/                          # Sort imports

# Lint code
flake8 app/                         # Check style issues
mypy app/                           # Type checking

# Frontend code quality
cd frontend

# Format code (if prettier is configured)
npm run format                      # Format TypeScript/JavaScript
npm run lint                        # Run ESLint
npm run lint:fix                    # Fix auto-fixable lint issues
```

#### Database Management

**Pure MongoDB Architecture:**

Each tenant has its own dedicated MongoDB database with the following collections:

- `users` - User profiles linked to Firebase Auth UIDs with role assignments (MongoDB only)
- `projects` - Project information and metadata (MongoDB only)
- `user_stories` - User story details with project relationships (MongoDB only)
- `generated_testcases` - AI-generated and manual test cases with validation status (MongoDB only)
- `project_summaries` - AI-generated project summaries with approval workflow and versioning (MongoDB only)
- `requests` - Access requests for role assignments and approvals (MongoDB only)
- `sprint_mappings` - Sprint planning and mapping data (MongoDB only)
- `releases` - Release version information (MongoDB only)

A master database (`qualix`) stores tenant metadata (name, subdomain, connection details, status, logos).

**Note**: All data operations now use MongoDB exclusively. Firestore services have been disabled (.disabled files).

**Database Management:**
```bash
# Navigate to backend directory
cd backend
source venv/bin/activate

# Start MongoDB (macOS with Homebrew)
brew services start mongodb-community

# Set up tenant databases with automatic seeding
python scripts/setup_tenant_dbs.py

# Seed realistic dummy data for all tenants
python scripts/seed_dummy_data.py --reset

# Seed specific tenant only
python scripts/seed_dummy_data.py --tenant demo --reset

# Set user claims for Firebase authentication
python scripts/set_user_claims.py set user@example.com super_admin tenant-001
python scripts/set_user_claims.py get user@example.com
python scripts/set_user_claims.py list

# Verify MongoDB integration
python verify_mongodb_integration.py

# Check setup status
python scripts/setup_summary.py
```

#### Development Debugging

**Backend Debugging:**
```bash
# Start with debug mode
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000 --log-level debug

# Check API documentation
# Visit: http://localhost:8000/docs (Swagger UI)
# Visit: http://localhost:8000/redoc (ReDoc)

# Test API endpoints
curl -X GET "http://localhost:8000/health"
```

**Frontend Debugging:**
```bash
# Start with debug information
cd frontend
REACT_APP_DEBUG=true npm start

# Build and analyze bundle
npm run build
npm run analyze  # If configured
```

### Git Workflow

#### Branch Management
```bash
# Create feature branch
git checkout -b feature/your-feature-name

# Create bugfix branch
git checkout -b bugfix/issue-description

# Switch between branches
git checkout main
git checkout feature/your-feature-name
```

#### Commit Guidelines
```bash
# Stage changes
git add .

# Commit with descriptive message
git commit -m "feat: add user authentication middleware"
git commit -m "fix: resolve CORS issue in API endpoints"
git commit -m "docs: update README with setup instructions"

# Push to remote
git push origin feature/your-feature-name
```

### Troubleshooting

#### Common Backend Issues
- **Port already in use**: Change port with `--port 8001`
- **Module not found**: Ensure virtual environment is activated
- **Firebase Auth connection**: Verify environment variables and service account key (authentication only)
- **MongoDB connection**: Check MongoDB service status and connection string
- **CORS errors**: Check CORS configuration in `main.py`
- **Disabled services**: Legacy Firestore services are disabled (.disabled files)

#### Common Frontend Issues
- **Node modules issues**: Delete `node_modules` and run `npm install`
- **Port conflicts**: Set `PORT=3001` environment variable
- **Build failures**: Clear cache with `npm start -- --reset-cache`
- **Firebase auth errors**: Verify Firebase configuration in `.env.local`

#### Development Helper Script

The backend includes a development helper script for common tasks:

```bash
# Navigate to backend directory
cd backend

# Set up development environment
python scripts/dev_helper.py setup

# Format code
python scripts/dev_helper.py format

# Lint code
python scripts/dev_helper.py lint

# Run tests
python scripts/dev_helper.py test

# Seed database
python scripts/dev_helper.py seed

# Start development server
python scripts/dev_helper.py start

# Check development setup
python scripts/dev_helper.py check

# Run all tasks (format, lint, test)
python scripts/dev_helper.py all
```

#### Performance Monitoring
```bash
# Backend performance
cd backend
pip install uvicorn[standard]  # Includes performance dependencies

# Frontend performance
cd frontend
npm run build
npm run analyze  # If bundle analyzer is configured
```

## 📡 API Reference

### Core API Endpoints

#### 🔐 Authentication & User Management
```http
POST   /api/v1/auth/set-role                    # Set Firebase custom claims (super admin)
GET    /api/v1/auth/verify-claims/{uid}         # Verify user's Firebase custom claims
POST   /api/v1/users/profile                    # Create user profile
GET    /api/v1/users/profile/{uid}              # Get user profile by UID
PUT    /api/v1/users/{uid}/status               # Update user status (approve/reject)
POST   /api/v1/users/{uid}/approve              # Approve user and set Firebase claims
GET    /api/v1/users/pending                    # List pending users (admin only)
GET    /api/v1/users/                           # List all users (admin only)
DELETE /api/v1/users/{uid}                      # Delete user profile
```

#### 📋 Request Management
```http
GET    /api/v1/requests                         # List access requests with filtering
GET    /api/v1/requests/counts                  # Get request counts by status
PUT    /api/v1/requests/{id}/status             # Update request status
PATCH  /api/v1/requests/{id}                    # Update request via PATCH
POST   /api/v1/requests                         # Create new access request
```

#### 📊 Dashboard & Analytics
```http
GET    /api/v1/dashboard/stats                  # Get dashboard statistics
GET    /api/v1/dashboard/metrics                # Get comprehensive metrics with filtering
GET    /api/v1/dashboard/activity               # Get recent activity logs
GET    /api/v1/dashboard/charts                 # Get chart data for visualizations
```

#### 🏗️ Project Management
```http
GET    /api/v1/projects                         # List user's projects
POST   /api/v1/projects                         # Create new project
GET    /api/v1/projects/{id}                    # Get project details
PUT    /api/v1/projects/{id}                    # Update project
DELETE /api/v1/projects/{id}                    # Delete project
GET    /api/v1/projects-simple                  # Simplified project listing
GET    /api/v1/projects/{id}/stats              # Get project statistics
```

#### 📝 User Stories
```http
GET    /api/v1/user-stories                     # List user stories with filtering
POST   /api/v1/user-stories                     # Create new user story
GET    /api/v1/user-stories/{id}                # Get specific user story
PUT    /api/v1/user-stories/{id}                # Update user story
DELETE /api/v1/user-stories/{id}                # Delete user story and test cases
GET    /api/v1/user-stories/project/{id}        # Get stories by project
GET    /api/v1/user-stories/{id}/test-cases     # Get test cases for story
```

#### 🧪 Test Case Management
```http
GET    /api/v1/test-cases                       # List test cases with filtering
POST   /api/v1/test-cases                       # Create test case
GET    /api/v1/test-cases/{id}                  # Get specific test case
PUT    /api/v1/test-cases/{id}                  # Update test case
DELETE /api/v1/test-cases/{id}                  # Delete test case
PUT    /api/v1/test-cases/{id}/status           # Update test case status
POST   /api/v1/test-cases/bulk                  # Bulk operations on test cases
GET    /api/v1/test-cases/export                # Export test cases
```

#### 🤖 AI-Powered Generation
```http
POST   /api/v1/ai/generate-testcases            # Generate test cases with AI
GET    /api/v1/ai/generation-jobs               # List generation jobs
GET    /api/v1/ai/generation-jobs/{id}          # Get generation job status
POST   /api/v1/ai/models/configure              # Configure AI models
GET    /api/v1/ai/models/available              # List available AI models
```

#### 🏢 Tenant Management (Super Admin)
```http
GET    /api/v1/admin/tenants                    # List all tenants
POST   /api/v1/admin/tenants                    # Create new tenant
GET    /api/v1/admin/tenants/{id}               # Get tenant details
PUT    /api/v1/admin/tenants/{id}               # Update tenant
DELETE /api/v1/admin/tenants/{id}               # Delete tenant
POST   /api/v1/admin/tenants/{id}/provision     # Provision tenant database
```

#### 🔗 External Integrations
```http
GET    /api/v1/integrations/jira                # Jira integration status
POST   /api/v1/integrations/jira/sync           # Sync with Jira
GET    /api/v1/integrations/github              # GitHub integration
POST   /api/v1/integrations/github/sync         # Sync with GitHub
GET    /api/v1/integrations/gitlab              # GitLab integration
POST   /api/v1/integrations/asana/sync          # Sync with Asana
GET    /api/v1/integrations/notion              # Notion integration
```

#### 🧠 AI Project Intelligence
```http
GET    /api/v1/memory/projects/{id}/summary     # Get AI-generated project summary
POST   /api/v1/memory/projects/{id}/summary/generate # Generate new project summary
PUT    /api/v1/memory/projects/{id}/summary/status   # Update summary approval status
GET    /api/v1/memory/project-summaries         # Get all project summaries (super admin)
GET    /api/v1/memory/projects/{id}/patterns    # Get project patterns and insights
POST   /api/v1/memory/projects/{id}/feedback    # Submit feedback on AI suggestions
```

#### 🔍 Search & Discovery
```http
GET    /api/v1/search                           # Global search across all entities
GET    /api/v1/search/projects                  # Search projects
GET    /api/v1/search/user-stories              # Search user stories
GET    /api/v1/search/test-cases                # Search test cases
GET    /api/v1/search/suggestions               # Get search suggestions
```

#### ⚙️ Settings & Configuration
```http
GET    /api/v1/settings                         # Get user/tenant settings
PUT    /api/v1/settings                         # Update settings
GET    /api/v1/settings/ai-models               # Get AI model configurations
PUT    /api/v1/settings/ai-models               # Update AI model settings
GET    /api/v1/settings/integrations            # Get integration settings
PUT    /api/v1/settings/integrations            # Update integration settings
```

#### 🛠️ Development & Testing
```http
GET    /health                                  # Application health check
GET    /api/v1/test/ping                        # Simple ping endpoint
GET    /api/v1/test/firebase-test               # Test Firebase connection
GET    /api/v1/test/mongodb-test                # Test MongoDB connection
GET    /api/v1/mock/*                           # Mock API endpoints for development
```

### API Features

- **Authentication**: JWT-based authentication with Firebase
- **Authorization**: Role-based access control (RBAC)
- **Pagination**: Consistent pagination across list endpoints
- **Filtering**: Advanced filtering and search capabilities
- **Validation**: Comprehensive request/response validation
- **Documentation**: Auto-generated OpenAPI/Swagger documentation
- **Error Handling**: Standardized error responses with detailed messages
- **Rate Limiting**: Built-in rate limiting for API protection
- **CORS**: Configurable CORS policies for cross-origin requests

## 🏗️ Architecture & Design

### System Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        React[React 19 + TypeScript]
        AntD[Ant Design Pro]
        Router[React Router v6]
        Query[TanStack Query]
    end
    
    subgraph "Authentication Layer"
        Firebase[Firebase Auth]
        JWT[JWT Tokens + Custom Claims]
    end
    
    subgraph "Backend Layer"
        FastAPI[FastAPI + Python 3.11]
        Middleware[Auth & Tenant Middleware]
        Services[Business Logic Services]
    end
    
    subgraph "Data Layer"
        Master[(Master DB - qualix)]
        Tenant1[(Tenant DB 1)]
        Tenant2[(Tenant DB 2)]
        TenantN[(Tenant DB N)]
    end
    
    subgraph "External Services"
        Ollama[Ollama AI]
        Jira[Jira API]
        GitHub[GitHub API]
        Other[Other Integrations]
    end
    
    React --> Firebase
    React --> FastAPI
    Firebase --> JWT
    FastAPI --> Middleware
    Middleware --> Services
    Services --> Master
    Services --> Tenant1
    Services --> Tenant2
    Services --> TenantN
    Services --> Ollama
    Services --> Jira
    Services --> GitHub
    Services --> Other
```

### Multi-Tenant Architecture

**Database-Per-Tenant Model**:
- **Complete Data Isolation**: Each tenant has a dedicated MongoDB database
- **Security**: No cross-tenant data access possible at the database level
- **Scalability**: Independent scaling and optimization per tenant
- **Compliance**: Meets enterprise security and compliance requirements

**Tenant Routing**:
```python
# Automatic tenant detection from subdomain
tenant_subdomain = extract_subdomain(request.headers.get("host"))
tenant_db = await get_tenant_database(tenant_subdomain)
```

### Security Architecture

**Authentication Flow**:
1. User authenticates with Firebase Auth
2. Firebase returns JWT with custom claims (role, tenant_id)
3. Backend validates JWT and extracts tenant context
4. Request routed to appropriate tenant database
5. RBAC enforced at API level

**Security Features**:
- **JWT Validation**: All requests validated against Firebase
- **Custom Claims**: Role and tenant information in JWT
- **Database Isolation**: Physical separation of tenant data
- **Encryption**: Sensitive data encrypted at rest
- **Audit Logging**: Comprehensive activity tracking
- **CORS Protection**: Configurable cross-origin policies

### Data Models

**Core Entities**:
```typescript
// Tenant (Master Database)
interface Tenant {
  id: string;
  name: string;
  subdomain: string;
  database_name: string;
  status: 'active' | 'inactive' | 'suspended';
  plan: 'free' | 'basic' | 'professional' | 'enterprise';
  created_at: Date;
}

// User (Tenant Database)
interface TenantUser {
  id: string;
  firebase_uid: string;
  name: string;
  email: string;
  role: UserRole;
  status: 'pending' | 'approved' | 'active' | 'inactive';
  created_at: Date;
}

// Project (Tenant Database)
interface Project {
  id: string;
  name: string;
  description: string;
  status: 'active' | 'completed' | 'archived';
  created_by: string;
  created_at: Date;
}

// User Story (Tenant Database)
interface UserStory {
  id: string;
  title: string;
  description: string;
  acceptance_criteria: string[];
  project_id: string;
  status: 'draft' | 'ready' | 'in_progress' | 'completed';
  priority: 'low' | 'medium' | 'high' | 'critical';
  created_at: Date;
}

// Test Case (Tenant Database)
interface TestCase {
  id: string;
  title: string;
  description: string;
  test_steps: TestStep[];
  expected_result: string;
  user_story_id: string;
  status: 'draft' | 'pending_review' | 'approved' | 'rejected';
  priority: 'low' | 'medium' | 'high' | 'critical';
  created_at: Date;
}
```

## 📚 Documentation

### Core Documentation
- **[API Documentation](API_DOCUMENTATION.md)** - Complete API reference with examples
- **[Tenant Management Guide](TENANT_MANAGEMENT.md)** - Multi-tenant architecture and tenant administration
- **[User Management Guide](USER_MANAGEMENT.md)** - User registration, approval, and role management
- **[Roles & Permissions](roles_and_permissions.md)** - Detailed RBAC matrix and permissions
- **[Tech Stack Overview](tech_stack_readme.md)** - Technology choices and architecture
- **[System Status](SYSTEM_STATUS.md)** - Current implementation status and setup guide

### Setup & Configuration
- **[Firebase Setup](FIREBASE_SETUP.md)** - Firebase project configuration
- **[Backend README](backend/README.md)** - Backend-specific setup and development
- **[Integration Test Results](INTEGRATION_TEST_RESULTS.md)** - Test results and coverage

### Migration & Updates
- **[Migration Summary](MIGRATION_SUMMARY.md)** - Complete migration overview and benefits
- **[Final Solution Summary](FINAL_SOLUTION_SUMMARY.md)** - All issues fixed and resolved
- **[Data Handling Fixes](DATA_HANDLING_FIXES.md)** - Data consistency improvements

### Development Resources
- **Scripts Documentation**: See `backend/scripts/README.md` for utility scripts
- **Component Documentation**: Individual README files in component directories
- **Test Documentation**: See `backend/tests/` for testing guidelines

## 🤝 Contributing

We welcome contributions to Qualix! Please follow these guidelines to ensure a smooth contribution process.

### Development Workflow

1. **Fork the repository**
   ```bash
   git clone https://github.com/your-username/qualix.git
   cd qualix
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b bugfix/issue-description
   ```

3. **Set up development environment**
   ```bash
   # Backend setup
   cd backend
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt -r requirements-dev.txt
   
   # Frontend setup
   cd ../frontend
   npm install
   ```

4. **Make your changes**
   - Follow the established project structure
   - Maintain role-based access control for new features
   - Add comprehensive tests for new functionality
   - Update documentation as needed

5. **Run tests and quality checks**
   ```bash
   # Backend tests
   cd backend
   python run_tests.py all
   python -m black app/
   python -m isort app/
   python -m flake8 app/
   
   # Frontend tests
   cd frontend
   npm test -- --watchAll=false
   npm run lint
   npm run format
   ```

6. **Commit your changes**
   ```bash
   git add .
   git commit -m "feat: add user authentication middleware"
   # Use conventional commit format:
   # feat: new feature
   # fix: bug fix
   # docs: documentation changes
   # style: formatting changes
   # refactor: code refactoring
   # test: adding tests
   # chore: maintenance tasks
   ```

7. **Push and create pull request**
   ```bash
   git push origin feature/your-feature-name
   ```

### Development Guidelines

#### Code Standards
- **Python**: Follow PEP 8, use Black for formatting, type hints required
- **TypeScript**: Use ESLint + Prettier, strict TypeScript configuration
- **API Design**: RESTful endpoints with consistent naming and response formats
- **Database**: Follow MongoDB best practices, proper indexing
- **Security**: Maintain RBAC for all new features, validate all inputs

#### Testing Requirements
- **Unit Tests**: All new functions and methods must have unit tests
- **Integration Tests**: API endpoints must have integration tests
- **Frontend Tests**: React components should have component tests
- **Coverage**: Maintain minimum 70% code coverage

#### Documentation Requirements
- **API Documentation**: Update OpenAPI specs for new endpoints
- **Code Comments**: Document complex business logic
- **README Updates**: Update relevant documentation files
- **Type Definitions**: Maintain TypeScript interfaces

#### Security Considerations
- **Authentication**: All endpoints must validate JWT tokens
- **Authorization**: Implement proper RBAC checks
- **Input Validation**: Validate and sanitize all user inputs
- **SQL Injection**: Use parameterized queries (MongoDB aggregation)
- **XSS Protection**: Sanitize data displayed in frontend

### Pull Request Process

1. **PR Title**: Use conventional commit format
2. **Description**: Provide clear description of changes
3. **Testing**: Include test results and coverage reports
4. **Documentation**: Update relevant documentation
5. **Breaking Changes**: Clearly document any breaking changes
6. **Screenshots**: Include screenshots for UI changes

### Issue Reporting

When reporting issues, please include:
- **Environment**: OS, Python/Node versions, browser
- **Steps to Reproduce**: Clear reproduction steps
- **Expected Behavior**: What should happen
- **Actual Behavior**: What actually happens
- **Logs**: Relevant error logs or console output
- **Screenshots**: Visual issues should include screenshots

### Feature Requests

For new features, please provide:
- **Use Case**: Why is this feature needed?
- **Proposed Solution**: How should it work?
- **Alternatives**: Other solutions considered
- **Impact**: Who will benefit from this feature?

### Development Resources

- **API Documentation**: http://localhost:8000/docs
- **Component Storybook**: (if implemented)
- **Database Schema**: See `backend/app/models/`
- **Architecture Docs**: See project documentation files

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support & Help

### Getting Help

**Documentation Resources**:
- **[API Documentation](API_DOCUMENTATION.md)** - Complete API reference with examples
- **[Tenant Management Guide](TENANT_MANAGEMENT.md)** - Multi-tenant setup and administration
- **[User Management Guide](USER_MANAGEMENT.md)** - User registration and role management
- **[System Status Guide](SYSTEM_STATUS.md)** - Implementation status and troubleshooting

**Development Support**:
- **Interactive API Docs**: http://localhost:8000/docs (when running locally)
- **Backend README**: [backend/README.md](backend/README.md)
- **Component Documentation**: Individual README files in component directories

### Common Issues & Solutions

**Backend Issues**:
```bash
# Port already in use
uvicorn app.main:app --reload --port 8001

# Module not found errors
source venv/bin/activate
pip install -r requirements.txt

# MongoDB connection issues
brew services restart mongodb-community
mongosh --eval "db.adminCommand('ping')"

# Firebase authentication errors
# Check GOOGLE_APPLICATION_CREDENTIALS path
# Verify Firebase project configuration
```

**Frontend Issues**:
```bash
# Node modules issues
rm -rf node_modules package-lock.json
npm install

# Port conflicts
PORT=3001 npm start

# Build failures
npm start -- --reset-cache

# Firebase configuration errors
# Verify .env.local file exists and has correct values
```

**Database Issues**:
```bash
# Reset tenant databases
cd backend
python scripts/setup_tenant_dbs.py --reset

# Verify MongoDB integration
python verify_mongodb_integration.py

# Check database connections
python scripts/setup_summary.py
```

### Community & Contributions

- **GitHub Issues**: Report bugs and request features
- **Pull Requests**: Contribute code improvements
- **Discussions**: Ask questions and share ideas
- **Documentation**: Help improve documentation

### Professional Support

For enterprise deployments and professional support:
- **Architecture Consulting**: Multi-tenant deployment strategies
- **Performance Optimization**: Database and API optimization
- **Security Audits**: Security assessment and recommendations
- **Custom Integrations**: Additional tool integrations and customizations

### Roadmap & Future Features

**Planned Features**:
- **Advanced AI Models**: Integration with GPT-4, Claude, and other LLMs
- **Mobile App**: React Native mobile application
- **Advanced Analytics**: Machine learning insights and predictions
- **Enterprise SSO**: SAML and OIDC integration
- **API Rate Limiting**: Advanced rate limiting and quotas
- **Workflow Automation**: Custom workflow and approval processes

**Performance Improvements**:
- **Caching Layer**: Redis integration for improved performance
- **Database Optimization**: Advanced indexing and query optimization
- **CDN Integration**: Static asset optimization
- **Microservices**: Service decomposition for better scalability

---

**Built with ❤️ by the Qualix Team**

*Qualix - Revolutionizing QA through AI-powered test case generation and intelligent project management.*
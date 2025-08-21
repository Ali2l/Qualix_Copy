# Qualix

A multi-tenant QA platform for AI-powered test case generation and management with database-per-tenant isolation.

## Overview

Qualix is a modern QA platform that helps teams generate, manage, and approve test cases using AI. Built with a clean monorepo architecture, it provides role-based access control and true multi-tenant isolation using a database-per-tenant model for enterprise-grade security and scalability.

### Key Features

- **AI-Powered Test Generation**: Generate comprehensive test cases from user stories using local LLM integration (Ollama)
- **Database-Per-Tenant Architecture**: True tenant isolation with dedicated MongoDB databases for enterprise security
- **Tenant Management**: Super admin portal for creating tenants with automatic database provisioning and seeding
- **Logo & Branding**: Tenant-specific logo upload and branding customization with base64 image support
- **Project Management**: Organize work with projects, user stories, and test cases
- **User Management & Approval**: Complete user registration, approval, and role assignment workflow
- **Request Management**: Handle access requests and user approvals with admin oversight
- **Analytics Dashboard**: Comprehensive metrics and reporting with filtering capabilities
- **Approval Workflows**: Review and approve AI-generated test cases before execution
- **Profile Management**: User profile page with password change functionality
- **Password Security**: Forced password change for new tenant admins with secure authentication flow
- **Modern Tech Stack**: FastAPI backend with React TypeScript frontend
- **Hybrid Authentication**: Firebase Auth with MongoDB data storage for optimal performance

### User Roles

- `super_admin`: Platform-wide access to all tenants
- `tenant_admin`: Organization-level management and configuration
- `project_manager`: Project oversight and test case approval
- `qa_engineer`: Test case creation, validation, and management
- `viewer`: Read-only access for audit and compliance purposes

## Technology Stack

### Backend
- **FastAPI** - Modern Python web framework for APIs
- **Python 3.11+** - Backend language with async support
- **Firebase Admin SDK** - Authentication and user management
- **MongoDB** - Database-per-tenant data storage model
- **Pydantic** - Data validation and schema enforcement
- **Uvicorn** - ASGI server for production deployment
- **httpx** - Async HTTP client for LLM service integration

### Frontend
- **React 19.1.0** - Modern UI library with TypeScript
- **Ant Design Pro** - Enterprise-class UI components
- **React Router DOM** - Client-side routing
- **Axios** - HTTP client with interceptor support
- **Firebase Auth SDK** - Authentication session management

### Database & Authentication
- **MongoDB** - NoSQL document database with true database-per-tenant isolation
- **Firebase Authentication** - JWT tokens with custom claims for role-based access
- **Role-Based Access Control** - Enforced at both frontend and backend
- **Hybrid Architecture** - Firebase Auth + MongoDB data storage for optimal performance
- **Tenant Routing** - Dynamic database connection with automatic tenant context resolution
- **Automatic Provisioning** - New tenant databases created and seeded automatically

## Project Structure

```
qualix/
├── backend/                # FastAPI backend application
│   ├── app/
│   │   ├── main.py         # Application entry point
│   │   ├── routes/         # API endpoint modules
│   │   ├── models/         # Pydantic data schemas
│   │   ├── services/       # Business logic layer
│   │   └── middleware/     # Authentication and tenant middleware
│   └── requirements.txt    # Python dependencies
│
├── frontend/               # React TypeScript frontend
│   ├── src/
│   │   ├── pages/          # Route-based page components
│   │   │   ├── admin/      # Admin pages (tenant management, user approval)
│   │   │   ├── profile/    # User profile and password change
│   │   │   ├── projects/   # Project management pages
│   │   │   ├── dashboard/  # Analytics and metrics
│   │   │   └── ...         # Other feature pages
│   │   ├── components/     # Reusable UI components
│   │   ├── services/       # API client functions
│   │   ├── firebase.ts     # Firebase configuration
│   │   └── App.tsx         # Main application component
│   ├── .env.example        # Environment variables template
│   └── package.json        # Frontend dependencies
│
├── .kiro/                  # Kiro AI assistant configuration
└── README.md               # This file
```

## Getting Started

### Prerequisites

- **Python 3.11+** - For backend development
- **Node.js 18+** - For frontend development
- **MongoDB** - Local or cloud database instance
- **Firebase Project** - For authentication only
- **Git** - Version control

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create and activate a Python virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your Firebase configuration
   ```

5. Start the development server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

The backend API will be available at:
- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install Node.js dependencies:
   ```bash
   npm install
   ```

3. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your Firebase configuration
   ```

4. Start the development server:
   ```bash
   npm start
   ```

The frontend application will be available at http://localhost:3000

### Database & Authentication Setup

#### MongoDB Setup
1. Install MongoDB locally or use MongoDB Atlas cloud service
2. Start MongoDB service: `brew services start mongodb-community` (macOS)
3. Verify connection: `mongosh --eval "db.adminCommand('ping')"`

#### Firebase Configuration (Authentication Only)
1. Create a new Firebase project at https://console.firebase.google.com
2. Enable Authentication with Email/Password provider
3. Generate service account credentials for the backend
4. Get web app configuration for the frontend
5. Update environment variables in both backend and frontend

**Note**: This project uses a hybrid architecture with Firebase for authentication and MongoDB for data storage, with each tenant having its own dedicated database for strong isolation.

## Development Workflow

### Code Organization

- **Backend**: Follow FastAPI best practices with clear separation between routes, models, services, and middleware
- **Frontend**: Use React functional components with TypeScript, organized by pages and reusable components
- **API Design**: RESTful endpoints with consistent naming and response formats
- **Database**: MongoDB with database-per-tenant model for strong isolation

### Recent Feature Additions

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

**MongoDB Architecture:**

Each tenant has its own dedicated MongoDB database with the following collections:

- `users` - User profiles linked to Firebase Auth UIDs with role assignments
- `projects` - Project information and metadata 
- `user_stories` - User story details with project relationships
- `generated_testcases` - AI-generated and manual test cases with validation status
- `requests` - Access requests for role assignments and approvals
- `sprint_mappings` - Sprint planning and mapping data
- `releases` - Release version information

A master database (`qualix`) stores tenant metadata (name, subdomain, connection details, status, logos).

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
- **Firebase connection**: Verify environment variables and service account key
- **CORS errors**: Check CORS configuration in `main.py`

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

### API Endpoints

#### Authentication & User Management
- `POST /api/v1/auth/set-role` - Set Firebase custom claims for users (super admin only)
- `GET /api/v1/auth/verify-claims/{uid}` - Verify user's Firebase custom claims
- `POST /api/v1/users/profile` - Create user profile in Firestore
- `GET /api/v1/users/profile/{uid}` - Get user profile by UID
- `PUT /api/v1/users/{uid}/status` - Update user status (approve/reject)
- `POST /api/v1/users/{uid}/approve` - Approve user and set Firebase claims
- `GET /api/v1/users/pending` - List pending users (super admin only)
- `GET /api/v1/users/` - List all users (super admin only)
- `DELETE /api/v1/users/{uid}` - Delete user profile

#### Request Management
- `GET /api/v1/requests` - List access requests with filtering
- `GET /api/v1/requests/counts` - Get request counts by status
- `PUT /api/v1/requests/{id}/status` - Update request status (approve/reject)
- `PATCH /api/v1/requests/{id}` - Update request status via PATCH

#### Dashboard & Analytics
- `GET /api/v1/dashboard/stats` - Get dashboard statistics
- `GET /api/v1/dashboard/metrics` - Get comprehensive dashboard metrics with filtering

#### Projects
- `GET /api/v1/projects` - List user's projects
- `POST /api/v1/projects` - Create new project
- `GET /api/v1/projects/{id}` - Get project details
- `PUT /api/v1/projects/{id}` - Update project
- `DELETE /api/v1/projects/{id}` - Delete project
- `GET /api/v1/projects-simple` - Simplified project listing

#### User Stories
- `GET /api/v1/user-stories` - List user stories with filtering
- `GET /api/v1/user-stories/{id}` - Get specific user story
- `GET /api/v1/user-stories/project/{project_id}` - Get stories by project
- `DELETE /api/v1/user-stories/{id}` - Delete user story and associated test cases

#### Test Cases
- `GET /api/v1/test-cases` - List test cases with filtering
- `GET /api/v1/test-cases/{id}` - Get specific test case
- `POST /api/v1/test-cases` - Create test case
- `PUT /api/v1/test-cases/{id}` - Update test case
- `PUT /api/v1/test-cases/{id}/status` - Update test case status
- `DELETE /api/v1/test-cases/{id}` - Delete test case
- `POST /api/v1/ai/generate-testcases` - Generate test cases with AI

#### Development & Testing
- `GET /api/v1/test/ping` - Simple health check endpoint
- `GET /api/v1/test/firebase-test` - Test Firebase connection
- `GET /api/v1/mock/*` - Mock API endpoints for development

## 🏗️ Migration Status

### MongoDB Migration In Progress ⚠️

This project is currently in a **hybrid state** during migration from Firebase Firestore to MongoDB:

- **Database**: MongoDB is now the **primary data store**; remaining legacy data in Firestore is being phased out
- **Backend Services**: Core services have been migrated to MongoDB; supporting services (e.g., dashboard, requests) are in progress
- **Frontend**: No changes required; API contract preserved and independent of Firestore
- **Authentication**: Firebase Auth remains unchanged

### Current Architecture
```
Frontend (React + Firebase Auth)
    ↓
Backend API (FastAPI)
    ↓
┌─────────────────┬─────────────────┐
│   Firebase Auth │     MongoDB     │
│   (Users/Tokens)│   (App Data)    │
└─────────────────┴─────────────────┘
```

### Migration Documentation
- **[Migration Status](MIGRATION_STATUS.md)** - Current migration progress and next steps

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

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes following the coding standards
4. Add tests for new functionality
5. Update documentation as needed
6. Commit your changes: `git commit -m 'Add some feature'`
7. Push to the branch: `git push origin feature/your-feature-name`
8. Submit a pull request

### Development Guidelines
- Follow the established project structure and naming conventions
- Maintain role-based access control for all new features
- Add comprehensive tests for new functionality
- Update API documentation for new endpoints
- Ensure proper error handling and validation

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For questions and support:
- Check the documentation files listed above
- Review the API documentation for endpoint details
- Open an issue in the GitHub repository
- Consult the system status guide for troubleshooting
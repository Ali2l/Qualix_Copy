# Qualix Backend

FastAPI backend for the Qualix QA platform with MongoDB data storage, Firebase authentication, and AI-powered test case generation.

## Quick Start

```bash
# Navigate to backend directory
cd backend

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# or venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your Firebase configuration

# Start development server
uvicorn app.main:app --reload --port 8000
```

## Development Setup

### Prerequisites

- **Python 3.11+** (recommended: 3.11 or 3.12)
- **pip** (Python package manager)
- **MongoDB** (local installation or cloud instance)
- **Firebase Project** with Authentication enabled (data storage via MongoDB)
- **Service Account Key** for Firebase Admin SDK

### Python Environment Setup

#### 1. Virtual Environment Creation
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Verify activation (should show venv path)
which python
```

#### 2. Dependency Installation
```bash
# Install all dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -r requirements-dev.txt  # If exists

# Upgrade pip (recommended)
pip install --upgrade pip

# Install specific packages for development
pip install black isort flake8 mypy pytest-cov
```

#### 3. Environment Configuration
```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your configuration
nano .env  # or use your preferred editor
```

**Required Environment Variables:**
```bash
# Firebase Authentication Configuration
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_PRIVATE_KEY_ID=your-private-key-id
FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
FIREBASE_CLIENT_EMAIL=your-service-account@your-project.iam.gserviceaccount.com
FIREBASE_CLIENT_ID=your-client-id
FIREBASE_AUTH_URI=https://accounts.google.com/o/oauth2/auth
FIREBASE_TOKEN_URI=https://oauth2.googleapis.com/token

# MongoDB Database Configuration
MONGODB_URL=mongodb://localhost:27017
MONGODB_DATABASE=qualix

# Application Configuration
DEBUG=true
LOG_LEVEL=debug
CORS_ORIGINS=["http://localhost:3000", "http://127.0.0.1:3000"]

# AI Service Configuration (optional)
AI_SERVICE_URL=http://localhost:8001
AI_SERVICE_TIMEOUT=30
```

### Development Server

#### Starting the Server
```bash
# Basic development server
uvicorn app.main:app --reload --port 8000

# With specific host (for network access)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# With debug logging
uvicorn app.main:app --reload --port 8000 --log-level debug

# With custom configuration
uvicorn app.main:app --reload --port 8000 --env-file .env
```

#### Server Options
- `--reload`: Auto-restart on code changes
- `--host 0.0.0.0`: Accept connections from any IP
- `--port 8000`: Specify port number
- `--log-level debug`: Set logging level
- `--workers 4`: Number of worker processes (production)

### Development Commands

#### Code Quality
```bash
# Format code with Black
black app/
black app/ --check  # Check without modifying

# Sort imports with isort
isort app/
isort app/ --check-only  # Check without modifying

# Lint with flake8
flake8 app/
flake8 app/ --max-line-length=88  # Match Black's line length

# Type checking with mypy
mypy app/
mypy app/ --strict  # Strict type checking
```

#### Testing
```bash
# Run all tests
python -m pytest

# Run with coverage
python -m pytest --cov=app --cov-report=html

# Run specific test file
python -m pytest tests/test_auth.py

# Run tests matching pattern
python -m pytest -k "test_login"

# Run tests with verbose output
python -m pytest -v

# Run tests and stop on first failure
python -m pytest -x
```

#### Database Operations
```bash
# Start MongoDB service
brew services start mongodb-community  # macOS
sudo systemctl start mongod            # Linux

# Clean and regenerate all MongoDB data
python clean_and_regenerate_data.py

# Verify MongoDB integration
python verify_mongodb_integration.py

# Set up tenant databases with automatic seeding
python scripts/setup_tenant_dbs.py

# Seed realistic dummy data for all tenants
python scripts/seed_dummy_data.py --reset

# Seed specific tenant only
python scripts/seed_dummy_data.py --tenant demo --reset

# Set Firebase user claims (authentication only)
python scripts/set_user_claims.py set user@example.com super_admin tenant-001
python scripts/set_user_claims.py get user@example.com
python scripts/set_user_claims.py list

# Check setup status
python scripts/setup_summary.py

# Development helper utilities
python scripts/dev_helper.py setup
python scripts/dev_helper.py seed
python scripts/dev_helper.py test
```

#### Tenant Management Operations
```bash
# Create new tenant via API (requires super_admin JWT token)
curl -X POST "http://localhost:8000/api/v1/admin/tenants/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "name": "Demo Company",
    "slug": "demo",
    "initial_admin_email": "admin@demo.com",
    "password": "SecurePassword123!",
    "initial_admin_name": "Demo Admin"
  }'

# List all tenants
curl -X GET "http://localhost:8000/api/v1/admin/tenants/" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"

# The tenant creation process automatically:
# - Creates dedicated MongoDB database (demo_qualix)
# - Provisions collections and indexes
# - Creates Firebase user with tenant_admin role
# - Sets require_password_change flag for security
# - Provides onboarding URLs for both production and local development
```

### Project Structure

```
backend/
├── app/                    # Main application package
│   ├── __init__.py
│   ├── main.py            # FastAPI application factory
│   ├── database/          # Database connection and services
│   │   ├── __init__.py
│   │   └── mongodb.py     # MongoDB connection and configuration
│   ├── routes/            # API route modules
│   │   ├── __init__.py
│   │   ├── projects.py    # Project management endpoints
│   │   ├── projects_simple.py # Simplified project endpoints
│   │   ├── user_stories.py # User story CRUD operations
│   │   ├── user_stories_api.py # Enhanced user story API
│   │   ├── test_cases.py  # Test case management
│   │   ├── ai.py          # AI test generation endpoints
│   │   ├── admin.py       # Admin and seeding endpoints
│   │   ├── admin_tenants.py # Tenant management endpoints (super admin)
│   │   ├── auth_api.py    # Authentication and user claims management
│   │   ├── users_api.py   # User profile management
│   │   ├── requests_api.py # Access request management
│   │   ├── dashboard.py   # Analytics and dashboard endpoints
│   │   ├── simple_api.py  # Simple data access endpoints
│   │   ├── test_api.py    # Development testing endpoints
│   │   └── mock_api.py    # Mock endpoints for development
│   ├── models/            # Pydantic data models
│   │   ├── __init__.py
│   │   ├── common.py      # Base models and shared types
│   │   ├── project.py     # Project-related schemas
│   │   ├── user_story.py  # User story schemas
│   │   ├── test_case.py   # Test case schemas
│   │   └── errors.py      # Error response models
│   ├── services/          # Business logic layer
│   │   ├── __init__.py
│   │   ├── auth_service.py # Authentication and authorization
│   │   ├── user_service.py # User profile management (Firestore legacy)
│   │   ├── request_service.py # Access request handling (Firestore legacy)
│   │   ├── dashboard_service.py # Analytics and metrics (Firestore legacy)
│   │   ├── ai_service.py  # AI integration logic
│   │   ├── project_service.py # Project business logic (Firestore legacy)
│   │   ├── user_story_service.py # User story operations (Firestore legacy)
│   │   ├── test_case_service.py # Test case operations (Firestore legacy)
│   │   ├── simple_data_service.py # Simple data access (Firestore legacy)
│   │   ├── validation_service.py # Data validation
│   │   ├── seed_service.py # Database seeding functionality (Firestore legacy)
│   │   ├── mongodb_data_service.py # MongoDB CRUD operations
│   │   ├── mongodb_dashboard_service.py # MongoDB analytics and metrics
│   │   ├── mongodb_user_service.py # MongoDB user management
│   │   ├── mongodb_request_service.py # MongoDB request handling
│   │   ├── mongodb_test_case_service.py # MongoDB test case operations
│   │   ├── mongodb_ai_service.py # MongoDB AI integration
│   │   ├── mongodb_seed_service.py # MongoDB tenant seeding service
│   │   └── tenant_provisioner.py # Tenant database provisioning and template cloning
│   ├── middleware/        # Request/response middleware
│   │   ├── __init__.py
│   │   ├── auth_middleware.py # JWT token validation
│   │   ├── authorization.py # Role-based access control
│   │   ├── tenant_middleware.py # Multi-tenant isolation
│   │   └── examples.py    # Middleware usage examples
│   └── utils/             # Utility functions
│       ├── __init__.py
│       └── logging.py     # Logging configuration
├── scripts/               # Utility scripts
│   ├── __init__.py
│   ├── seed_firestore_data.py # Legacy Firestore seeding (deprecated)
│   ├── seed_firestore_simple.py # Legacy Firestore seeding (deprecated)
│   ├── seed_mongodb_sample.py # MongoDB sample data seeding
│   ├── set_user_claims.py # Firebase user claims management
│   ├── quick_seed.py      # Legacy quick seeding (deprecated)
│   ├── dev_helper.py      # Development helper utilities
│   ├── setup_summary.py   # Setup verification
│   ├── run_seed.sh        # Shell script for seeding
│   └── README.md          # Scripts documentation
├── clean_and_regenerate_data.py # MongoDB data regeneration script
├── verify_mongodb_integration.py # MongoDB integration verification
├── tests/                 # Test files
│   ├── __init__.py
│   ├── conftest.py        # Pytest configuration
│   ├── fixtures.py        # Test fixtures
│   ├── test_helpers.py    # Test helper functions
│   ├── test_auth.py       # Authentication tests
│   ├── test_authorization.py # Authorization tests
│   ├── test_authorization_integration.py # Integration tests
│   ├── test_projects.py   # Project tests
│   ├── test_project_routes.py # Project route tests
│   ├── test_project_routes_simple.py # Simple project route tests
│   ├── test_project_service.py # Project service tests
│   ├── test_database.py   # Database tests
│   ├── test_error_models.py # Error model tests
│   ├── test_logging.py    # Logging tests
│   └── test_validation.py # Validation tests
├── .env.example           # Environment variables template
├── .env                   # Environment variables (git-ignored)
├── .flake8                # Flake8 configuration
├── .gitkeep               # Git keep file
├── pyproject.toml         # Python project configuration
├── pytest.ini            # Pytest configuration
├── requirements.txt       # Python dependencies
├── requirements-dev.txt   # Development dependencies
├── run_tests.py           # Comprehensive test runner
└── README.md             # This file
```

### API Documentation

Once the server is running, you can access:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### Key API Endpoints

#### Authentication & User Management
- `POST /api/v1/auth/set-role` - Set Firebase custom claims for users (super admin only)
- `GET /api/v1/auth/verify-claims/{uid}` - Verify user's Firebase custom claims
- `GET /api/v1/auth/me` - Get current authenticated user info and claims
- `POST /api/v1/auth/password-change/complete` - Clear password change requirement flag
- `POST /api/v1/users/profile` - Create user profile
- `GET /api/v1/users/profile/{uid}` - Get user profile by UID
- `PUT /api/v1/users/{uid}/status` - Update user status (approve/reject)
- `POST /api/v1/users/{uid}/approve` - Approve user and set Firebase claims
- `GET /api/v1/users/pending` - List pending users (super admin only)
- `GET /api/v1/users/` - List all users (super admin only)
- `DELETE /api/v1/users/{uid}` - Delete user profile

#### Tenant Management (Super Admin Only)
- `POST /api/v1/admin/tenants/` - Create new tenant with automatic provisioning
- `GET /api/v1/admin/tenants/` - List all tenants with metadata and URLs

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

### Key Dependencies

#### Core Framework
- **FastAPI**: Modern, fast web framework for building APIs
- **Uvicorn**: ASGI server for running FastAPI applications
- **Pydantic**: Data validation using Python type annotations

#### Database & Authentication
- **motor**: Async MongoDB driver for Python
- **pymongo**: MongoDB driver for synchronous operations
- **firebase-admin**: Firebase Admin SDK for authentication
- **python-jose**: JWT token handling and validation

#### Development Tools
- **Black**: Code formatter for consistent style
- **isort**: Import statement organizer
- **flake8**: Code linter for style and error checking
- **mypy**: Static type checker for Python
- **pytest**: Testing framework with fixtures and assertions

### Common Development Tasks

#### Adding New API Endpoints
1. Create route function in appropriate `routes/` module
2. Define Pydantic models in `models/` if needed
3. Implement business logic in `services/` layer
4. Add authentication/authorization middleware
5. Write tests for the new endpoint

#### Database Schema Changes
1. Update Pydantic models in `models/` directory
2. Modify service layer to handle new fields
3. Update seeding scripts if necessary
4. Test with existing data to ensure compatibility

#### Adding New Dependencies
```bash
# Install new package
pip install package-name

# Update requirements.txt
pip freeze > requirements.txt

# Or add manually to requirements.txt with version pinning
echo "package-name==1.2.3" >> requirements.txt
```

### Troubleshooting

#### Common Issues

**Virtual Environment Not Activated**
```bash
# Symptoms: ModuleNotFoundError, wrong Python version
# Solution: Activate virtual environment
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows
```

**Port Already in Use**
```bash
# Symptoms: "Address already in use" error
# Solution: Use different port or kill existing process
uvicorn app.main:app --reload --port 8001
# or
lsof -ti:8000 | xargs kill -9  # macOS/Linux
```

**Firebase Connection Issues**
```bash
# Symptoms: Authentication errors, Firestore connection failures
# Solution: Verify environment variables and service account key
python -c "import os; print(os.getenv('FIREBASE_PROJECT_ID'))"
```

**Import Errors**
```bash
# Symptoms: ModuleNotFoundError for app modules
# Solution: Ensure you're in the backend directory and PYTHONPATH is correct
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

#### Debug Mode
```bash
# Enable debug logging
export LOG_LEVEL=debug
uvicorn app.main:app --reload --port 8000 --log-level debug

# Or set in .env file
echo "LOG_LEVEL=debug" >> .env
```

#### Performance Profiling
```bash
# Install profiling tools
pip install py-spy memory-profiler

# Profile running application
py-spy record -o profile.svg --pid $(pgrep -f uvicorn)

# Memory profiling
mprof run uvicorn app.main:app --port 8000
mprof plot
```

### Production Considerations

#### Environment Variables
- Use environment-specific `.env` files
- Never commit sensitive credentials to version control
- Use secrets management in production (AWS Secrets Manager, etc.)

#### Performance Optimization
- Use `uvicorn[standard]` for production performance
- Configure appropriate number of workers
- Enable gzip compression for API responses
- Implement caching where appropriate

#### Security
- Validate all input data using Pydantic models
- Implement proper CORS configuration
- Use HTTPS in production
- Regularly update dependencies for security patches

### Contributing

1. Follow PEP 8 style guidelines (enforced by Black and flake8)
2. Write type hints for all functions and classes
3. Add docstrings for public functions and classes
4. Write tests for new functionality
5. Update this README when adding new features or changing setup
# Database Management Scripts

This directory contains scripts for managing MongoDB databases, tenant provisioning, and seeding with dummy data for development and testing purposes.

## Available Scripts

### 1. Tenant Database Setup (`setup_tenant_dbs.py`)
Creates tenant databases and sets up the master database with tenant metadata.

```bash
cd backend
python scripts/setup_tenant_dbs.py
```

**Features:**
- Creates master database with tenant registry
- Sets up tenant databases (tenant1, tenant2, demo)
- Creates collections and indexes for each tenant
- Idempotent - safe to run multiple times

### 2. Realistic Data Seeding (`seed_dummy_data.py`)
Seeds tenant databases with realistic dummy data for comprehensive testing.

```bash
# Seed all tenants
python scripts/seed_dummy_data.py --reset

# Seed specific tenant
python scripts/seed_dummy_data.py --tenant demo --reset
```

**Features:**
- Generates realistic projects, user stories, and test cases
- Configurable data volumes via environment variables
- Maintains referential integrity between collections
- Supports different seeding profiles (light, medium, heavy)

### 3. Tenant Management (via admin API)
Create and manage tenants via HTTP requests using the admin API endpoints.

**Create new tenant with automatic provisioning:**
```bash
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
```

**List all tenants:**
```bash
curl -X GET "http://localhost:8000/api/v1/admin/tenants/" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## Database Architecture

### Master Database (`qualix`)
- **tenants**: Registry of all tenant organizations with metadata
- **settings**: Global platform settings
- **audit_logs**: Platform-wide audit trail

### Tenant Databases (`{slug}_qualix`)
Each tenant has a dedicated database with the following collections:

- **users**: User profiles linked to Firebase Auth UIDs with role assignments
- **projects**: Project information and metadata
- **user_stories**: User story details with project relationships  
- **generated_testcases**: AI-generated and manual test cases with validation status
- **requests**: Access requests for role assignments and approvals
- **sprint_mappings**: Sprint planning and mapping data
- **settings**: Tenant-specific configuration
- **integrations**: Third-party service integrations
- **audit_logs**: Tenant-specific audit trail
- **ai_jobs**: AI processing job queue and status

### Seeding Profiles

**Light Profile** (Development):
- 3 projects per tenant
- ~15 user stories per project  
- ~3 test cases per story
- ~120-180 total test cases

**Medium Profile** (Default):
- 5 projects per tenant
- ~50 user stories per project
- ~4 test cases per story  
- ~800-1200 total test cases

**Heavy Profile** (Load Testing):
- 8 projects per tenant
- ~100 user stories per project
- ~4 test cases per story
- ~2500-3500 total test cases

## Prerequisites

1. **Firebase Setup:** Ensure Firebase Admin SDK is properly configured
2. **Environment:** Set up your environment variables (see `.env.example`)
3. **Dependencies:** Install required Python packages (`pip install -r requirements.txt`)
4. **Firestore:** Ensure Firestore database is accessible

## Environment Variables

### Required Configuration
```bash
# Firebase Configuration (Authentication only)
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
FIREBASE_CLIENT_EMAIL=your-service-account@your-project.iam.gserviceaccount.com

# MongoDB Configuration
MONGODB_URI=mongodb://localhost:27017

# Development Mode
DEVELOPMENT_MODE=true
SKIP_AUTH=true
DEV_DEFAULT_TENANT_SLUG=demo
```

### Seeding Configuration
```bash
# Automatic seeding when creating tenants
SEED_TENANT_ON_CREATE=true
SEED_TENANT_PROFILE=medium  # light, medium, heavy

# Fine-tuning seeding volumes
SEED_PROJECTS_COUNT=5
SEED_STORIES_PER_PROJECT=50
SEED_TESTS_PER_STORY=4
SEED_SPRINTS_PER_PROJECT=3

# Data quality settings
SEED_VALID_RATE=0.65        # Fraction of test cases marked as valid
SEED_APPROVED_RATE=0.55     # Fraction of test cases approved
SEED_CLEANED_RATE=0.6       # Fraction of user stories cleaned
SEED_DAYS_RANGE=30          # Days back for timestamps
SEED_RANDOM_SEED=1234       # For deterministic seeding
```

## Usage Examples

### Development Workflow
1. Start with a fresh Firestore database
2. Run the seeding script to create sample data
3. Start the FastAPI backend
4. Start the React frontend
5. Test the application with seeded data

### Testing Workflow
1. Run seeding before each test suite
2. Use the API endpoints to seed specific collections
3. Verify data integrity with the stats endpoint

### Production Notes
⚠️ **Warning:** These scripts are intended for development and testing only. Do not run them in production environments.

## Troubleshooting

### Common Issues

1. **Firebase not initialized:**
   - Check your service account file path
   - Verify environment variables
   - Ensure Firebase project exists

2. **Permission denied:**
   - Check Firestore security rules
   - Verify service account permissions
   - Ensure proper authentication

3. **Collection already exists:**
   - Scripts check for existing documents
   - Use `--force` flag if available
   - Manually delete collections if needed

### Debug Mode
Enable debug logging by setting:
```bash
export LOG_LEVEL=DEBUG
```

## Integration with Development

### VS Code Tasks
Add to `.vscode/tasks.json`:
```json
{
  "label": "Seed Firestore",
  "type": "shell",
  "command": "python",
  "args": ["-m", "scripts.quick_seed"],
  "group": "build",
  "options": {
    "cwd": "${workspaceFolder}/backend"
  }
}
```

### Package.json Scripts
Add to `package.json`:
```json
{
  "scripts": {
    "seed-db": "cd backend && python -m scripts.quick_seed",
    "seed-full": "cd backend && python -m scripts.seed_firestore"
  }
}
```

## Next Steps

After seeding the database:

1. **Start Backend:** `uvicorn app.main:app --reload --port 8000`
2. **Start Frontend:** `npm start`
3. **View API Docs:** http://localhost:8000/docs
4. **Test Frontend:** http://localhost:3000
5. **Check Firebase Console:** View your seeded data

## Support

For issues or questions about the seeding scripts:
1. Check the logs for detailed error messages
2. Verify your Firebase configuration
3. Ensure all dependencies are installed
4. Check the Firestore security rules
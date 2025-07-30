# Firestore Seeding Scripts

This directory contains scripts for seeding the Firestore database with dummy data for development and testing purposes.

## Available Scripts

### 1. Full Seeding Script (`seed_firestore.py`)
The comprehensive seeding script with detailed output and verification.

```bash
cd backend
python -m scripts.seed_firestore
```

**Features:**
- Seeds all 5 collections with dummy data
- Checks for existing documents to avoid duplication
- Provides detailed progress output
- Verifies collections after seeding
- Shows next steps for development

### 2. Quick Seeding Script (`quick_seed.py`)
A simplified version using the SeedService class.

```bash
cd backend
python -m scripts.quick_seed
```

**Features:**
- Uses the SeedService class
- Faster execution
- Shows collection statistics
- Minimal output

### 3. API Endpoints (via admin routes)
Seed the database via HTTP requests using the admin API endpoints.

**Seed all collections:**
```bash
curl -X POST "http://localhost:8000/api/v1/admin/seed-database" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Seed single collection:**
```bash
curl -X POST "http://localhost:8000/api/v1/admin/seed-collection/projects" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Get database statistics:**
```bash
curl -X GET "http://localhost:8000/api/v1/admin/database-stats" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## Seeded Collections

The scripts create the following collections with sample data:

### 1. `tenants`
- **Document ID:** `demo_tenant`
- **Data:** Demo Company with enterprise subscription
- **Purpose:** Multi-tenant isolation testing

### 2. `users`
- **Document ID:** `demo_user_001`
- **Data:** QA Engineer user with demo tenant
- **Purpose:** Authentication and role testing

### 3. `projects`
- **Document ID:** `demo_project_001`
- **Data:** E-commerce Platform project
- **Purpose:** Project management testing

### 4. `user-stories`
- **Document ID:** `demo_story_001`
- **Data:** User Login Flow story
- **Purpose:** User story management testing

### 5. `test-cases`
- **Document ID:** `demo_testcase_001`
- **Data:** Successful User Login test case
- **Purpose:** Test case management and AI generation testing

## Prerequisites

1. **Firebase Setup:** Ensure Firebase Admin SDK is properly configured
2. **Environment:** Set up your environment variables (see `.env.example`)
3. **Dependencies:** Install required Python packages (`pip install -r requirements.txt`)
4. **Firestore:** Ensure Firestore database is accessible

## Environment Variables

Make sure these environment variables are set:

```bash
# Firebase Configuration
FIREBASE_PROJECT_ID=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=path/to/service-account.json

# Development Mode (optional)
DEVELOPMENT_MODE=true
FIREBASE_AUTH_EMULATOR_HOST=localhost:9099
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
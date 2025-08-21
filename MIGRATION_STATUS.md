# Migration Status: Firestore → MongoDB + Firebase Auth

## ⚠️ Migration In Progress

**Current Status**: The project is in a **hybrid state** with MongoDB infrastructure set up but most services still using Firestore.

### Database Infrastructure

- ✅ **MongoDB Connection**: Local MongoDB at localhost:27017
- ✅ **Database Service**: `backend/app/database/mongodb.py`
- ✅ **Indexes**: Optimized indexes for tenant isolation and performance
- ✅ **Sample Data**: Seed scripts available and sample data seeded by default

### Backend Services (Current State)

- ⏳ **Some supporting services still use Firestore** (e.g., `DashboardService`, `RequestService`) – migration in progress
- ✅ **MongoDB Infrastructure**: Connection and database classes ready
- ⏳ **Service Migration**: Services need to be updated to use MongoDB instead of Firestore

### API Endpoints (Current State)

- ✅ **Health Check**: `GET /health`
- ⏳ **Minor endpoints**: Some admin/statistics endpoints still read from Firestore; core CRUD endpoints now use MongoDB
- ⏳ **Need Migration**: All API endpoints need to be updated to use MongoDB services

### Authentication

- ✅ **Firebase Auth**: Maintained for user authentication
- ✅ **JWT Tokens**: Working with existing middleware
- ✅ **User Profiles**: Migrated to MongoDB

## 🔄 Required Migration Steps

### Priority 1: Core Services Migration

1. **Update UserStoryService** to use MongoDB instead of `firebase_admin.firestore`
2. **Update TestCaseService** to use MongoDB instead of `firebase_admin.firestore`
3. **Update ProjectService** to use MongoDB instead of `firebase_admin.firestore`
4. **Update UserService** to use MongoDB instead of `firebase_admin.firestore`

### Priority 2: Supporting Services

1. **Update RequestService** to use MongoDB
2. **Update DashboardService** to use MongoDB
3. **Update SimpleDataService** to use MongoDB
4. **Update SeedService** to seed MongoDB instead of Firestore

### Priority 3: Frontend Updates

- ⏳ **API Service Calls**: May need updates for new MongoDB response formats
- ⏳ **Error Handling**: Update for MongoDB-specific errors
- ⏳ **Data Models**: Verify compatibility with MongoDB responses

## 🏗️ Current Architecture

```text
Frontend (React + Firebase Auth)
    ↓
Backend API (FastAPI)
    ↓
┌─────────────────┬─────────────────┐
│   Firebase Auth │     MongoDB     │
│   (Users/Tokens)│   (App Data)    │
└─────────────────┴─────────────────┘
```

## 📊 Data Collections Status

### ✅ Migrated to MongoDB

- **projects**: Project management data
- **user_stories**: User stories with project relationships
- **generated_testcases**: Test cases linked to user stories
- **users**: User profiles (linked to Firebase Auth UIDs)
- **requests**: Access requests for role management
- **sprint_mappings**: Sprint planning data
- **releases**: Release management data

### 🔄 Migration Strategy

1. **Hybrid Approach**: Firebase Auth + MongoDB Data
2. **Tenant Isolation**: Maintained with MongoDB queries
3. **User Linking**: MongoDB user profiles linked via Firebase UID
4. **API Compatibility**: Preserved existing API contracts

## 🚀 Next Steps

### Priority 1: Core Service Implementation

1. Migrate `UserStoryService` to MongoDB
2. Migrate `TestCaseService` to MongoDB
3. Update corresponding API routes

### Priority 2: User Management

1. Migrate `RequestService` to MongoDB
2. Update user management workflows
3. Test user approval/rejection flows

### Priority 3: Advanced Features

1. Migrate AI services
2. Update admin functionalities
3. Migrate complex project service

### Priority 4: Frontend Updates

1. Test all frontend functionality
2. Update error handling
3. Optimize API calls

## 🧪 Testing Status

### ✅ Tested and Working

- MongoDB connection and indexing
- Dashboard statistics and charts
- Projects listing and details
- Authentication middleware
- Tenant isolation

### ⏳ Needs Testing

- User story operations
- Test case management
- Request workflows
- AI test generation
- Admin operations

## 📝 Migration Commands

### Start Development Environment

```bash
# Start MongoDB
brew services start mongodb-community

# Start Backend
cd backend && source venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Start Frontend
cd frontend && npm start
```

### Seed Sample Data

```bash
cd backend
python scripts/seed_mongodb_sample.py
```

### Test API Endpoints

```bash
# Health check
curl http://localhost:8000/health

# Dashboard stats
curl -H "Authorization: Bearer test-token" \
     http://localhost:8000/api/v1/dashboard/stats

# Projects list
curl -H "Authorization: Bearer test-token" \
     http://localhost:8000/api/v1/projects-simple/
```

## 🎯 Success Metrics

- ✅ **Database**: MongoDB running locally
- ✅ **Backend**: API server responding
- ✅ **Frontend**: React app loading at localhost:3000
- ✅ **Authentication**: Firebase Auth working
- ✅ **Data Flow**: End-to-end data retrieval working

## 📞 Support

For issues with the migration:

1. Check `DEVELOPMENT_SETUP.md` for setup instructions
2. Verify MongoDB is running: `mongosh --eval "db.adminCommand('ping')"`
3. Check backend logs for database connection errors
4. Ensure sample data is seeded properly

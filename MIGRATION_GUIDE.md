# MongoDB Migration Guide: Firestore → MongoDB + Firebase Auth

## ⚠️ Current Migration Status

**Current State**: The Qualix project is in a **hybrid state** with:
- ✅ **MongoDB Infrastructure**: Connection, indexes, and database classes ready
- ✅ **Database Service**: `backend/app/database/mongodb.py` with optimized indexes for tenant isolation
- ⚠️ **Backend Services**: Most services still using `firebase_admin.firestore`
- ⚠️ **Data**: Currently stored in Firebase Firestore with migration in progress

### Database Infrastructure
- ✅ **MongoDB Connection**: Local MongoDB at localhost:27017
- ✅ **Indexes**: Optimized for tenant isolation and performance
- ⏳ **Sample Data**: Needs to be seeded in MongoDB

### Backend Services (Current State)
- ⚠️ **Using Firestore**: `UserStoryService`, `TestCaseService`, `RequestService`, `ProjectService`, `UserService`, `DashboardService`
- ✅ **MongoDB Infrastructure**: Connection and database classes ready

### API Endpoints (Current State)
- ✅ **Health Check**: `GET /health`
- ⚠️ **All other endpoints**: Still using Firestore services

### Authentication
- ✅ **Firebase Auth**: Maintained for user authentication
- ✅ **JWT Tokens**: Working with existing middleware
- ⏳ **User Profiles**: Need to migrate from Firestore to MongoDB

## 🏗️ Current Architecture

```
Frontend (React + Firebase Auth)
    ↓
Backend API (FastAPI)
    ↓
┌─────────────────┬─────────────────┐
│   Firebase Auth │    MongoDB      │
│   (Users/Tokens)│   (App Data)    │
└─────────────────┴─────────────────┘
```

## 📊 Data Collections Status

### ✅ Migrated to MongoDB Schema
- **projects**: Project management data
- **user_stories**: User stories with project relationships
- **generated_testcases**: Test cases linked to user stories
- **users**: User profiles (linked to Firebase Auth UIDs)
- **requests**: Access requests for role management
- **sprint_mappings**: Sprint planning data
- **releases**: Release management data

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

### All Services in `backend/app/services/` to Update:
- `user_story_service.py` - Uses `firebase_admin.firestore`
- `test_case_service.py` - Uses `firebase_admin.firestore`
- `project_service.py` - Uses `firebase_admin.firestore`
- `user_service.py` - Uses `firebase_admin.firestore`
- `dashboard_service.py` - Uses `firebase_admin.firestore`
- `request_service.py` - Uses `firebase_admin.firestore`
- `simple_data_service.py` - Uses `firebase_admin.firestore`
- `seed_service.py` - Seeds Firestore, needs to seed MongoDB

#### Migration Pattern:

**Before (Firestore):**
```python
from firebase_admin import firestore

class UserStoryService:
    def __init__(self):
        self.db = firestore.client()
        self.collection_name = "user_stories"
    
    async def get_user_stories(self, tenant_id: str):
        query = self.db.collection(self.collection_name)
        query = query.where("tenant_id", "==", tenant_id)
        docs = query.stream()
        return [doc.to_dict() for doc in docs]
```

**After (MongoDB):**
```python
from ..database.mongodb import mongodb

class UserStoryService:
    def __init__(self):
        pass
    
    def _get_db(self):
        return mongodb.get_database()
    
    async def get_user_stories(self, tenant_id: str):
        db = self._get_db()
        collection = db.user_stories
        cursor = collection.find({"tenant_id": tenant_id})
        return await cursor.to_list(length=None)
```

### 2. Update Query Patterns

#### Firestore → MongoDB Query Mapping:

| Firestore | MongoDB |
|-----------|---------|
| `collection.where("field", "==", value)` | `collection.find({"field": value})` |
| `collection.where("field", "in", [values])` | `collection.find({"field": {"$in": [values]}})` |
| `collection.order_by("field")` | `collection.find().sort("field", 1)` |
| `collection.limit(10)` | `collection.find().limit(10)` |
| `collection.offset(20)` | `collection.find().skip(20)` |
| `doc.to_dict()` | `doc` (already a dict) |

### 3. Data Migration

After updating services, migrate data from Firestore to MongoDB:

```bash
# Create a data migration script
python scripts/migrate_firestore_to_mongodb.py

# Verify migration
python verify_mongodb_integration.py
```

### 4. Update Tests

Update test files to use MongoDB instead of Firestore:
- Update test fixtures
- Update mock data setup
- Update assertions for MongoDB document format

### 5. Environment Configuration

Ensure MongoDB connection is configured:

```env
# .env
MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_DATABASE=qualix
```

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

## Migration Checklist

### Core Services
- [ ] Update `user_story_service.py` to use MongoDB
- [ ] Update `test_case_service.py` to use MongoDB
- [ ] Update `project_service.py` to use MongoDB
- [ ] Update `user_service.py` to use MongoDB

### Supporting Services
- [ ] Update `dashboard_service.py` to use MongoDB
- [ ] Update `request_service.py` to use MongoDB
- [ ] Update `simple_data_service.py` to use MongoDB
- [ ] Update `seed_service.py` to seed MongoDB

### Data Migration
- [ ] Create data migration script
- [ ] Migrate data from Firestore to MongoDB

### Testing & Verification
- [ ] Update tests to use MongoDB
- [ ] Verify all API endpoints work with MongoDB
- [ ] Test user story operations
- [ ] Test test case management
- [ ] Test request workflows
- [ ] Test AI test generation
- [ ] Test admin operations

### Documentation
- [x] Update migration documentation
- [ ] Update API documentation
- [ ] Update development setup guides

## Testing After Migration

1. **Start MongoDB**: `brew services start mongodb-community`
2. **Start Backend**: `uvicorn app.main:app --reload --port 8000`
3. **Test API Endpoints**: Verify all endpoints return data from MongoDB
4. **Start Frontend**: `npm start`
5. **Test UI**: Verify all pages display data correctly

## Rollback Plan

If migration fails:
1. Revert service changes to use Firestore
2. Ensure Firestore data is intact
3. Test all functionality works with Firestore
4. Debug MongoDB issues before retrying migration

## 🎯 Success Metrics

- ✅ **Database**: MongoDB running locally
- ✅ **Backend**: API server responding
- ✅ **Frontend**: React app loading at localhost:3000
- ✅ **Authentication**: Firebase Auth working
- ✅ **Data Flow**: End-to-end data retrieval working

## 🔄 Migration Strategy
1. **Hybrid Approach**: Firebase Auth + MongoDB Data
2. **Tenant Isolation**: Maintained with MongoDB queries
3. **User Linking**: MongoDB user profiles linked via Firebase UID
4. **API Compatibility**: Preserved existing API contracts

## Benefits After Migration

- **Performance**: Faster queries with MongoDB indexes
- **Flexibility**: More flexible data modeling
- **Local Development**: No external dependencies
- **Cost**: Reduced Firebase usage costs
- **Control**: Full control over data storage and backup
- **Multi-Tenant**: Better support for database-per-tenant model
- **Scalability**: Improved scaling options for growing data

## 📞 Support

For issues with the migration:
1. Check `DEVELOPMENT_SETUP.md` for setup instructions
2. Verify MongoDB is running: `mongosh --eval "db.adminCommand('ping')"`
3. Check backend logs for database connection errors
4. Ensure sample data is seeded properly
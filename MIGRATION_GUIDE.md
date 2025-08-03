# MongoDB Migration Guide

## Current State

The Qualix project is in a **hybrid state** with:
- ✅ **MongoDB Infrastructure**: Connection, indexes, and database classes ready
- ⚠️ **Backend Services**: Still using `firebase_admin.firestore`
- ⚠️ **Data**: Currently stored in Firebase Firestore

## Required Migration Steps

### 1. Update Backend Services

All services in `backend/app/services/` need to be updated to use MongoDB instead of Firestore:

#### Services to Migrate:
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

## Migration Checklist

- [ ] Update `user_story_service.py` to use MongoDB
- [ ] Update `test_case_service.py` to use MongoDB
- [ ] Update `project_service.py` to use MongoDB
- [ ] Update `user_service.py` to use MongoDB
- [ ] Update `dashboard_service.py` to use MongoDB
- [ ] Update `request_service.py` to use MongoDB
- [ ] Update `simple_data_service.py` to use MongoDB
- [ ] Update `seed_service.py` to seed MongoDB
- [ ] Create data migration script
- [ ] Migrate data from Firestore to MongoDB
- [ ] Update tests to use MongoDB
- [ ] Verify all API endpoints work with MongoDB
- [ ] Update documentation to reflect MongoDB usage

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

## Benefits After Migration

- **Performance**: Faster queries with MongoDB indexes
- **Flexibility**: More flexible data modeling
- **Local Development**: No external dependencies
- **Cost**: Reduced Firebase usage costs
- **Control**: Full control over data storage and backup
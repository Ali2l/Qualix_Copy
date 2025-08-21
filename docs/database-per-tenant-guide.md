# Database-per-Tenant Architecture Guide

## Overview

Qualix now uses a true database-per-tenant architecture to ensure strong data isolation between tenants. This document explains how the implementation works and how to use it in your code.

## Key Components

### 1. Tenant Router (`app/db/tenant_router.py`)

The Tenant Router manages MongoDB connections and provides access to both the master database and tenant-specific databases:

- Uses a single `MotorClient` instance for all database connections
- Provides access to the master database (`qualix`) which contains tenant metadata
- Maps tenant slugs to their specific databases
- Offers a convenience method to get the tenant database from a request object

```python
# Example usage in services
from ..db.tenant_router import get_tenant_db_from_request

async def some_method(self, request: Request):
    # Get tenant-specific database from request context
    db = await get_tenant_db_from_request(request)
    
    # Now you can use db to access tenant-specific collections
    result = await db.some_collection.find_one({...})
```

### 2. Tenant Context Middleware (`app/middleware/tenant_context.py`)

The Tenant Context Middleware:

- Extracts tenant slug from request hostname (subdomain)
- Supports both `*.qualix.local` and `*.qualix.com` patterns
- Looks up tenant info in the master database using the slug
- Sets tenant context in `request.state.tenant_info`
- Automatically bypasses tenant lookup for `/admin/*` routes (uses master DB)

### 3. MongoDB Service Patterns

All MongoDB services now:

- Accept `request: Request` instead of `tenant_id: str` parameters
- Use `_get_db_from_request(request)` to get the tenant-specific database
- No longer need to filter by `tenant_id` in queries since each tenant has its own database

## Tenant Database Structure

- Master database name: `qualix`
- Tenant database name format: `<slug>_qualix`
- Master database contains a `tenants` collection with tenant metadata:

  ```json
  {
    "name": "Tenant One",
    "slug": "tenant1",
    "db_name": "tenant1_qualix",
    "status": "active",
    "created_at": "2023-08-12T15:30:45.123Z"
  }
  ```

## Setup and Configuration

### Database Initialization

Run the setup script to initialize the master database and sample tenant databases:

```bash
cd backend
python scripts/setup_tenant_dbs.py
```

Options:

- `--drop`: Drop existing tenant collections before setup
- `--update`: Update existing tenant records

### Local Development Setup

For local development, you need to configure your `/etc/hosts` file to handle subdomains:

```text
127.0.0.1    qualix.local
127.0.0.1    tenant1.qualix.local
127.0.0.1    tenant2.qualix.local
127.0.0.1    demo.qualix.local
```

## Usage Guidelines

### Converting Service Methods

When converting a service method from the old shared-DB pattern to DB-per-tenant:

1. Change method signature to accept `request: Request` instead of `tenant_id: str`
2. Update the database access method to use `_get_db_from_request(request)`
3. Remove `tenant_id` filters from MongoDB queries

Before:

```python
async def get_items(self, tenant_id: str, limit: int = 50):
    db = await self._get_db()
    query_filter = {"tenant_id": tenant_id}
    cursor = db.items.find(query_filter).limit(limit)
    return await cursor.to_list(length=limit)
```

After:

```python
async def get_items(self, request: Request, limit: int = 50):
    db = await self._get_db_from_request(request)
    query_filter = {}  # No tenant_id filter needed
    cursor = db.items.find(query_filter).limit(limit)
    return await cursor.to_list(length=limit)
```

### Converting Route Handlers

In route handlers:

1. Pass the `request` object to service methods instead of extracting tenant_id
2. The tenant context is automatically available in `request.state.tenant_info`

Before:

```python
@router.get("/items/")
async def get_items(request: Request):
    tenant_id = request.state.user.get("tenant_id")
    return await item_service.get_items(tenant_id=tenant_id)
```

After:

```python
@router.get("/items/")
async def get_items(request: Request):
    # Just pass the request object to the service method
    return await item_service.get_items(request=request)
```

## Security and Admin Routes

- `/admin/*` routes automatically use the master database
- No tenant lookup is performed for admin routes, ensuring admin operations affect the master database
- Authentication and authorization still apply to admin routes

## Testing

Test your tenant-specific code by using proper hostnames in test requests:

```python
response = client.get("/api/endpoint", headers={"Host": "tenant1.qualix.local"})
```

## Troubleshooting

1. **No tenant found for slug**: Ensure the tenant exists in the master database's `tenants` collection
2. **Connection errors**: Check MongoDB connection string and ensure MongoDB is running
3. **Database permissions**: Verify that your MongoDB user has permissions to access all tenant databases

## Additional Resources

See the following files for more details:

- `backend/app/db/tenant_router.py`
- `backend/app/middleware/tenant_context.py`
- `backend/tests/test_tenant_context.py`

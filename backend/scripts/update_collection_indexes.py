#!/usr/bin/env python3
"""
Update MongoDB indexes for optimal performance.

This script creates all necessary indexes for tenant database collections
based on the query patterns used in the code.
"""

import asyncio
import logging
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import OperationFailure
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# MongoDB connection
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
MASTER_DB_NAME = "qualix"

# Index definitions based on code usage patterns
COLLECTION_INDEXES = {
    "generated_testcases": [
        # Single field indexes
        {"keys": [("project_id", 1)], "name": "testcases_project_id"},
        {"keys": [("user_story_id", 1)], "name": "testcases_user_story_id"},
        {"keys": [("status", 1)], "name": "testcases_status"},
        {"keys": [("approved", 1)], "name": "testcases_approved"},
        {"keys": [("created_at", -1)], "name": "testcases_created_at_desc"},
        {"keys": [("priority", 1)], "name": "testcases_priority"},
        {"keys": [("type", 1)], "name": "testcases_type"},
        {"keys": [("release", 1)], "name": "testcases_release"},
        {"keys": [("sprint", 1)], "name": "testcases_sprint"},
        
        # Compound indexes for dashboard queries
        {"keys": [("project_id", 1), ("status", 1)], "name": "testcases_project_status"},
        {"keys": [("project_id", 1), ("approved", 1)], "name": "testcases_project_approved"},
        {"keys": [("project_id", 1), ("release", 1)], "name": "testcases_project_release"},
        {"keys": [("user_story_id", 1), ("status", 1)], "name": "testcases_story_status"},
        {"keys": [("created_at", -1), ("status", 1)], "name": "testcases_created_status"},
        
        # Text search index
        {"keys": [("title", "text"), ("description", "text")], "name": "testcases_text_search"}
    ],
    
    "projects": [
        # Single field indexes
        {"keys": [("status", 1)], "name": "projects_status"},
        {"keys": [("priority", 1)], "name": "projects_priority"},
        {"keys": [("created_at", -1)], "name": "projects_created_at_desc"},
        {"keys": [("updated_at", -1)], "name": "projects_updated_at_desc"},
        {"keys": [("created_by", 1)], "name": "projects_created_by"},
        
        # Text search index
        {"keys": [("name", "text"), ("description", "text")], "name": "projects_text_search"}
    ],
    
    "user_stories": [
        # Single field indexes
        {"keys": [("project_id", 1)], "name": "stories_project_id"},
        {"keys": [("status", 1)], "name": "stories_status"},
        {"keys": [("priority", 1)], "name": "stories_priority"},
        {"keys": [("sprint", 1)], "name": "stories_sprint"},
        {"keys": [("release", 1)], "name": "stories_release"},
        {"keys": [("cleaned", 1)], "name": "stories_cleaned"},
        {"keys": [("created_at", -1)], "name": "stories_created_at_desc"},
        {"keys": [("updated_at", -1)], "name": "stories_updated_at_desc"},
        
        # Compound indexes for dashboard queries
        {"keys": [("project_id", 1), ("status", 1)], "name": "stories_project_status"},
        {"keys": [("project_id", 1), ("cleaned", 1)], "name": "stories_project_cleaned"},
        {"keys": [("project_id", 1), ("release", 1)], "name": "stories_project_release"},
        {"keys": [("project_id", 1), ("sprint", 1)], "name": "stories_project_sprint"},
        
        # Text search index
        {"keys": [("title", "text"), ("description", "text")], "name": "stories_text_search"}
    ],
    
    "users": [
        # Single field indexes
        {"keys": [("uid", 1)], "name": "users_uid", "unique": True},
        {"keys": [("email", 1)], "name": "users_email"},
        {"keys": [("status", 1)], "name": "users_status"},
        {"keys": [("role", 1)], "name": "users_role"},
        {"keys": [("createdAt", -1)], "name": "users_created_at_desc"},
        
        # Compound indexes
        {"keys": [("status", 1), ("role", 1)], "name": "users_status_role"}
    ],
    
    "requests": [
        # Single field indexes
        {"keys": [("status", 1)], "name": "requests_status"},
        {"keys": [("type", 1)], "name": "requests_type"},
        {"keys": [("created_at", -1)], "name": "requests_created_at_desc"},
        {"keys": [("created_by", 1)], "name": "requests_created_by"},
        {"keys": [("processed_by", 1)], "name": "requests_processed_by"},
        
        # Compound indexes
        {"keys": [("status", 1), ("type", 1)], "name": "requests_status_type"},
        {"keys": [("created_by", 1), ("status", 1)], "name": "requests_creator_status"}
    ],
    
    "settings": [
        # Single field indexes
        {"keys": [("tenant_id", 1)], "name": "settings_tenant_id", "unique": True},
        {"keys": [("updated_at", -1)], "name": "settings_updated_at_desc"}
    ],
    
    "sprint_mappings": [
        # Single field indexes
        {"keys": [("project_id", 1)], "name": "sprints_project_id"},
        {"keys": [("sprint_name", 1)], "name": "sprints_name"},
        {"keys": [("release", 1)], "name": "sprints_release"},
        {"keys": [("status", 1)], "name": "sprints_status"},
        {"keys": [("start_date", 1)], "name": "sprints_start_date"},
        {"keys": [("end_date", 1)], "name": "sprints_end_date"},
        
        # Compound indexes
        {"keys": [("project_id", 1), ("release", 1)], "name": "sprints_project_release"},
        {"keys": [("project_id", 1), ("status", 1)], "name": "sprints_project_status"}
    ],
    
    "integrations": [
        # Single field indexes
        {"keys": [("type", 1)], "name": "integrations_type"},
        {"keys": [("status", 1)], "name": "integrations_status"},
        {"keys": [("created_by", 1)], "name": "integrations_created_by"},
        {"keys": [("created_at", -1)], "name": "integrations_created_at_desc"},
        {"keys": [("last_sync", -1)], "name": "integrations_last_sync_desc"},
        
        # Compound indexes
        {"keys": [("type", 1), ("status", 1)], "name": "integrations_type_status"}
    ]
}

async def get_tenant_databases(client):
    """Get all tenant database names."""
    master_db = client[MASTER_DB_NAME]
    tenants_collection = master_db.tenants
    
    tenant_dbs = []
    async for tenant in tenants_collection.find({}):
        db_name = tenant.get("db_name")
        if db_name:
            tenant_dbs.append(db_name)
    
    return tenant_dbs

async def create_index(collection, index_def):
    """Create a single index on a collection."""
    try:
        keys = index_def["keys"]
        options = {k: v for k, v in index_def.items() if k != "keys"}
        
        await collection.create_index(keys, **options)
        return True
    except Exception as e:
        logger.error(f"❌ Failed to create index {index_def.get('name', 'unnamed')}: {e}")
        return False

async def update_indexes_for_collection(db, collection_name, indexes):
    """Update indexes for a single collection."""
    collection = db[collection_name]
    
    success_count = 0
    total_count = len(indexes)
    
    for index_def in indexes:
        success = await create_index(collection, index_def)
        if success:
            success_count += 1
    
    logger.info(f"  📊 {collection_name}: {success_count}/{total_count} indexes created")
    return success_count == total_count

async def update_indexes_for_database(client, db_name):
    """Update indexes for all collections in a database."""
    logger.info(f"🔄 Updating indexes for database: {db_name}")
    db = client[db_name]
    
    successful_collections = 0
    total_collections = len(COLLECTION_INDEXES)
    
    for collection_name, indexes in COLLECTION_INDEXES.items():
        success = await update_indexes_for_collection(db, collection_name, indexes)
        if success:
            successful_collections += 1
    
    logger.info(f"📊 Database {db_name}: {successful_collections}/{total_collections} collections updated successfully")
    return successful_collections == total_collections

async def main():
    """Main function to update all indexes."""
    logger.info("🚀 Starting MongoDB index update process...")
    
    # Connect to MongoDB
    client = AsyncIOMotorClient(MONGODB_URI)
    
    try:
        # Test connection
        await client.admin.command('ping')
        logger.info("✅ Connected to MongoDB")
        
        # Get all tenant databases
        tenant_dbs = await get_tenant_databases(client)
        logger.info(f"📋 Found {len(tenant_dbs)} tenant databases: {tenant_dbs}")
        
        if not tenant_dbs:
            logger.warning("⚠️ No tenant databases found. Make sure tenants are properly configured.")
            return
        
        # Update indexes for each tenant database
        successful_dbs = 0
        total_indexes = sum(len(indexes) for indexes in COLLECTION_INDEXES.values())
        
        for db_name in tenant_dbs:
            success = await update_indexes_for_database(client, db_name)
            if success:
                successful_dbs += 1
        
        # Summary
        logger.info("=" * 60)
        logger.info("📊 INDEX UPDATE SUMMARY")
        logger.info("=" * 60)
        logger.info(f"✅ Successfully updated: {successful_dbs}/{len(tenant_dbs)} databases")
        logger.info(f"📝 Collections per database: {len(COLLECTION_INDEXES)}")
        logger.info(f"🔍 Total indexes per database: {total_indexes}")
        
        if successful_dbs == len(tenant_dbs):
            logger.info("🎉 All indexes updated successfully!")
        else:
            logger.warning(f"⚠️ {len(tenant_dbs) - successful_dbs} databases had issues")
        
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
    finally:
        client.close()
        logger.info("🔌 Disconnected from MongoDB")

if __name__ == "__main__":
    asyncio.run(main())
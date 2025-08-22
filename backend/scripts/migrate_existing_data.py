#!/usr/bin/env python3
"""
Migrate existing data to match new schema requirements.

This script updates existing documents to include missing fields
that are now required by the updated schemas.
"""

import asyncio
import logging
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime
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

async def migrate_generated_testcases(db):
    """Migrate generated_testcases collection."""
    collection = db.generated_testcases
    
    # Find documents missing required fields
    cursor = collection.find({})
    updated_count = 0
    
    async for doc in cursor:
        updates = {}
        
        # Add missing fields with default values
        if "steps" not in doc:
            updates["steps"] = ["Step 1: Navigate to the feature", "Step 2: Perform the action", "Step 3: Verify the result"]
        
        if "expected_result" not in doc:
            updates["expected_result"] = "The system should behave as expected according to the user story requirements"
        
        if "priority" not in doc:
            updates["priority"] = "medium"
        
        if "type" not in doc:
            updates["type"] = "manual"
        
        if "tags" not in doc:
            updates["tags"] = ["migrated"]
        
        if "updated_at" not in doc:
            updates["updated_at"] = doc.get("created_at", datetime.utcnow())
        
        if "sprint" not in doc:
            updates["sprint"] = "backlog"
        
        if "release" not in doc:
            updates["release"] = "v1.0"
        
        # Update document if there are changes
        if updates:
            await collection.update_one({"_id": doc["_id"]}, {"$set": updates})
            updated_count += 1
    
    logger.info(f"  ✅ Updated {updated_count} test case documents")
    return updated_count

async def migrate_projects(db):
    """Migrate projects collection."""
    collection = db.projects
    
    cursor = collection.find({})
    updated_count = 0
    
    async for doc in cursor:
        updates = {}
        
        # Add missing fields with default values
        if "priority" not in doc:
            updates["priority"] = "medium"
        
        if "team_size" not in doc:
            # Try to get from metadata first
            metadata = doc.get("metadata", {})
            updates["team_size"] = metadata.get("team_size", 5)
        
        if "technology_stack" not in doc:
            metadata = doc.get("metadata", {})
            updates["technology_stack"] = metadata.get("technology_stack", ["JavaScript", "Python"])
        
        if "estimated_duration" not in doc:
            metadata = doc.get("metadata", {})
            updates["estimated_duration"] = metadata.get("estimated_duration", "3 months")
        
        if "tags" not in doc:
            updates["tags"] = ["migrated"]
        
        if "updated_at" not in doc:
            updates["updated_at"] = doc.get("created_at", datetime.utcnow())
        
        # Update document if there are changes
        if updates:
            await collection.update_one({"_id": doc["_id"]}, {"$set": updates})
            updated_count += 1
    
    logger.info(f"  ✅ Updated {updated_count} project documents")
    return updated_count

async def migrate_user_stories(db):
    """Migrate user_stories collection."""
    collection = db.user_stories
    
    cursor = collection.find({})
    updated_count = 0
    
    async for doc in cursor:
        updates = {}
        
        # Add missing fields with default values
        if "priority" not in doc:
            updates["priority"] = "medium"
        
        if "sprint" not in doc:
            updates["sprint"] = "backlog"
        
        if "release" not in doc:
            updates["release"] = "v1.0"
        
        if "cleaned" not in doc:
            updates["cleaned"] = False
        
        if "updated_at" not in doc:
            updates["updated_at"] = doc.get("created_at", datetime.utcnow())
        
        if "acceptance_criteria" not in doc:
            updates["acceptance_criteria"] = ["Acceptance criteria to be defined"]
        
        if "story_points" not in doc:
            updates["story_points"] = 3
        
        if "tags" not in doc:
            updates["tags"] = ["migrated"]
        
        # Update document if there are changes
        if updates:
            await collection.update_one({"_id": doc["_id"]}, {"$set": updates})
            updated_count += 1
    
    logger.info(f"  ✅ Updated {updated_count} user story documents")
    return updated_count

async def migrate_users(db):
    """Migrate users collection."""
    collection = db.users
    
    cursor = collection.find({})
    updated_count = 0
    
    async for doc in cursor:
        updates = {}
        
        # Ensure updatedAt field exists
        if "updatedAt" not in doc:
            updates["updatedAt"] = doc.get("createdAt", datetime.utcnow())
        
        # Update document if there are changes
        if updates:
            await collection.update_one({"_id": doc["_id"]}, {"$set": updates})
            updated_count += 1
    
    logger.info(f"  ✅ Updated {updated_count} user documents")
    return updated_count

async def migrate_requests(db):
    """Migrate requests collection."""
    collection = db.requests
    
    cursor = collection.find({})
    updated_count = 0
    
    async for doc in cursor:
        updates = {}
        
        # Add missing fields with default values
        if "updated_at" not in doc:
            updates["updated_at"] = doc.get("created_at", datetime.utcnow())
        
        if "data" not in doc:
            updates["data"] = {}
        
        # Update document if there are changes
        if updates:
            await collection.update_one({"_id": doc["_id"]}, {"$set": updates})
            updated_count += 1
    
    logger.info(f"  ✅ Updated {updated_count} request documents")
    return updated_count

async def migrate_sprint_mappings(db):
    """Migrate sprint_mappings collection."""
    collection = db.sprint_mappings
    
    cursor = collection.find({})
    updated_count = 0
    
    async for doc in cursor:
        updates = {}
        
        # Add missing fields with default values
        if "status" not in doc:
            updates["status"] = "active"
        
        if "created_at" not in doc:
            updates["created_at"] = datetime.utcnow()
        
        if "updated_at" not in doc:
            updates["updated_at"] = datetime.utcnow()
        
        # Update document if there are changes
        if updates:
            await collection.update_one({"_id": doc["_id"]}, {"$set": updates})
            updated_count += 1
    
    logger.info(f"  ✅ Updated {updated_count} sprint mapping documents")
    return updated_count

async def migrate_integrations(db):
    """Migrate integrations collection."""
    collection = db.integrations
    
    cursor = collection.find({})
    updated_count = 0
    
    async for doc in cursor:
        updates = {}
        
        # Add missing fields with default values
        if "updated_at" not in doc:
            updates["updated_at"] = doc.get("created_at", datetime.utcnow())
        
        if "config" not in doc:
            updates["config"] = {}
        
        if "credentials" not in doc:
            updates["credentials"] = {}
        
        # Update document if there are changes
        if updates:
            await collection.update_one({"_id": doc["_id"]}, {"$set": updates})
            updated_count += 1
    
    logger.info(f"  ✅ Updated {updated_count} integration documents")
    return updated_count

async def migrate_database(client, db_name):
    """Migrate all collections in a database."""
    logger.info(f"🔄 Migrating data in database: {db_name}")
    db = client[db_name]
    
    total_updated = 0
    
    # Migrate each collection
    migrations = [
        ("generated_testcases", migrate_generated_testcases),
        ("projects", migrate_projects),
        ("user_stories", migrate_user_stories),
        ("users", migrate_users),
        ("requests", migrate_requests),
        ("sprint_mappings", migrate_sprint_mappings),
        ("integrations", migrate_integrations)
    ]
    
    for collection_name, migration_func in migrations:
        try:
            updated_count = await migration_func(db)
            total_updated += updated_count
        except Exception as e:
            logger.error(f"❌ Error migrating {collection_name}: {e}")
    
    logger.info(f"📊 Database {db_name}: {total_updated} total documents updated")
    return total_updated

async def main():
    """Main function to migrate all data."""
    logger.info("🚀 Starting MongoDB data migration process...")
    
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
        
        # Migrate data for each tenant database
        total_updated = 0
        for db_name in tenant_dbs:
            updated_count = await migrate_database(client, db_name)
            total_updated += updated_count
        
        # Summary
        logger.info("=" * 60)
        logger.info("📊 DATA MIGRATION SUMMARY")
        logger.info("=" * 60)
        logger.info(f"✅ Processed: {len(tenant_dbs)} databases")
        logger.info(f"📝 Total documents updated: {total_updated}")
        logger.info("🎉 Data migration completed successfully!")
        
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
    finally:
        client.close()
        logger.info("🔌 Disconnected from MongoDB")

if __name__ == "__main__":
    asyncio.run(main())
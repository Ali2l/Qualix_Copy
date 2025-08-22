#!/usr/bin/env python3
"""
Update MongoDB collection schemas to match code implementation.

This script updates the JSON schema validation for all tenant database collections
to ensure they match what the frontend and backend code expects.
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

# Updated schemas that match the code implementation
COLLECTION_SCHEMAS = {
    "generated_testcases": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["_id", "approved", "created_at", "created_by", "description", "project_id", "status", "title", "user_story_id"],
            "properties": {
                "_id": {"bsonType": "string"},
                "approved": {"bsonType": "bool"},
                "created_at": {"bsonType": "date"},
                "created_by": {"bsonType": "string"},
                "description": {"bsonType": "string"},
                "project_id": {"bsonType": "string"},
                "status": {"bsonType": "string"},
                "title": {"bsonType": "string"},
                "user_story_id": {"bsonType": "string"},
                # Additional fields used by the code
                "steps": {"bsonType": "array", "items": {"bsonType": "string"}},
                "expected_result": {"bsonType": "string"},
                "priority": {"bsonType": "string"},
                "type": {"bsonType": "string"},
                "tags": {"bsonType": "array", "items": {"bsonType": "string"}},
                "sprint": {"bsonType": "string"},
                "release": {"bsonType": "string"},
                "updated_at": {"bsonType": "date"},
                "estimated_duration": {"bsonType": "int"},
                "reviewed_by": {"bsonType": "string"},
                "reviewed_at": {"bsonType": "date"},
                "review_comments": {"bsonType": "string"},
                "job_id": {"bsonType": "string"},
                "test_case_id": {"bsonType": "string"}
            }
        }
    },
    
    "projects": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["_id", "created_at", "created_by", "description", "name", "status"],
            "properties": {
                "_id": {"bsonType": "string"},
                "created_at": {"bsonType": "date"},
                "created_by": {"bsonType": "string"},
                "description": {"bsonType": "string"},
                "name": {"bsonType": "string"},
                "status": {"bsonType": "string"},
                # Additional fields used by the code
                "priority": {"bsonType": "string"},
                "team_size": {"bsonType": "int"},
                "technology_stack": {"bsonType": "array", "items": {"bsonType": "string"}},
                "estimated_duration": {"bsonType": "string"},
                "tags": {"bsonType": "array", "items": {"bsonType": "string"}},
                "updated_at": {"bsonType": "date"},
                # Keep metadata for backward compatibility
                "metadata": {
                    "bsonType": "object",
                    "properties": {
                        "estimated_duration": {"bsonType": "string"},
                        "team_size": {"bsonType": "int"},
                        "technology_stack": {"bsonType": "array", "items": {"bsonType": "string"}}
                    }
                }
            }
        }
    },
    
    "user_stories": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["_id", "created_at", "created_by", "description", "project_id", "status", "title"],
            "properties": {
                "_id": {"bsonType": "string"},
                "created_at": {"bsonType": "date"},
                "created_by": {"bsonType": "string"},
                "description": {"bsonType": "string"},
                "project_id": {"bsonType": "string"},
                "status": {"bsonType": "string"},
                "title": {"bsonType": "string"},
                # Additional fields used by the code
                "priority": {"bsonType": "string"},
                "sprint": {"bsonType": "string"},
                "release": {"bsonType": "string"},
                "cleaned": {"bsonType": "bool"},
                "updated_at": {"bsonType": "date"},
                "acceptance_criteria": {"bsonType": "array", "items": {"bsonType": "string"}},
                "story_points": {"bsonType": "int"},
                "tags": {"bsonType": "array", "items": {"bsonType": "string"}}
            }
        }
    },
    
    "users": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["_id", "uid", "email", "displayName", "role", "status", "createdAt"],
            "properties": {
                "_id": {"bsonType": "string"},
                "uid": {"bsonType": "string"},
                "email": {"bsonType": "string"},
                "displayName": {"bsonType": "string"},
                "role": {"bsonType": "string"},
                "status": {"bsonType": "string"},
                "createdAt": {"bsonType": "date"},
                "approvedAt": {"bsonType": ["date", "null"]},
                "approvedBy": {"bsonType": ["string", "null"]},
                "updatedAt": {"bsonType": "date"}
            }
        }
    },
    
    "requests": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["_id", "created_at", "status", "type"],
            "properties": {
                "_id": {"bsonType": "string"},
                "created_at": {"bsonType": "date"},
                "status": {"bsonType": "string"},
                "type": {"bsonType": "string"},
                "created_by": {"bsonType": "string"},
                "updated_at": {"bsonType": "date"},
                "processed_by": {"bsonType": "string"},
                "processed_at": {"bsonType": "date"},
                "data": {"bsonType": "object"}
            }
        }
    },
    
    "settings": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["tenant_id", "created_at"],
            "properties": {
                "tenant_id": {"bsonType": "string"},
                "created_at": {"bsonType": "date"},
                "updated_at": {"bsonType": "date"},
                "created_by": {"bsonType": "string"},
                "updated_by": {"bsonType": "string"},
                "ai_settings": {"bsonType": "object"},
                "integration_settings": {"bsonType": "object"},
                "notification_settings": {"bsonType": "object"}
            }
        }
    },
    
    "sprint_mappings": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["_id", "project_id", "sprint_name"],
            "properties": {
                "_id": {"bsonType": "string"},
                "project_id": {"bsonType": "string"},
                "sprint_name": {"bsonType": "string"},
                "release": {"bsonType": "string"},
                "start_date": {"bsonType": "date"},
                "end_date": {"bsonType": "date"},
                "status": {"bsonType": "string"},
                "created_at": {"bsonType": "date"},
                "updated_at": {"bsonType": "date"}
            }
        }
    },
    
    "integrations": {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["_id", "created_at", "created_by", "name", "status", "type"],
            "properties": {
                "_id": {"bsonType": "string"},
                "created_at": {"bsonType": "date"},
                "created_by": {"bsonType": "string"},
                "name": {"bsonType": "string"},
                "status": {"bsonType": "string"},
                "type": {"bsonType": "string"},
                "updated_at": {"bsonType": "date"},
                "config": {"bsonType": "object"},
                "credentials": {"bsonType": "object"},
                "last_sync": {"bsonType": "date"}
            }
        }
    }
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

async def update_collection_schema(db, collection_name, schema):
    """Update the JSON schema validation for a collection."""
    try:
        # Try to modify the existing collection
        await db.command({
            "collMod": collection_name,
            "validator": schema
        })
        logger.info(f"✅ Updated schema for {collection_name}")
        return True
    except OperationFailure as e:
        if "doesn't exist" in str(e):
            # Collection doesn't exist, create it with schema
            try:
                await db.create_collection(collection_name, validator=schema)
                logger.info(f"✅ Created {collection_name} with schema")
                return True
            except Exception as create_error:
                logger.error(f"❌ Failed to create {collection_name}: {create_error}")
                return False
        else:
            logger.error(f"❌ Failed to update {collection_name} schema: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ Unexpected error updating {collection_name}: {e}")
        return False

async def update_schemas_for_database(client, db_name):
    """Update schemas for all collections in a database."""
    logger.info(f"🔄 Updating schemas for database: {db_name}")
    db = client[db_name]
    
    success_count = 0
    total_count = len(COLLECTION_SCHEMAS)
    
    for collection_name, schema in COLLECTION_SCHEMAS.items():
        success = await update_collection_schema(db, collection_name, schema)
        if success:
            success_count += 1
    
    logger.info(f"📊 Database {db_name}: {success_count}/{total_count} schemas updated successfully")
    return success_count == total_count

async def main():
    """Main function to update all schemas."""
    logger.info("🚀 Starting MongoDB schema update process...")
    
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
        
        # Update schemas for each tenant database
        successful_dbs = 0
        for db_name in tenant_dbs:
            success = await update_schemas_for_database(client, db_name)
            if success:
                successful_dbs += 1
        
        # Summary
        logger.info("=" * 60)
        logger.info("📊 SCHEMA UPDATE SUMMARY")
        logger.info("=" * 60)
        logger.info(f"✅ Successfully updated: {successful_dbs}/{len(tenant_dbs)} databases")
        logger.info(f"📝 Collections per database: {len(COLLECTION_SCHEMAS)}")
        
        if successful_dbs == len(tenant_dbs):
            logger.info("🎉 All schemas updated successfully!")
        else:
            logger.warning(f"⚠️ {len(tenant_dbs) - successful_dbs} databases had issues")
        
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
    finally:
        client.close()
        logger.info("🔌 Disconnected from MongoDB")

if __name__ == "__main__":
    asyncio.run(main())
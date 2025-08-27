#!/usr/bin/env python3
"""
Validate MongoDB schemas and data integrity.

This script validates that all schemas are correctly applied and data
matches the expected structure.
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

# Expected collections in tenant databases
EXPECTED_COLLECTIONS = [
    "generated_testcases",
    "projects", 
    "raw_user_stories",
    "users",
    "requests",
    "settings",
    "sprint_mappings",
    "integrations",
    "epics",
    "tasks",
    "bugs",
    "improvements",
    "features",
    "other_issues",
    "raw_all_issues"
]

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

async def validate_collection_schema(db, collection_name):
    """Validate that a collection has the correct schema."""
    try:
        # Get collection info including validator
        collections_info = await db.list_collections(filter={"name": collection_name}).to_list(length=None)
        
        if not collections_info:
            logger.warning(f"  ⚠️ Collection {collection_name} does not exist")
            return False
        
        collection_info = collections_info[0]
        validator = collection_info.get("options", {}).get("validator")
        
        if not validator:
            logger.warning(f"  ⚠️ Collection {collection_name} has no schema validation")
            return False
        
        # Check if it has $jsonSchema
        if "$jsonSchema" not in validator:
            logger.warning(f"  ⚠️ Collection {collection_name} does not use $jsonSchema validation")
            return False
        
        schema = validator["$jsonSchema"]
        required_fields = schema.get("required", [])
        properties = schema.get("properties", {})
        
        logger.info(f"  ✅ {collection_name}: Schema valid ({len(required_fields)} required fields, {len(properties)} total properties)")
        return True
        
    except Exception as e:
        logger.error(f"  ❌ Error validating {collection_name} schema: {e}")
        return False

async def validate_collection_indexes(db, collection_name):
    """Validate that a collection has the expected indexes."""
    try:
        collection = db[collection_name]
        indexes = await collection.list_indexes().to_list(length=None)
        
        # Filter out the default _id index
        custom_indexes = [idx for idx in indexes if idx["name"] != "_id_"]
        
        if len(custom_indexes) == 0:
            logger.warning(f"  ⚠️ {collection_name}: No custom indexes found")
            return False
        
        logger.info(f"  ✅ {collection_name}: {len(custom_indexes)} custom indexes found")
        return True
        
    except Exception as e:
        logger.error(f"  ❌ Error validating {collection_name} indexes: {e}")
        return False

async def validate_sample_data(db, collection_name):
    """Validate sample data structure in a collection."""
    try:
        collection = db[collection_name]
        
        # Get document count
        doc_count = await collection.count_documents({})
        
        if doc_count == 0:
            logger.info(f"  📊 {collection_name}: Empty collection (0 documents)")
            return True
        
        # Get a sample document
        sample_doc = await collection.find_one({})
        
        if not sample_doc:
            logger.warning(f"  ⚠️ {collection_name}: Could not retrieve sample document")
            return False
        
        # Check for common required fields
        required_checks = {
            "generated_testcases": ["_id", "title", "description", "project_id", "user_story_id", "status", "approved"],
            "projects": ["_id", "name", "description", "status", "created_at"],
            "user_stories": ["_id", "title", "description", "project_id", "status"],
            "users": ["_id", "uid", "email", "displayName", "role", "status"],
            "requests": ["_id", "status", "type", "created_at"],
            "settings": ["tenant_id", "created_at"],
            "sprint_mappings": ["_id", "project_id", "sprint_name"],
            "integrations": ["_id", "name", "type", "status"]
        }
        
        expected_fields = required_checks.get(collection_name, ["_id"])
        missing_fields = [field for field in expected_fields if field not in sample_doc]
        
        if missing_fields:
            logger.warning(f"  ⚠️ {collection_name}: Sample document missing fields: {missing_fields}")
            return False
        
        logger.info(f"  ✅ {collection_name}: Sample data valid ({doc_count} documents)")
        return True
        
    except Exception as e:
        logger.error(f"  ❌ Error validating {collection_name} data: {e}")
        return False

async def validate_database(client, db_name):
    """Validate all aspects of a database."""
    logger.info(f"🔍 Validating database: {db_name}")
    db = client[db_name]
    
    # Get existing collections
    existing_collections = await db.list_collection_names()
    
    schema_results = []
    index_results = []
    data_results = []
    
    # Validate each expected collection
    for collection_name in EXPECTED_COLLECTIONS:
        if collection_name not in existing_collections:
            logger.warning(f"  ⚠️ Missing collection: {collection_name}")
            schema_results.append(False)
            index_results.append(False)
            data_results.append(False)
            continue
        
        # Validate schema
        schema_valid = await validate_collection_schema(db, collection_name)
        schema_results.append(schema_valid)
        
        # Validate indexes
        indexes_valid = await validate_collection_indexes(db, collection_name)
        index_results.append(indexes_valid)
        
        # Validate data
        data_valid = await validate_sample_data(db, collection_name)
        data_results.append(data_valid)
    
    # Calculate success rates
    schema_success = sum(schema_results)
    index_success = sum(index_results)
    data_success = sum(data_results)
    total_collections = len(EXPECTED_COLLECTIONS)
    
    logger.info(f"📊 Database {db_name} validation results:")
    logger.info(f"  📋 Schemas: {schema_success}/{total_collections} valid")
    logger.info(f"  🔍 Indexes: {index_success}/{total_collections} valid")
    logger.info(f"  📊 Data: {data_success}/{total_collections} valid")
    
    return {
        "db_name": db_name,
        "schemas": schema_success,
        "indexes": index_success,
        "data": data_success,
        "total": total_collections
    }

async def main():
    """Main function to validate all schemas."""
    logger.info("🔍 Starting MongoDB Schema Validation...")
    
    # Connect to MongoDB
    client = AsyncIOMotorClient(MONGODB_URI)
    
    try:
        # Test connection
        await client.admin.command('ping')
        logger.info("✅ Connected to MongoDB")
        
        # Validate master database
        logger.info("🏛️ Validating master database...")
        master_db = client[MASTER_DB_NAME]
        master_collections = await master_db.list_collection_names()
        
        if "tenants" not in master_collections:
            logger.error("❌ Master database missing 'tenants' collection")
            return
        
        tenant_count = await master_db.tenants.count_documents({})
        logger.info(f"✅ Master database valid ({tenant_count} tenants)")
        
        # Get all tenant databases
        tenant_dbs = await get_tenant_databases(client)
        logger.info(f"📋 Found {len(tenant_dbs)} tenant databases: {tenant_dbs}")
        
        if not tenant_dbs:
            logger.warning("⚠️ No tenant databases found")
            return
        
        # Validate each tenant database
        results = []
        for db_name in tenant_dbs:
            result = await validate_database(client, db_name)
            results.append(result)
        
        # Overall summary
        logger.info("\n" + "=" * 60)
        logger.info("📊 VALIDATION SUMMARY")
        logger.info("=" * 60)
        
        total_schemas = sum(r["schemas"] for r in results)
        total_indexes = sum(r["indexes"] for r in results)
        total_data = sum(r["data"] for r in results)
        max_possible = len(results) * len(EXPECTED_COLLECTIONS)
        
        logger.info(f"🏛️ Master Database: ✅ Valid")
        logger.info(f"🏢 Tenant Databases: {len(tenant_dbs)} found")
        logger.info(f"📋 Schema Validation: {total_schemas}/{max_possible} ({total_schemas/max_possible*100:.1f}%)")
        logger.info(f"🔍 Index Validation: {total_indexes}/{max_possible} ({total_indexes/max_possible*100:.1f}%)")
        logger.info(f"📊 Data Validation: {total_data}/{max_possible} ({total_data/max_possible*100:.1f}%)")
        
        # Detailed results
        logger.info("\n📋 Detailed Results:")
        for result in results:
            db_name = result["db_name"]
            schemas = result["schemas"]
            indexes = result["indexes"]
            data = result["data"]
            total = result["total"]
            
            logger.info(f"  {db_name}:")
            logger.info(f"    📋 Schemas: {schemas}/{total}")
            logger.info(f"    🔍 Indexes: {indexes}/{total}")
            logger.info(f"    📊 Data: {data}/{total}")
        
        # Final assessment
        if total_schemas == max_possible and total_indexes == max_possible:
            logger.info("\n🎉 ALL VALIDATIONS PASSED!")
            logger.info("✅ Your MongoDB setup is correctly configured")
        else:
            logger.warning("\n⚠️ Some validations failed")
            logger.warning("🛠️ Consider running the schema fix scripts")
        
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
    finally:
        client.close()
        logger.info("🔌 Disconnected from MongoDB")

if __name__ == "__main__":
    asyncio.run(main())
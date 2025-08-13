#!/usr/bin/env python3
"""
Database initialization script for Qualix multi-tenant setup.
This script creates the master database and sample tenant databases.
"""

import os
import sys
import asyncio
import logging
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel
from typing import Dict, List, Optional, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# MongoDB connection settings
MONGODB_URI = os.getenv("MONGODB_URI")
if not MONGODB_URI:
    # Fallback to component parts
    MONGODB_HOST = os.getenv("MONGODB_HOST", "localhost")
    MONGODB_PORT = int(os.getenv("MONGODB_PORT", "27017"))
    MONGODB_USERNAME = os.getenv("MONGODB_USERNAME")
    MONGODB_PASSWORD = os.getenv("MONGODB_PASSWORD")
    
    # Build connection string
    if MONGODB_USERNAME and MONGODB_PASSWORD:
        MONGODB_URI = f"mongodb://{MONGODB_USERNAME}:{MONGODB_PASSWORD}@{MONGODB_HOST}:{MONGODB_PORT}"
    else:
        MONGODB_URI = f"mongodb://{MONGODB_HOST}:{MONGODB_PORT}"

# Master database name
MASTER_DB_NAME = "qualix"

class TenantConfig(BaseModel):
    """Tenant configuration for initialization."""
    name: str
    slug: str
    db_name: str
    status: str = "active"
    created_at: str = datetime.utcnow().isoformat() + 'Z'
    updated_at: Optional[str] = None
    admin_email: Optional[str] = None
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    settings: Dict[str, Any] = {}

# Sample tenant configurations
SAMPLE_TENANTS = [
    TenantConfig(
        name="Tenant One",
        slug="tenant1",
        db_name="tenant1_qualix",
        admin_email="admin@tenant1.com",
    ),
    TenantConfig(
        name="Tenant Two",
        slug="tenant2",
        db_name="tenant2_qualix",
        admin_email="admin@tenant2.com",
    ),
    TenantConfig(
        name="Demo Tenant",
        slug="demo",
        db_name="demo_qualix",
        admin_email="demo@qualix.com",
    ),
]

async def initialize_master_db(client: AsyncIOMotorClient):
    """Initialize the master database with tenant collection."""
    logger.info(f"Initializing master database: {MASTER_DB_NAME}")
    
    # Get master database
    master_db = client[MASTER_DB_NAME]
    
    # Check if tenants collection exists and drop if requested
    if "--drop" in sys.argv:
        logger.info("Dropping existing tenants collection")
        await master_db.tenants.drop()
    
    # Create tenants collection with validation schema
    if "tenants" not in await master_db.list_collection_names():
        logger.info("Creating tenants collection")
        await master_db.create_collection("tenants")
        
        # Create index on slug for efficient tenant lookup
        await master_db.tenants.create_index("slug", unique=True)
        
        logger.info("Tenants collection created successfully")
    else:
        logger.info("Tenants collection already exists")
    
    # Insert sample tenant data
    for tenant_config in SAMPLE_TENANTS:
        existing_tenant = await master_db.tenants.find_one({"slug": tenant_config.slug})
        
        if existing_tenant:
            if "--update" in sys.argv:
                logger.info(f"Updating tenant: {tenant_config.name} ({tenant_config.slug})")
                await master_db.tenants.update_one(
                    {"slug": tenant_config.slug},
                    {"$set": tenant_config.dict()}
                )
            else:
                logger.info(f"Tenant already exists: {tenant_config.name} ({tenant_config.slug})")
        else:
            logger.info(f"Creating tenant: {tenant_config.name} ({tenant_config.slug})")
            await master_db.tenants.insert_one(tenant_config.dict())

async def initialize_tenant_dbs(client: AsyncIOMotorClient):
    """Initialize each tenant database with basic collections."""
    logger.info("Initializing tenant databases")
    
    # Get master database to read tenants
    master_db = client[MASTER_DB_NAME]
    
    # Get list of tenants
    tenants = await master_db.tenants.find({}).to_list(None)
    
    for tenant in tenants:
        db_name = tenant.get("db_name")
        if not db_name:
            logger.warning(f"Tenant {tenant.get('name')} has no db_name, skipping")
            continue
            
        logger.info(f"Initializing tenant database: {db_name}")
        tenant_db = client[db_name]
        
        # Initialize collections for tenant
        collections = [
            "projects", 
            "user_stories", 
            "generated_testcases", 
            "requests", 
            "sprint_mappings", 
            "users"
        ]
        
        for collection in collections:
            if collection not in await tenant_db.list_collection_names():
                logger.info(f"Creating collection: {collection} in {db_name}")
                await tenant_db.create_collection(collection)
            else:
                logger.info(f"Collection {collection} already exists in {db_name}")

async def main():
    """Main initialization function."""
    logger.info("Starting database initialization")
    
    try:
        # Connect to MongoDB
        client = AsyncIOMotorClient(MONGODB_URI)
        
        # Verify connection
        await client.admin.command("ping")
        logger.info("Connected to MongoDB")
        
        # Initialize master database
        await initialize_master_db(client)
        
        # Initialize tenant databases
        await initialize_tenant_dbs(client)
        
        logger.info("Database initialization completed successfully")
        
    except Exception as e:
        logger.error(f"Error during database initialization: {str(e)}")
        sys.exit(1)
    finally:
        # Close MongoDB connection
        client.close()
        logger.info("MongoDB connection closed")

if __name__ == "__main__":
    # Run the async main function
    asyncio.run(main())

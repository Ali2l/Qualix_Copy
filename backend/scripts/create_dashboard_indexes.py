#!/usr/bin/env python3
"""
Create MongoDB indexes for optimal dashboard performance.
Run this script to create compound indexes for user_stories and generated_testcases collections.
"""

import asyncio
import logging
from motor.motor_asyncio import AsyncIOMotorClient
from app.config.database import get_database_url
from app.config.settings import get_settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def create_dashboard_indexes():
    """Create optimized indexes for dashboard queries."""
    
    settings = get_settings()
    
    # Connect to MongoDB
    client = AsyncIOMotorClient(get_database_url())
    
    try:
        # Get list of tenant databases
        db_names = await client.list_database_names()
        tenant_dbs = [name for name in db_names if name.startswith('qualix_tenant_')]
        
        if not tenant_dbs:
            logger.warning("No tenant databases found. Creating indexes on default database.")
            tenant_dbs = ['qualix']  # fallback for development
        
        for db_name in tenant_dbs:
            logger.info(f"Creating dashboard indexes for database: {db_name}")
            db = client[db_name]
            
            # User Stories Collection Indexes
            logger.info("Creating user_stories indexes...")
            
            # Compound index for dashboard queries
            await db.user_stories.create_index([
                ("project_id", 1),
                ("release", 1), 
                ("cleaned", 1),
                ("status", 1)
            ], name="dashboard_user_stories_compound")
            
            # Individual indexes for filtering
            await db.user_stories.create_index("project_id", name="user_stories_project_id")
            await db.user_stories.create_index("release", name="user_stories_release")
            await db.user_stories.create_index("cleaned", name="user_stories_cleaned")
            await db.user_stories.create_index("status", name="user_stories_status")
            
            # Generated Test Cases Collection Indexes
            logger.info("Creating generated_testcases indexes...")
            
            # Compound index for dashboard queries
            await db.generated_testcases.create_index([
                ("project_id", 1),
                ("release", 1),
                ("status", 1),
                ("approved", 1),
                ("created_at", -1)  # Descending for time series
            ], name="dashboard_testcases_compound")
            
            # Individual indexes for filtering
            await db.generated_testcases.create_index("project_id", name="testcases_project_id")
            await db.generated_testcases.create_index("release", name="testcases_release")
            await db.generated_testcases.create_index("status", name="testcases_status")
            await db.generated_testcases.create_index("approved", name="testcases_approved")
            await db.generated_testcases.create_index("created_at", name="testcases_created_at")
            
            # Projects Collection Indexes
            logger.info("Creating projects indexes...")
            await db.projects.create_index("_id", name="projects_id")
            await db.projects.create_index("name", name="projects_name")
            
            # Sprint Mappings Collection Indexes
            logger.info("Creating sprint_mappings indexes...")
            await db.sprint_mappings.create_index([
                ("project_id", 1),
                ("release", 1)
            ], name="sprint_mappings_compound")
            
            logger.info(f"✅ Dashboard indexes created successfully for {db_name}")
            
    except Exception as e:
        logger.error(f"Error creating dashboard indexes: {e}")
        raise
    finally:
        client.close()

async def list_existing_indexes():
    """List existing indexes to verify creation."""
    
    client = AsyncIOMotorClient(get_database_url())
    
    try:
        db_names = await client.list_database_names()
        tenant_dbs = [name for name in db_names if name.startswith('qualix_tenant_')]
        
        if not tenant_dbs:
            tenant_dbs = ['qualix']  # fallback
            
        for db_name in tenant_dbs:
            logger.info(f"\n=== Indexes for {db_name} ===")
            db = client[db_name]
            
            # List indexes for each collection
            collections = ['user_stories', 'generated_testcases', 'projects', 'sprint_mappings']
            
            for collection_name in collections:
                collection = db[collection_name]
                indexes = await collection.list_indexes().to_list(length=None)
                
                logger.info(f"\n{collection_name} indexes:")
                for index in indexes:
                    logger.info(f"  - {index.get('name', 'unnamed')}: {index.get('key', {})}")
                    
    except Exception as e:
        logger.error(f"Error listing indexes: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    print("Creating MongoDB dashboard indexes...")
    asyncio.run(create_dashboard_indexes())
    
    print("\nListing created indexes...")
    asyncio.run(list_existing_indexes())
    
    print("\n✅ Dashboard index creation completed!")

#!/usr/bin/env python3
"""
Script to create MongoDB indexes for audit_logs collection.
This ensures optimal performance for audit log queries and filtering.
"""

import asyncio
import os
import sys
from pathlib import Path

# Add the app directory to Python path
app_dir = Path(__file__).parent.parent / "app"
sys.path.insert(0, str(app_dir))

from motor.motor_asyncio import AsyncIOMotorClient
from app.services.mongodb_activity_log_service import MongoDBActivityLogService
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def create_audit_indexes_for_tenant(tenant_slug: str, mongodb_uri: str):
    """
    Create audit log indexes for a specific tenant database.
    
    Args:
        tenant_slug: Tenant identifier for database naming
        mongodb_uri: MongoDB connection URI
    """
    try:
        # Connect to tenant-specific database
        client = AsyncIOMotorClient(mongodb_uri)
        db_name = f"qualix_tenant_{tenant_slug}"
        db = client[db_name]
        
        logger.info(f"Creating audit indexes for tenant: {tenant_slug} (database: {db_name})")
        
        # Initialize audit service to create indexes
        audit_service = MongoDBActivityLogService(db)
        await audit_service.create_indexes()
        
        logger.info(f"✅ Successfully created audit indexes for tenant: {tenant_slug}")
        
        # Close the connection
        client.close()
        
    except Exception as e:
        logger.error(f"❌ Failed to create audit indexes for tenant {tenant_slug}: {e}")
        raise


async def create_audit_indexes_for_all_tenants():
    """
    Create audit log indexes for all existing tenant databases.
    This connects to the master database to get the list of tenants.
    """
    try:
        # Get MongoDB URI from environment
        mongodb_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
        logger.info(f"Using MongoDB URI: {mongodb_uri}")
        
        # Connect to master database to get tenant list
        client = AsyncIOMotorClient(mongodb_uri)
        master_db = client["qualix_master"]
        
        # Get all tenants from master database
        tenants_collection = master_db["tenants"]
        tenants = await tenants_collection.find({"status": "active"}).to_list(None)
        
        if not tenants:
            logger.warning("No active tenants found in master database")
            return
        
        logger.info(f"Found {len(tenants)} active tenants")
        
        # Create indexes for each tenant
        for tenant in tenants:
            tenant_slug = tenant.get("slug")
            if tenant_slug:
                await create_audit_indexes_for_tenant(tenant_slug, mongodb_uri)
            else:
                logger.warning(f"Tenant missing slug: {tenant}")
        
        # Close master connection
        client.close()
        
        logger.info("✅ Completed creating audit indexes for all tenants")
        
    except Exception as e:
        logger.error(f"❌ Failed to create audit indexes: {e}")
        raise


async def create_audit_indexes_for_single_tenant(tenant_slug: str):
    """
    Create audit log indexes for a single tenant.
    
    Args:
        tenant_slug: Tenant identifier
    """
    try:
        mongodb_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
        await create_audit_indexes_for_tenant(tenant_slug, mongodb_uri)
        
    except Exception as e:
        logger.error(f"❌ Failed to create audit indexes for tenant {tenant_slug}: {e}")
        raise


async def main():
    """
    Main function to create audit log indexes.
    
    Usage:
        python create_audit_indexes.py                    # Create for all tenants
        python create_audit_indexes.py <tenant_slug>      # Create for specific tenant
    """
    try:
        if len(sys.argv) > 1:
            # Create indexes for specific tenant
            tenant_slug = sys.argv[1]
            logger.info(f"Creating audit indexes for tenant: {tenant_slug}")
            await create_audit_indexes_for_single_tenant(tenant_slug)
        else:
            # Create indexes for all tenants
            logger.info("Creating audit indexes for all tenants")
            await create_audit_indexes_for_all_tenants()
            
    except KeyboardInterrupt:
        logger.info("Operation cancelled by user")
    except Exception as e:
        logger.error(f"Script failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    # Check if we're in development mode
    dev_mode = os.getenv("DEVELOPMENT_MODE", "false").lower() == "true"
    
    if dev_mode:
        logger.info("Running in development mode")
        # In development, you might want to create indexes for a default tenant
        dev_tenant = os.getenv("DEV_DEFAULT_TENANT_SLUG", "dev-tenant")
        asyncio.run(create_audit_indexes_for_single_tenant(dev_tenant))
    else:
        asyncio.run(main())

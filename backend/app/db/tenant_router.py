"""
Tenant database router for Qualix platform.

This module manages tenant-specific database connections and provides
functionality to access both the master database and tenant-specific databases.
"""

import os
import logging
from typing import Dict, Optional
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from fastapi import Request
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class TenantDBRouter:
    """Router for multi-tenant database connections."""
    
    def __init__(self):
        """Initialize the tenant database router."""
        # Single shared client for all connections
        self.client: Optional[AsyncIOMotorClient] = None
        self._connection_string = self._build_connection_string()
        self._master_db_name = "qualix"  # Master database is always named "qualix"
    
    def _build_connection_string(self) -> str:
        """Build MongoDB connection string from environment variables."""
        # Use MONGODB_URI if provided (preferred method)
        uri = os.getenv("MONGODB_URI")
        if uri:
            return uri
        
        # Otherwise build from components
        host = os.getenv("MONGODB_HOST", "localhost")
        port = os.getenv("MONGODB_PORT", "27017")
        username = os.getenv("MONGODB_USERNAME")
        password = os.getenv("MONGODB_PASSWORD")
        
        if username and password:
            return f"mongodb://{username}:{password}@{host}:{port}"
        else:
            return f"mongodb://{host}:{port}"
    
    async def connect(self) -> None:
        """Establish connection to MongoDB."""
        try:
            self.client = AsyncIOMotorClient(self._connection_string)
            
            # Test the connection
            await self.client.admin.command('ping')
            logger.info(f"✅ Connected to MongoDB at {self._connection_string}")
            
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"❌ Failed to connect to MongoDB: {e}")
            raise
    
    async def disconnect(self) -> None:
        """Close MongoDB connection."""
        if self.client:
            self.client.close()
            logger.info("🔌 Disconnected from MongoDB")
    
    def get_master_db(self) -> AsyncIOMotorDatabase:
        """
        Get the master database instance.
        
        Returns:
            AsyncIOMotorDatabase: The master database instance.
            
        Raises:
            RuntimeError: If the database connection is not established.
        """
        if self.client is None:
            raise RuntimeError("Database not connected. Call connect() first.")
        
        return self.client[self._master_db_name]
    
    async def get_tenant_by_slug(self, slug: str) -> Optional[Dict]:
        """
        Get tenant information by slug from the master database.
        
        Args:
            slug (str): The tenant slug to look up.
            
        Returns:
            Optional[Dict]: Tenant information or None if not found.
        """
        if self.client is None:
            raise RuntimeError("Database not connected. Call connect() first.")
        
        master_db = self.get_master_db()
        tenant = await master_db.tenants.find_one({"slug": slug})
        
        return tenant
    
    def get_tenant_db(self, db_name: str) -> AsyncIOMotorDatabase:
        """
        Get a tenant-specific database instance.
        
        Args:
            db_name (str): The name of the tenant database.
            
        Returns:
            AsyncIOMotorDatabase: The tenant database instance.
            
        Raises:
            RuntimeError: If the database connection is not established.
        """
        if self.client is None:
            raise RuntimeError("Database not connected. Call connect() first.")
        
        return self.client[db_name]
    
    async def get_tenant_db_from_request(self, request: Request) -> AsyncIOMotorDatabase:
        """
        Get the tenant database from the request state.
        
        Args:
            request (Request): The FastAPI request object.
            
        Returns:
            AsyncIOMotorDatabase: The tenant database instance.
            
        Raises:
            RuntimeError: If tenant information is not available in the request state.
        """
        # Prefer DB handle already attached by middleware
        if hasattr(request.state, "db") and request.state.db is not None:
            return request.state.db

        if not hasattr(request.state, "tenant_info"):
            raise RuntimeError("Tenant information not available in request state.")
        
        tenant_info = request.state.tenant_info
        db_name = tenant_info.get("db_name")
        
        if not db_name:
            raise RuntimeError("Tenant database name not found in tenant info.")
        # Debug logging when deriving DB from tenant_info (no db handle attached)
        try:
            slug = tenant_info.get("slug")
            path = getattr(getattr(request, "url", None), "path", "?")
            logger.debug(
                f"tenant_router: deriving DB from tenant_info slug={slug} db={db_name} path={path}"
            )
        except Exception:
            # Avoid failing the request due to logging issues
            pass

        return self.get_tenant_db(db_name)

# Global tenant database router instance
tenant_router = TenantDBRouter()

async def get_master_db() -> AsyncIOMotorDatabase:
    """
    Dependency function to get master database instance.
    
    Returns:
        AsyncIOMotorDatabase: The master database instance.
    """
    return tenant_router.get_master_db()

async def get_tenant_db_from_request(request: Request) -> AsyncIOMotorDatabase:
    """
    Dependency function to get tenant database from request.
    
    Args:
        request (Request): The FastAPI request object.
        
    Returns:
        AsyncIOMotorDatabase: The tenant database instance.
    """
    return await tenant_router.get_tenant_db_from_request(request)

def get_tenant_id(request: Request) -> str:
    """
    Get tenant ID from request state.
    
    Args:
        request (Request): The FastAPI request object.
        
    Returns:
        str: The tenant ID.
        
    Raises:
        RuntimeError: If tenant information is not available.
    """
    if not hasattr(request.state, "tenant_info"):
        raise RuntimeError("Tenant information not available in request state.")
    
    tenant_info = request.state.tenant_info
    tenant_id = tenant_info.get("tenant_id")
    
    if not tenant_id:
        raise RuntimeError("Tenant ID not found in tenant info.")
    
    return tenant_id

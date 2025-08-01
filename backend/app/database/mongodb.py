"""
MongoDB connection and configuration for Qualix platform.

This module provides MongoDB connectivity while maintaining Firebase Auth
for user authentication and session management.
"""

import os
import logging
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class MongoDB:
    """MongoDB connection manager with async support."""
    
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.database: Optional[AsyncIOMotorDatabase] = None
        self.sync_client: Optional[MongoClient] = None
        self._connection_string = self._build_connection_string()
        self._database_name = os.getenv("MONGODB_DATABASE", "qualix")
    
    def _build_connection_string(self) -> str:
        """Build MongoDB connection string from environment variables."""
        host = os.getenv("MONGODB_HOST", "localhost")
        port = os.getenv("MONGODB_PORT", "27017")
        username = os.getenv("MONGODB_USERNAME")
        password = os.getenv("MONGODB_PASSWORD")
        
        if username and password:
            return f"mongodb://{username}:{password}@{host}:{port}"
        else:
            return f"mongodb://{host}:{port}"
    
    async def connect(self) -> None:
        """Establish async connection to MongoDB."""
        try:
            self.client = AsyncIOMotorClient(self._connection_string)
            self.database = self.client[self._database_name]
            
            # Test the connection
            await self.client.admin.command('ping')
            logger.info(f"✅ Connected to MongoDB at {self._connection_string}")
            
            # Create indexes for better performance
            await self._create_indexes()
            
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"❌ Failed to connect to MongoDB: {e}")
            raise
    
    def connect_sync(self) -> MongoClient:
        """Establish synchronous connection to MongoDB (for scripts)."""
        try:
            self.sync_client = MongoClient(self._connection_string)
            
            # Test the connection
            self.sync_client.admin.command('ping')
            logger.info(f"✅ Connected to MongoDB (sync) at {self._connection_string}")
            
            return self.sync_client
            
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"❌ Failed to connect to MongoDB (sync): {e}")
            raise
    
    async def disconnect(self) -> None:
        """Close MongoDB connection."""
        if self.client:
            self.client.close()
            logger.info("🔌 Disconnected from MongoDB")
    
    async def _create_indexes(self) -> None:
        """Create necessary indexes for optimal performance."""
        try:
            # Projects collection indexes
            await self.database.projects.create_index([("tenant_id", 1)])
            await self.database.projects.create_index([("tenant_id", 1), ("status", 1)])
            await self.database.projects.create_index([("created_at", -1)])
            
            # User stories collection indexes
            await self.database.user_stories.create_index([("tenant_id", 1)])
            await self.database.user_stories.create_index([("tenant_id", 1), ("project_id", 1)])
            await self.database.user_stories.create_index([("tenant_id", 1), ("status", 1)])
            await self.database.user_stories.create_index([("created_at", -1)])
            
            # Test cases collection indexes
            await self.database.generated_testcases.create_index([("tenant_id", 1)])
            await self.database.generated_testcases.create_index([("tenant_id", 1), ("user_story_id", 1)])
            await self.database.generated_testcases.create_index([("tenant_id", 1), ("project_id", 1)])
            await self.database.generated_testcases.create_index([("tenant_id", 1), ("status", 1)])
            await self.database.generated_testcases.create_index([("created_at", -1)])
            
            # Users collection indexes (linked to Firebase Auth)
            await self.database.users.create_index([("uid", 1)], unique=True)
            await self.database.users.create_index([("email", 1)])
            await self.database.users.create_index([("status", 1)])
            
            # Requests collection indexes
            await self.database.requests.create_index([("tenant_id", 1)])
            await self.database.requests.create_index([("status", 1)])
            await self.database.requests.create_index([("created_at", -1)])
            
            # Sprint mappings collection indexes
            await self.database.sprint_mappings.create_index([("tenant_id", 1)])
            await self.database.sprint_mappings.create_index([("tenant_id", 1), ("project_id", 1)])
            
            logger.info("✅ MongoDB indexes created successfully")
            
        except Exception as e:
            logger.warning(f"⚠️ Failed to create some indexes: {e}")
    
    def get_database(self) -> AsyncIOMotorDatabase:
        """Get the database instance."""
        if self.database is None:
            raise RuntimeError("Database not connected. Call connect() first.")
        return self.database
    
    def get_sync_database(self):
        """Get synchronous database instance."""
        if self.sync_client is None:
            raise RuntimeError("Sync client not connected. Call connect_sync() first.")
        return self.sync_client[self._database_name]

# Global MongoDB instance
mongodb = MongoDB()

async def get_database() -> AsyncIOMotorDatabase:
    """Dependency function to get database instance."""
    return mongodb.get_database()

def get_sync_database():
    """Get synchronous database for scripts."""
    return mongodb.get_sync_database()
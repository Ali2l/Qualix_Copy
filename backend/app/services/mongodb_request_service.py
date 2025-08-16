"""Request management service using MongoDB."""

from typing import Dict, Any, List, Optional
from datetime import datetime
from fastapi import HTTPException, status, Request
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.db.tenant_router import tenant_router
import logging

logger = logging.getLogger(__name__)

class MongoDBRequestService:
    """Service for request management operations using MongoDB."""
    
    def __init__(self):
        """Initialize the request service."""
        self._db: Optional[AsyncIOMotorDatabase] = None
        self.collection_name = "requests"
    
    async def _get_db_from_request(self, request: Request) -> AsyncIOMotorDatabase:
        """Get tenant database instance from request."""
        return await tenant_router.get_tenant_db_from_request(request)
    
    async def get_requests(
        self,
        request: Request,
        limit: int = 100,
        status_filter: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get requests for a tenant with optional filtering.
        
        Args:
            request: FastAPI request carrying tenant context
            limit: Maximum number of requests to return
            status_filter: Optional status filter
            
        Returns:
            List of request data
        """
        try:
            db = await self._get_db_from_request(request)
            
            # Build query filter (tenant isolation via per-DB)
            query_filter = {}
            if status_filter:
                query_filter["status"] = status_filter
            
            # Execute query with limit
            cursor = db[self.collection_name].find(query_filter).limit(limit).sort("created_at", -1)
            requests = await cursor.to_list(length=limit)
            
            # Convert MongoDB _id to id for compatibility
            for doc in requests:
                doc["id"] = str(doc.pop("_id", ""))
            
            return requests
            
        except Exception as e:
            logger.error(f"Failed to get requests: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get requests: {str(e)}"
            )
    
    async def get_request_counts(self, request: Request) -> Dict[str, int]:
        """
        Get request counts by status for a tenant.
        
        Args:
            request: FastAPI request carrying tenant context
            
        Returns:
            Dictionary with counts by status
        """
        try:
            db = await self._get_db_from_request(request)
            
            # Aggregation pipeline to count by status
            pipeline = [
                {
                    "$group": {
                        "_id": "$status",
                        "count": {"$sum": 1}
                    }
                }
            ]
            
            cursor = db[self.collection_name].aggregate(pipeline)
            results = await cursor.to_list(length=None)
            
            # Convert to dictionary
            counts = {"pending": 0, "approved": 0, "rejected": 0}
            for result in results:
                status = result["_id"]
                count = result["count"]
                if status in counts:
                    counts[status] = count
            
            # Add total count
            counts["total"] = sum(counts.values())
            
            return counts
            
        except Exception as e:
            logger.error(f"Failed to get request counts: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get request counts: {str(e)}"
            )
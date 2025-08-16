"""Test case service using MongoDB."""

from typing import Dict, Any, List, Optional
from datetime import datetime
from fastapi import HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.db.tenant_router import tenant_router
import logging

logger = logging.getLogger(__name__)

class MongoDBTestCaseService:
    """Service for test case operations using MongoDB (DB-per-tenant via request.state.db)."""
    
    def __init__(self):
        """Initialize the test case service."""
        self._db: Optional[AsyncIOMotorDatabase] = None
        self.collection_name = "generated_testcases"
    
    async def _get_db_from_request(self, request: Request) -> AsyncIOMotorDatabase:
        """Get tenant database instance from request."""
        return await tenant_router.get_tenant_db_from_request(request)
    
    async def get_test_cases(
        self,
        request: Request,
        user_story_id: Optional[str] = None,
        project_id: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get test cases with optional filtering.
        
        Args:
            request: Request object (tenant DB via request.state.db; no tenant_id needed)
            user_story_id: Optional user story ID filter
            project_id: Optional project ID filter
            status: Optional status filter
            limit: Maximum number of test cases to return
            
        Returns:
            List of test case data
        """
        try:
            db = await self._get_db_from_request(request)
            
            # Build query filter - no tenant_id needed with DB-per-tenant
            query_filter = {}
            
            if user_story_id:
                query_filter["user_story_id"] = user_story_id
            
            if project_id:
                query_filter["project_id"] = project_id
            
            if status:
                query_filter["status"] = status
            
            # Execute query with limit
            cursor = db[self.collection_name].find(query_filter).limit(limit).sort("created_at", -1)
            test_cases = await cursor.to_list(length=limit)
            
            # Convert MongoDB _id to id for compatibility
            for test_case in test_cases:
                test_case["id"] = str(test_case.pop("_id", ""))
            
            return test_cases
            
        except Exception as e:
            logger.error(f"Failed to get test cases: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get test cases: {str(e)}"
            )
    
    async def create_test_case(
        self,
        request: Request,
        test_case_data: Dict[str, Any],
        created_by: str
    ) -> Dict[str, Any]:
        """
        Create a new test case.
        
        Args:
            request: Request object
            test_case_data: Test case data
            created_by: User ID who created the test case
            
        Returns:
            Created test case data
        """
        try:
            db = await self._get_db_from_request(request)
            
            # Add metadata
            now = datetime.utcnow().isoformat() + 'Z'
            test_case_data.update({
                "created_by": created_by,
                "created_at": now,
                "updated_at": now,
                "status": test_case_data.get("status", "valid"),
                "approved": test_case_data.get("approved", False)
            })
            
            # Insert test case
            result = await db[self.collection_name].insert_one(test_case_data)
            
            # Return created test case with ID
            test_case_data["id"] = str(result.inserted_id)
            test_case_data.pop("_id", None)
            
            return test_case_data
            
        except Exception as e:
            logger.error(f"Failed to create test case: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create test case: {str(e)}"
            )
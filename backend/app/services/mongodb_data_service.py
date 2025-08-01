"""MongoDB data service for basic data operations."""

from typing import List, Dict, Any, Optional
from fastapi import HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from ..database.mongodb import get_database
import logging

logger = logging.getLogger(__name__)

class MongoDBDataService:
    """Service for basic data operations using MongoDB."""
    
    def __init__(self):
        """Initialize the service."""
        self._db: Optional[AsyncIOMotorDatabase] = None
    
    async def _get_db(self) -> AsyncIOMotorDatabase:
        """Get database instance."""
        if self._db is None:
            self._db = await get_database()
        return self._db
    
    async def get_projects(self, tenant_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get projects for a tenant."""
        try:
            db = await self._get_db()
            
            # Build query filter
            query_filter = {"tenant_id": tenant_id}
            
            # Execute query with limit
            cursor = db.projects.find(query_filter).limit(limit).sort("created_at", -1)
            projects = await cursor.to_list(length=limit)
            
            # Convert MongoDB _id to id for compatibility
            for project in projects:
                project["id"] = str(project.pop("_id", ""))
            
            return projects
            
        except Exception as e:
            logger.error(f"Failed to get projects: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get projects: {str(e)}"
            )
    
    async def get_user_stories(
        self, 
        tenant_id: str, 
        project_id: Optional[str] = None, 
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get user stories for a tenant."""
        try:
            db = await self._get_db()
            
            # Build query filter
            query_filter = {"tenant_id": tenant_id}
            if project_id:
                query_filter["project_id"] = project_id
            
            # Execute query with limit
            cursor = db.user_stories.find(query_filter).limit(limit).sort("created_at", -1)
            stories = await cursor.to_list(length=limit)
            
            # Convert MongoDB _id to id for compatibility
            for story in stories:
                story["id"] = str(story.pop("_id", ""))
            
            return stories
            
        except Exception as e:
            logger.error(f"Failed to get user stories: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get user stories: {str(e)}"
            )
    
    async def get_requests(self, tenant_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get requests for a tenant."""
        try:
            db = await self._get_db()
            
            # Build query filter
            query_filter = {"tenant_id": tenant_id}
            
            # Execute query with limit
            cursor = db.requests.find(query_filter).limit(limit).sort("created_at", -1)
            requests = await cursor.to_list(length=limit)
            
            # Convert MongoDB _id to id for compatibility
            for request in requests:
                request["id"] = str(request.pop("_id", ""))
            
            return requests
            
        except Exception as e:
            logger.error(f"Failed to get requests: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get requests: {str(e)}"
            )
    
    async def get_dashboard_stats(self, tenant_id: str) -> Dict[str, Any]:
        """Get dashboard statistics."""
        try:
            db = await self._get_db()
            
            # Build query filter
            query_filter = {"tenant_id": tenant_id}
            
            # Get counts for different collections
            projects_count = await db.projects.count_documents(query_filter)
            stories_count = await db.user_stories.count_documents(query_filter)
            testcases_count = await db.generated_testcases.count_documents(query_filter)
            sprints_count = await db.sprint_mappings.count_documents(query_filter)
            
            # Get cleaned stories count
            cleaned_filter = {**query_filter, "cleaned": True}
            cleaned_count = await db.user_stories.count_documents(cleaned_filter)
            
            # Get valid test cases count
            valid_filter = {**query_filter, "status": "valid"}
            valid_count = await db.generated_testcases.count_documents(valid_filter)
            
            # Get approved test cases count
            approved_filter = {**query_filter, "approved": True}
            approved_count = await db.generated_testcases.count_documents(approved_filter)
            
            # Calculate approval rate
            approval_rate = 0.0
            if testcases_count > 0:
                approval_rate = (approved_count / testcases_count) * 100
            
            return {
                "totalProjects": projects_count,
                "rawUserStories": stories_count,
                "cleanedUserStories": cleaned_count,
                "generatedTestCases": testcases_count,
                "validTestCases": valid_count,
                "invalidTestCases": testcases_count - valid_count,
                "sprintMappings": sprints_count,
                "approvalRate": round(approval_rate, 2)
            }
            
        except Exception as e:
            logger.error(f"Failed to get dashboard stats: {e}")
            # Return default values if there's an error
            return {
                "totalProjects": 0,
                "rawUserStories": 0,
                "cleanedUserStories": 0,
                "generatedTestCases": 0,
                "validTestCases": 0,
                "invalidTestCases": 0,
                "sprintMappings": 0,
                "approvalRate": 0.0
            }
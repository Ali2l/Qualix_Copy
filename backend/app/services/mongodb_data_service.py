"""MongoDB data service for basic data operations."""

from typing import List, Dict, Any, Optional
from fastapi import HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorDatabase
import logging
from app.db.tenant_router import tenant_router

logger = logging.getLogger(__name__)

class MongoDBDataService:
    """Service for basic data operations using MongoDB."""
    
    def __init__(self):
        """Initialize the service."""
        pass
    
    async def _get_db_from_request(self, request: Request) -> AsyncIOMotorDatabase:
        """Get tenant database instance from request."""
        # Use centralized tenant router for consistent behavior and better error messages
        return await tenant_router.get_tenant_db_from_request(request)
    
    async def get_projects(self, request: Request, limit: int = 50) -> List[Dict[str, Any]]:
        """Get projects for the current tenant."""
        try:
            db = await self._get_db_from_request(request)
            tenant_slug = getattr(getattr(request.state, "tenant_info", {}), "get", lambda *_: None)("slug") if hasattr(request.state, "tenant_info") else None
            logger.info(f"[Projects] tenant={tenant_slug} db={getattr(db, 'name', '?')} limit={limit}")
            
            # No need for tenant_id filter as we're using the tenant-specific database
            query_filter = {}
            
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
        request: Request,
        project_id: Optional[str] = None,
        status: Optional[str] = None,
        sprint: Optional[str] = None,
        release: Optional[str] = None,
        search: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get user stories for the current tenant with optional filters."""
        try:
            db = await self._get_db_from_request(request)
            tenant_slug = getattr(getattr(request.state, "tenant_info", {}), "get", lambda *_: None)("slug") if hasattr(request.state, "tenant_info") else None
            logger.info(
                f"[UserStories] tenant={tenant_slug} db={getattr(db, 'name', '?')} project_id={project_id} status={status} sprint={sprint} release={release} limit={limit}"
            )
            
            # Build query filter (no tenant_id needed with DB-per-tenant)
            query_filter = {}
            
            # Add filters if provided
            if project_id:
                query_filter["project_id"] = project_id
                
            if status:
                query_filter["status"] = status
                
            if sprint:
                query_filter["sprint"] = sprint
                
            if release:
                query_filter["release"] = release
                
            # Add search filter if provided
            if search:
                # Use $or to search across multiple fields and formats
                query_filter["$or"] = [
                    # Exact match on ID field
                    {"id": search},
                    # Exact match on MongoDB _id field (if it's a string)
                    {"_id": search},
                    # Match on title field (contains the search term)
                    {"title": {"$regex": search, "$options": "i"}},
                    # Match in description (contains the search term)
                    {"description": {"$regex": search, "$options": "i"}}
                ]
                
                # Log the search criteria
                logger.info(f"Searching for user story with search term: {search}")
                logger.info(f"Using query filter with $or conditions: {query_filter['$or']}")

            
            # Log the query filter for debugging
            logger.info(f"User stories query filter: {query_filter}")
            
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
    
    async def get_requests(self, request: Request, limit: int = 50) -> List[Dict[str, Any]]:
        """Get requests for the current tenant."""
        try:
            db = await self._get_db_from_request(request)
            tenant_slug = getattr(getattr(request.state, "tenant_info", {}), "get", lambda *_: None)("slug") if hasattr(request.state, "tenant_info") else None
            logger.info(f"[Requests] tenant={tenant_slug} db={getattr(db, 'name', '?')} limit={limit}")
            
            # No need for tenant_id filter with DB-per-tenant
            query_filter = {}
            
            # Execute query with limit
            cursor = db.requests.find(query_filter).limit(limit).sort("created_at", -1)
            requests = await cursor.to_list(length=limit)
            
            # Convert MongoDB _id to id for compatibility
            for req in requests:
                req["id"] = str(req.pop("_id", ""))
            
            return requests
            
        except Exception as e:
            logger.error(f"Failed to get requests: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get requests: {str(e)}"
            )
    
    async def get_dashboard_stats(self, request: Request) -> Dict[str, Any]:
        """Get dashboard statistics for the current tenant."""
        try:
            db = await self._get_db_from_request(request)
            tenant_slug = getattr(getattr(request.state, "tenant_info", {}), "get", lambda *_: None)("slug") if hasattr(request.state, "tenant_info") else None
            logger.info(f"[DataStats] tenant={tenant_slug} db={getattr(db, 'name', '?')}")
            
            # No need for tenant_id filter with DB-per-tenant
            query_filter = {}
            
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
            logger.info(
                f"[DataStats] totals projects={projects_count} stories={stories_count} testcases={testcases_count} valid={valid_count} approved={approved_count} sprints={sprints_count}"
            )
            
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
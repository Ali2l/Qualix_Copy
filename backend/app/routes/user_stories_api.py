"""User Stories API routes."""

from typing import Optional, List
from fastapi import APIRouter, Depends, Request, Query
from ..services.mongodb_data_service import MongoDBDataService
from ..services.mongodb_dashboard_service import MongoDBDashboardService
from ..middleware.auth_middleware import get_current_user
from ..middleware.authorization import RoleHierarchy

router = APIRouter(prefix="/api/v1/user-stories", tags=["user-stories"])


@router.get("/")
async def list_user_stories(
    request: Request,
    project_id: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    sprint: Optional[str] = Query(None),
    release: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """List user stories with filtering and pagination."""
    try:
        user = get_current_user(request)
        service = MongoDBDataService()
        
        # Pass all filter parameters to the data service
        stories = await service.get_user_stories(
            request=request,
            project_id=project_id,
            status=status,
            sprint=sprint,
            release=release,
            search=search,
            limit=limit
        )
        
        return {
            "data": stories,
            "total": len(stories),
            "limit": limit,
            "offset": offset
        }
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error in list_user_stories: {e}")
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/{story_id}")
async def get_user_story(
    story_id: str,
    request: Request
):
    """Get a specific user story by ID (jira_key)."""
    user = get_current_user(request)
    service = MongoDBDataService()
    
    # Get all stories and find the specific one by jira_key
    stories = await service.get_user_stories(request=request)
    story = next((s for s in stories if s["id"] == story_id), None)
    
    if not story:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User story with jira_key '{story_id}' not found"
        )
    
    return story


@router.get("/project/{project_id}")
async def get_stories_by_project(
    project_id: str,
    request: Request
):
    """Get all user stories for a specific project."""
    user = get_current_user(request)
    service = MongoDBDataService()
    
    stories = await service.get_user_stories(
        request=request,
        project_id=project_id
    )
    
    return {
        "data": stories,
        "total": len(stories),
        "project_id": project_id
    }


@router.get("/projects/all")
async def get_all_projects_from_dev_tools(
    request: Request
):
    """Get all projects from all dev tool collections for generation dropdown."""
    user = get_current_user(request)
    dashboard_service = MongoDBDashboardService()
    
    projects = await dashboard_service.get_all_projects(request=request)
    
    return {
        "data": projects,
        "total": len(projects)
    }


@router.delete("/{story_id}")
async def delete_user_story(
    story_id: str,
    request: Request
):
    """Delete a user story (test cases are kept but orphaned)."""
    user = get_current_user(request)
    
    # Check if user has permission to delete
    role_hierarchy = RoleHierarchy()
    if not role_hierarchy.can_delete_user_story(user.get("role")):
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to delete user story"
        )
    
    # Get database connection
    service = MongoDBDataService()
    
    try:
        # Delete the user story from all collections
        db = await service._get_db_from_request(request)
        collections_to_search = ["raw_user_stories", "tasks", "bugs", "improvements", "features", "other_issues"]
        
        deleted = False
        for collection_name in collections_to_search:
            try:
                collection = db[collection_name]
                # Try to delete by jira_key
                result = await collection.delete_one({"jira_key": story_id})
                if result.deleted_count > 0:
                    deleted = True
                    break
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.debug(f"Error deleting from {collection_name}: {e}")
                continue
        
        if not deleted:
            from fastapi import HTTPException, status
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User story {story_id} not found"
            )
        
        return {
            "message": f"User story {story_id} deleted successfully",
            "deleted_id": story_id
        }
    except HTTPException:
        raise
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Failed to delete user story {story_id}: {e}")
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete user story: {str(e)}"
        )
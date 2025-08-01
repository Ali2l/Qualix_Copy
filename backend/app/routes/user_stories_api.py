"""User Stories API routes."""

from typing import Optional, List
from fastapi import APIRouter, Depends, Request, Query
from ..services.user_story_service import UserStoryService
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
    user = get_current_user(request)
    service = UserStoryService()
    
    stories = await service.list_user_stories(
        tenant_id=user["tenant_id"],
        project_id=project_id,
        status_filter=status,
        sprint_filter=sprint,
        release_filter=release,
        search_query=search,
        limit=limit,
        offset=offset
    )
    
    return {
        "data": stories,
        "total": len(stories),
        "limit": limit,
        "offset": offset
    }


@router.get("/{story_id}")
async def get_user_story(
    story_id: str,
    request: Request
):
    """Get a specific user story by ID."""
    user = get_current_user(request)
    service = UserStoryService()
    
    story = await service.get_user_story(story_id, user["tenant_id"])
    
    if not story:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User story not found"
        )
    
    return story


@router.get("/project/{project_id}")
async def get_stories_by_project(
    project_id: str,
    request: Request
):
    """Get all user stories for a specific project."""
    user = get_current_user(request)
    service = UserStoryService()
    
    stories = await service.get_stories_by_project(project_id, user["tenant_id"])
    
    return {
        "data": stories,
        "total": len(stories),
        "project_id": project_id
    }


@router.delete("/{story_id}")
async def delete_user_story(
    story_id: str,
    request: Request
):
    """Delete a user story and its associated test cases."""
    user = get_current_user(request)
    
    # Check if user has permission to delete
    role_hierarchy = RoleHierarchy()
    if not role_hierarchy.can_delete_user_story(user.get("role")):
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to delete user story"
        )
    
    service = UserStoryService()
    
    # Delete the user story (this should also delete associated test cases)
    success = await service.delete_user_story(story_id, user["tenant_id"])
    
    if not success:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User story not found"
        )
    
    return {
        "message": f"User story {story_id} deleted successfully",
        "deleted_id": story_id
    }
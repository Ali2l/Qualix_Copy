"""Dropdown Options API routes for sprints, versions, and other selection lists."""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Request, Query, HTTPException, status
from ..services.mongodb_data_service import MongoDBDataService
from ..middleware.auth_middleware import get_current_user
from ..db.tenant_router import get_tenant_db_from_request
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/options", tags=["dropdown-options"])


@router.get("/sprints")
async def get_sprint_options(
    request: Request,
    project_id: Optional[str] = Query(None, description="Filter sprints by project ID")
) -> List[Dict[str, Any]]:
    """Get sprint options for dropdown menus from the sprints collection."""
    try:
        user = get_current_user(request)
        db = await get_tenant_db_from_request(request)
        
        # Build query filter
        query_filter = {}
        if project_id:
            # Support both project_key and jira_project_id for filtering
            query_filter = {
                "$or": [
                    {"project_key": project_id},
                    {"jira_project_id": str(project_id)}
                ]
            }
        
        # Query sprints collection
        cursor = db.sprints.find(query_filter).sort("start_date", -1)
        sprints = await cursor.to_list(length=None)
        
        # Format for dropdown display
        sprint_options = []
        for sprint in sprints:
            option = {
                "value": sprint.get("name", ""),
                "label": sprint.get("name", ""),
                "id": sprint.get("jira_id", ""),
                "state": sprint.get("state", ""),
                "start_date": sprint.get("start_date"),
                "end_date": sprint.get("end_date"),
                "project_key": sprint.get("project_key", "")
            }
            if option["value"]:  # Only include sprints with names
                sprint_options.append(option)
        
        logger.info(f"Found {len(sprint_options)} sprint options for project_id={project_id}")
        return sprint_options
        
    except Exception as e:
        logger.error(f"Failed to get sprint options: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get sprint options: {str(e)}"
        )


@router.get("/versions")
async def get_version_options(
    request: Request,
    project_id: Optional[str] = Query(None, description="Filter versions by project ID")
) -> List[Dict[str, Any]]:
    """Get version/release options for dropdown menus from the versions collection."""
    try:
        user = get_current_user(request)
        db = await get_tenant_db_from_request(request)
        
        # Build query filter
        query_filter = {}
        if project_id:
            # Support both project_key and jira_project_id for filtering
            query_filter = {
                "$or": [
                    {"project_key": project_id},
                    {"jira_project_id": str(project_id)}
                ]
            }
        
        # Query versions collection
        cursor = db.versions.find(query_filter).sort("release_date", -1)
        versions = await cursor.to_list(length=None)
        
        # Format for dropdown display
        version_options = []
        for version in versions:
            option = {
                "value": version.get("name", ""),
                "label": version.get("name", ""),
                "id": version.get("jira_id", ""),
                "description": version.get("description", ""),
                "released": version.get("released", False),
                "release_date": version.get("release_date"),
                "project_key": version.get("project_key", "")
            }
            if option["value"]:  # Only include versions with names
                version_options.append(option)
        
        logger.info(f"Found {len(version_options)} version options for project_id={project_id}")
        return version_options
        
    except Exception as e:
        logger.error(f"Failed to get version options: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get version options: {str(e)}"
        )


@router.get("/statuses")
async def get_status_options(
    request: Request
) -> List[Dict[str, Any]]:
    """Get status options for dropdown menus from actual user story data."""
    try:
        user = get_current_user(request)
        service = MongoDBDataService()
        
        # Get all user stories to extract unique statuses
        stories = await service.get_user_stories(request=request, limit=1000)
        
        # Extract unique statuses
        unique_statuses = set()
        for story in stories:
            status_val = story.get("status")
            if status_val:
                unique_statuses.add(status_val)
        
        # Format for dropdown display
        status_options = [
            {
                "value": status_val,
                "label": status_val.title() if status_val else ""
            }
            for status_val in sorted(unique_statuses)
        ]
        
        logger.info(f"Found {len(status_options)} status options")
        return status_options
        
    except Exception as e:
        logger.error(f"Failed to get status options: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get status options: {str(e)}"
        )

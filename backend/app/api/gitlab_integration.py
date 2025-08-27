"""
GitLab Integration API endpoints for Qualix
"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, Request
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
import logging

from ..services.gitlab_service import GitLabService, GitLabConnectionError, GitLabAuthenticationError
from ..services.gitlab_sync_service import GitLabSyncService
from ..db.tenant_router import get_tenant_db_from_request, get_tenant_id, tenant_router

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/gitlab", tags=["GitLab Integration"])


class GitLabConfigRequest(BaseModel):
    """Request model for GitLab configuration"""
    base_url: str = Field(..., description="GitLab base URL (e.g., https://gitlab.com)")
    api_token: str = Field(..., description="GitLab API token")


class GitLabConfigResponse(BaseModel):
    """Response model for GitLab configuration"""
    success: bool
    message: str
    config: Optional[Dict[str, Any]] = None


class GitLabSyncResponse(BaseModel):
    """Response model for GitLab sync operations"""
    success: bool
    message: str
    results: Optional[Dict[str, Any]] = None


@router.post("/config/test", response_model=GitLabConfigResponse)
async def test_gitlab_connection(
    config: GitLabConfigRequest
):
    """
    Test GitLab connection with provided credentials.
    
    Args:
        config: GitLab configuration containing base_url and api_token
        
    Returns:
        GitLabConfigResponse: Success/failure status with user info if successful
    """
    logger.info("Testing GitLab connection")
    
    try:
        # Create GitLab service with provided credentials
        gitlab_service = GitLabService(
            base_url=config.base_url,
            api_token=config.api_token
        )
        
        # Test connection
        user_info = await gitlab_service.test_connection()
        
        return GitLabConfigResponse(
            success=True,
            message="GitLab connection successful",
            config={
                "user_email": user_info.get("email"),
                "user_name": user_info.get("name"),
                "username": user_info.get("username"),
                "user_id": user_info.get("id")
            }
        )
        
    except GitLabAuthenticationError:
        logger.warning("GitLab authentication failed")
        return GitLabConfigResponse(
            success=False,
            message="Invalid GitLab credentials. Please check your API token."
        )
    except GitLabConnectionError as e:
        logger.error(f"GitLab connection error: {e}")
        return GitLabConfigResponse(
            success=False,
            message=f"Connection failed: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error testing GitLab connection: {e}")
        return GitLabConfigResponse(
            success=False,
            message="An unexpected error occurred while testing the connection."
        )


@router.post("/config/save", response_model=GitLabConfigResponse)
async def save_gitlab_config(
    config: GitLabConfigRequest,
    request: Request
):
    """
    Save GitLab configuration after successful test
    """
    try:
        logger.info(f"Saving GitLab configuration for {config.base_url}")
        
        # Get tenant database using standardized approach
        db = await tenant_router.get_tenant_db_from_request(request)
        tenant_id = request.state.tenant_info["tenant_id"]
        db_name = db.name
        logger.info(f"SAVE: tenant_id={tenant_id} db={db_name}")
        
        # First test the connection
        gitlab_service = GitLabService(
            base_url=config.base_url,
            api_token=config.api_token
        )
        
        user_info = await gitlab_service.test_connection()
        
        # If connection successful, save configuration
        sync_service = GitLabSyncService(db)
        logger.info(f"SAVE: About to save GitLab config to database {db_name}")
        success = await sync_service.save_gitlab_config(
            base_url=config.base_url,
            api_token=config.api_token,
            enabled=True
        )
        
        if success:
            logger.info(f"SAVE: Successfully saved GitLab config to database {db_name}")
            return GitLabConfigResponse(
                success=True,
                message="GitLab configuration saved successfully",
                config={
                    "user_email": user_info.get("email"),
                    "user_name": user_info.get("name"),
                    "base_url": config.base_url
                }
            )
        else:
            logger.error(f"SAVE: Failed to save GitLab config to database {db_name}")
            return GitLabConfigResponse(
                success=False,
                message="Failed to save GitLab configuration"
            )
            
    except GitLabAuthenticationError:
        return GitLabConfigResponse(
            success=False,
            message="Invalid GitLab credentials. Configuration not saved."
        )
    except GitLabConnectionError as e:
        return GitLabConfigResponse(
            success=False,
            message=f"GitLab connection failed. Configuration not saved: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Error saving GitLab config: {e}")
        return GitLabConfigResponse(
            success=False,
            message="Failed to save GitLab configuration"
        )


@router.get("/config", response_model=GitLabConfigResponse)
async def get_gitlab_config(
    request: Request
):
    """
    Get current GitLab configuration for the tenant.
    
    Args:
        request: FastAPI request object
        
    Returns:
        GitLabConfigResponse: Current configuration status
    """
    logger.info("Getting GitLab configuration")
    
    # Get tenant database using standardized approach
    db = await tenant_router.get_tenant_db_from_request(request)
    tenant_id = request.state.tenant_info["tenant_id"]
    db_name = db.name
    logger.info(f"LOAD: tenant_id={tenant_id} db={db_name}")
    
    try:
        # Get tenant settings collection
        settings_collection = db["tenant_settings"]
        
        # Find GitLab configuration
        gitlab_config = await settings_collection.find_one({"type": "gitlab_integration"})
        
        if not gitlab_config:
            return GitLabConfigResponse(
                success=True,
                message="No GitLab configuration found",
                config={"enabled": False}
            )
        
        # Return config without sensitive data
        return GitLabConfigResponse(
            success=True,
            message="GitLab configuration retrieved",
            config={
                "enabled": gitlab_config.get("enabled", False),
                "base_url": gitlab_config.get("base_url"),
                "has_token": bool(gitlab_config.get("api_token"))
            }
        )
        
    except Exception as e:
        logger.error(f"Error getting GitLab config: {e}")
        return GitLabConfigResponse(
            success=False,
            message="Failed to retrieve GitLab configuration"
        )


@router.post("/sync/projects", response_model=GitLabSyncResponse)
async def sync_projects(
    background_tasks: BackgroundTasks,
    db=Depends(get_tenant_db_from_request)
):
    """
    Sync GitLab projects to database
    """
    try:
        sync_service = GitLabSyncService(db)
        config = await sync_service.get_gitlab_config()
        
        if not config:
            return GitLabSyncResponse(
                success=False,
                message="GitLab not configured. Please configure GitLab integration first."
            )
        
        # Create GitLab service with saved credentials
        gitlab_service = GitLabService(
            base_url=config["base_url"],
            api_token=config["api_token"]
        )
        
        # Sync projects
        logger.info("Starting GitLab projects sync")
        results = await sync_service.sync_projects(gitlab_service)
        
        return GitLabSyncResponse(
            success=True,
            message=f"Projects sync completed. New: {results['new_projects']}, Updated: {results['updated_projects']}",
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error syncing projects: {e}")
        return GitLabSyncResponse(
            success=False,
            message=f"Failed to sync projects: {str(e)}"
        )


@router.post("/sync/issues", response_model=GitLabSyncResponse)
async def sync_issues(
    background_tasks: BackgroundTasks,
    request: Request = None
):
    """
    Sync GitLab issues to database
    """
    try:
        db = await tenant_router.get_tenant_db_from_request(request)
        sync_service = GitLabSyncService(db)
        config = await sync_service.get_gitlab_config()
        
        if not config:
            return GitLabSyncResponse(
                success=False,
                message="GitLab not configured. Please configure GitLab integration first."
            )
        
        # Create GitLab service with saved credentials
        gitlab_service = GitLabService(
            base_url=config["base_url"],
            api_token=config["api_token"]
        )
        
        # Sync issues
        logger.info("Starting GitLab issues sync")
        results = await sync_service.sync_issues(gitlab_service)
        
        return GitLabSyncResponse(
            success=True,
            message=f"Issues sync completed. New: {results['new_issues']}, Updated: {results['updated_issues']}",
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error syncing issues: {e}")
        return GitLabSyncResponse(
            success=False,
            message=f"Failed to sync issues: {str(e)}"
        )


@router.post("/sync/merge-requests", response_model=GitLabSyncResponse)
async def sync_merge_requests(
    request: Request
):
    """
    Sync GitLab merge requests to database
    """
    try:
        db = await tenant_router.get_tenant_db_from_request(request)
        sync_service = GitLabSyncService(db)
        config = await sync_service.get_gitlab_config()
        
        if not config:
            return GitLabSyncResponse(
                success=False,
                message="GitLab not configured. Please configure GitLab integration first."
            )
        
        gitlab_service = GitLabService(
            base_url=config["base_url"],
            api_token=config["api_token"]
        )
        
        logger.info("Starting GitLab merge requests sync")
        results = await sync_service.sync_merge_requests(gitlab_service)
        
        return GitLabSyncResponse(
            success=True,
            message=f"Merge requests sync completed. New: {results['new_merge_requests']}, Updated: {results['updated_merge_requests']}",
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error syncing merge requests: {e}")
        return GitLabSyncResponse(
            success=False,
            message=f"Failed to sync merge requests: {str(e)}"
        )


@router.post("/sync/all", response_model=GitLabSyncResponse)
async def sync_all(
    background_tasks: BackgroundTasks,
    request: Request
):
    """
    Comprehensive GitLab sync using the 3-phase process: Projects → Issues → Merge Requests
    """
    try:
        # Get tenant database
        try:
            db = await tenant_router.get_tenant_db_from_request(request)
        except Exception as e:
            logger.warning(f"Could not get tenant database: {e}")
            return GitLabSyncResponse(
                success=False,
                message="Tenant context not available"
            )
            
        sync_service = GitLabSyncService(db)
        config = await sync_service.get_gitlab_config()
        
        if not config:
            return GitLabSyncResponse(
                success=False,
                message="GitLab not configured. Please configure GitLab integration first."
            )
        
        # Create GitLab service with saved credentials
        gitlab_service = GitLabService(
            base_url=config["base_url"],
            api_token=config["api_token"]
        )
        
        # Execute comprehensive sync
        logger.info("Starting comprehensive GitLab sync (all information)")
        results = await sync_service.sync_all_information(gitlab_service)
        
        # Determine success based on overall status
        success = results["overall_status"] in ["completed", "partial_success"]
        
        # Create summary message
        phases_completed = len(results["phases_completed"])
        total_phases = 3
        message = f"Comprehensive sync {results['overall_status']}: {phases_completed}/{total_phases} phases completed"
        
        return GitLabSyncResponse(
            success=success,
            message=message,
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error in comprehensive sync: {e}")
        return GitLabSyncResponse(
            success=False,
            message=f"Failed to complete comprehensive sync: {str(e)}"
        )


@router.delete("/config", response_model=GitLabConfigResponse)
async def disable_gitlab_integration(
    db=Depends(get_tenant_db_from_request)
):
    """
    Disable GitLab integration by removing configuration
    """
    try:
        sync_service = GitLabSyncService(db)
        
        # Set enabled to False instead of deleting
        success = await sync_service.save_gitlab_config(
            base_url="",
            api_token="",
            enabled=False
        )
        
        if success:
            return GitLabConfigResponse(
                success=True,
                message="GitLab integration disabled successfully"
            )
        else:
            return GitLabConfigResponse(
                success=False,
                message="Failed to disable GitLab integration"
            )
            
    except Exception as e:
        logger.error(f"Error disabling GitLab integration: {e}")
        return GitLabConfigResponse(
            success=False,
            message="Failed to disable GitLab integration"
        )

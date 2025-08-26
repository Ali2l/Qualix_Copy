"""
JIRA Integration API endpoints for Qualix
"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, Request
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
import logging

from ..services.jira_service import JIRAService, JIRAConnectionError, JIRAAuthenticationError
from ..services.jira_sync_service import JIRASyncService
from ..db.tenant_router import get_tenant_db_from_request, get_tenant_id, tenant_router

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/jira", tags=["JIRA Integration"])


class JIRAConfigRequest(BaseModel):
    """Request model for JIRA configuration"""
    base_url: str = Field(..., description="JIRA base URL (e.g., https://yourcompany.atlassian.net)")
    email: str = Field(..., description="User email for JIRA authentication")
    api_token: str = Field(..., description="JIRA API token")


class JIRAConfigResponse(BaseModel):
    """Response model for JIRA configuration"""
    success: bool
    message: str
    config: Optional[Dict[str, Any]] = None


class JIRASyncResponse(BaseModel):
    """Response model for JIRA sync operations"""
    success: bool
    message: str
    results: Optional[Dict[str, Any]] = None


@router.post("/config/test", response_model=JIRAConfigResponse)
async def test_jira_connection(
    config: JIRAConfigRequest
):
    """
    Test JIRA connection with provided credentials.
    
    Args:
        config: JIRA configuration containing base_url, email, and api_token
        
    Returns:
        JIRAConfigResponse: Success/failure status with user info if successful
    """
    logger.info("Testing JIRA connection")
    
    try:
        # Create JIRA service with provided credentials
        jira_service = JIRAService(
            base_url=config.base_url,
            email=config.email,
            api_token=config.api_token
        )
        
        # Test connection
        user_info = await jira_service.test_connection()
        
        return JIRAConfigResponse(
            success=True,
            message="JIRA connection successful",
            config={
                "user_email": user_info.get("emailAddress"),
                "user_name": user_info.get("displayName"),
                "account_id": user_info.get("accountId")
            }
        )
        
    except JIRAAuthenticationError:
        logger.warning("JIRA authentication failed")
        return JIRAConfigResponse(
            success=False,
            message="Invalid JIRA credentials. Please check your email and API token."
        )
    except JIRAConnectionError as e:
        logger.error(f"JIRA connection error: {e}")
        return JIRAConfigResponse(
            success=False,
            message=f"Connection failed: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error testing JIRA connection: {e}")
        return JIRAConfigResponse(
            success=False,
            message="An unexpected error occurred while testing the connection."
        )


@router.post("/config/save", response_model=JIRAConfigResponse)
async def save_jira_config(
    config: JIRAConfigRequest,
    request: Request
):
    """
    Save JIRA configuration after successful test
    """
    try:
        logger.info(f"Saving JIRA configuration for {config.email}")
        
        # Get tenant database using standardized approach
        db = await tenant_router.get_tenant_db_from_request(request)
        tenant_id = request.state.tenant_info["tenant_id"]
        db_name = db.name
        logger.info(f"SAVE: tenant_id={tenant_id} db={db_name}")
        
        # First test the connection
        jira_service = JIRAService(
            base_url=config.base_url,
            email=config.email,
            api_token=config.api_token
        )
        
        user_info = await jira_service.test_connection()
        
        # If connection successful, save configuration
        sync_service = JIRASyncService(db)
        logger.info(f"SAVE: About to save JIRA config to database {db_name}")
        success = await sync_service.save_jira_config(
            base_url=config.base_url,
            email=config.email,
            api_token=config.api_token,
            enabled=True
        )
        
        if success:
            logger.info(f"SAVE: Successfully saved JIRA config to database {db_name}")
            return JIRAConfigResponse(
                success=True,
                message="JIRA configuration saved successfully",
                config={
                    "user_email": user_info.get("emailAddress"),
                    "user_name": user_info.get("displayName"),
                    "base_url": config.base_url
                }
            )
        else:
            logger.error(f"SAVE: Failed to save JIRA config to database {db_name}")
            return JIRAConfigResponse(
                success=False,
                message="Failed to save JIRA configuration"
            )
            
    except JIRAAuthenticationError:
        return JIRAConfigResponse(
            success=False,
            message="Invalid JIRA credentials. Configuration not saved."
        )
    except JIRAConnectionError as e:
        return JIRAConfigResponse(
            success=False,
            message=f"JIRA connection failed. Configuration not saved: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Error saving JIRA config: {e}")
        return JIRAConfigResponse(
            success=False,
            message="Failed to save JIRA configuration"
        )


@router.get("/config", response_model=JIRAConfigResponse)
async def get_jira_config(
    request: Request
):
    """
    Get current JIRA configuration for the tenant.
    
    Args:
        request: FastAPI request object
        
    Returns:
        JIRAConfigResponse: Current configuration status
    """
    logger.info("Getting JIRA configuration")
    
    # Get tenant database using standardized approach
    db = await tenant_router.get_tenant_db_from_request(request)
    tenant_id = request.state.tenant_info["tenant_id"]
    db_name = db.name
    logger.info(f"LOAD: tenant_id={tenant_id} db={db_name}")
    
    try:
        # Get tenant settings collection
        settings_collection = db["tenant_settings"]
        
        # Find JIRA configuration
        jira_config = await settings_collection.find_one({"type": "jira_integration"})
        
        if not jira_config:
            return JIRAConfigResponse(
                success=True,
                message="No JIRA configuration found",
                config={"enabled": False}
            )
        
        # Return config without sensitive data
        return JIRAConfigResponse(
            success=True,
            message="JIRA configuration retrieved",
            config={
                "enabled": jira_config.get("enabled", False),
                "base_url": jira_config.get("base_url"),
                "email": jira_config.get("email"),
                "has_token": bool(jira_config.get("api_token"))
            }
        )
        
    except Exception as e:
        logger.error(f"Error getting JIRA config: {e}")
        return JIRAConfigResponse(
            success=False,
            message="Failed to retrieve JIRA configuration"
        )


@router.post("/sync/projects", response_model=JIRASyncResponse)
async def sync_projects(
    background_tasks: BackgroundTasks,
    db=Depends(get_tenant_db_from_request)
):
    """
    Sync JIRA projects to database
    """
    try:
        sync_service = JIRASyncService(db)
        config = await sync_service.get_jira_config()
        
        if not config:
            return JIRASyncResponse(
                success=False,
                message="JIRA not configured. Please configure JIRA integration first."
            )
        
        # Create JIRA service with saved credentials
        jira_service = JIRAService(
            base_url=config["base_url"],
            email=config["email"],
            api_token=config["api_token"]
        )
        
        # Sync projects
        logger.info("Starting JIRA projects sync")
        results = await sync_service.sync_projects(jira_service)
        
        return JIRASyncResponse(
            success=True,
            message=f"Projects sync completed. New: {results['new_projects']}, Updated: {results['updated_projects']}",
            results=results
        )
        
    except Exception as e:
        
        logger.error(f"Error syncing projects: {e}")
        return JIRASyncResponse(
            success=False,
            message=f"Failed to sync projects: {str(e)}"
        )


@router.post("/sync/issues", response_model=JIRASyncResponse)
async def sync_issues(
    background_tasks: BackgroundTasks,
    project_key: Optional[str] = None,
    db=Depends(get_tenant_db_from_request)
):
    """
    Sync JIRA issues to database
    
    Args:
        project_key: Optional project key to sync issues for specific project only
    """
    try:
        sync_service = JIRASyncService(db)
        config = await sync_service.get_jira_config()
        
        if not config:
            return JIRASyncResponse(
                success=False,
                message="JIRA not configured. Please configure JIRA integration first."
            )
        
        # Create JIRA service with saved credentials
        jira_service = JIRAService(
            base_url=config["base_url"],
            email=config["email"],
            api_token=config["api_token"]
        )
        
        # Sync issues (all or for specific project)
        if project_key:
            logger.info(f"Starting JIRA issues sync for project: {project_key}")
            results = await sync_service.sync_project_issues(jira_service, project_key)
            message = f"Issues sync for {project_key} completed"
        else:
            logger.info("Starting JIRA issues sync for all projects")
            results = await sync_service.sync_issues(jira_service)
            message = "Issues sync completed"
        
        return JIRASyncResponse(
            success=True,
            message=message,
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error syncing issues: {e}")
        return JIRASyncResponse(
            success=False,
            message=f"Failed to sync issues: {str(e)}"
        )


@router.post("/sync/all", response_model=JIRASyncResponse)
async def sync_all(
    background_tasks: BackgroundTasks,
    request: Request
):
    """
    Sync both projects and issues from JIRA
    """
    try:
        # Try to get tenant database
        try:
            db = await tenant_router.get_tenant_db_from_request(request)
        except Exception as e:
            logger.warning(f"Could not get tenant database: {e}")
            return JIRASyncResponse(
                success=False,
                message="Tenant context not available"
            )
            
        sync_service = JIRASyncService(db)
        config = await sync_service.get_jira_config()
        
        if not config:
            return JIRASyncResponse(
                success=False,
                message="JIRA not configured. Please configure JIRA integration first."
            )
        
        # Create JIRA service with saved credentials
        jira_service = JIRAService(
            base_url=config["base_url"],
            email=config["email"],
            api_token=config["api_token"]
        )
        
        # Sync projects first
        logger.info("Starting full JIRA sync (projects + issues)")
        projects_results = await sync_service.sync_projects(jira_service)
        
        # Then sync issues
        issues_results = await sync_service.sync_issues(jira_service)
        
        # Combine results
        combined_results = {
            "projects": projects_results,
            "issues": issues_results
        }
        
        total_new = (projects_results["new_projects"] + 
                    issues_results["epics"]["new"] + 
                    issues_results["tasks"]["new"] + 
                    issues_results["raw_all_issues"]["new"])
        
        total_updated = (projects_results["updated_projects"] + 
                        issues_results["epics"]["updated"] + 
                        issues_results["tasks"]["updated"] + 
                        issues_results["raw_all_issues"]["updated"])
        
        return JIRASyncResponse(
            success=True,
            message=f"Full sync completed. Total new: {total_new}, Total updated: {total_updated}",
            results=combined_results
        )
        
    except Exception as e:
        logger.error(f"Error in full sync: {e}")
        return JIRASyncResponse(
            success=False,
            message=f"Failed to complete full sync: {str(e)}"
        )


@router.delete("/config", response_model=JIRAConfigResponse)
async def disable_jira_integration(
    db=Depends(get_tenant_db_from_request)
):
    """
    Disable JIRA integration by removing configuration
    """
    try:
        sync_service = JIRASyncService(db)
        
        # Set enabled to False instead of deleting
        success = await sync_service.save_jira_config(
            base_url="",
            email="",
            api_token="",
            enabled=False
        )
        
        if success:
            return JIRAConfigResponse(
                success=True,
                message="JIRA integration disabled successfully"
            )
        else:
            return JIRAConfigResponse(
                success=False,
                message="Failed to disable JIRA integration"
            )
            
    except Exception as e:
        logger.error(f"Error disabling JIRA integration: {e}")
        return JIRAConfigResponse(
            success=False,
            message="Failed to disable JIRA integration"
        )

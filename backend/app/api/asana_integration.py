"""
Asana Integration API endpoints for Qualix
"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, Request
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
import logging

from ..services.asana_service import AsanaService, AsanaConnectionError, AsanaAuthenticationError
from ..services.asana_sync_service import AsanaSyncService
from ..db.tenant_router import get_tenant_db_from_request, get_tenant_id, tenant_router

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/asana", tags=["Asana Integration"])


class AsanaConfigRequest(BaseModel):
    """Request model for Asana configuration"""
    base_url: str = Field(..., description="Asana base URL (e.g., https://app.asana.com)")
    api_token: str = Field(..., description="Asana API token (Personal Access Token)")


class AsanaConfigResponse(BaseModel):
    """Response model for Asana configuration"""
    success: bool
    message: str
    config: Optional[Dict[str, Any]] = None


class AsanaSyncResponse(BaseModel):
    """Response model for Asana sync operations"""
    success: bool
    message: str
    results: Optional[Dict[str, Any]] = None


@router.post("/config/test", response_model=AsanaConfigResponse)
async def test_asana_connection(
    config: AsanaConfigRequest
):
    """
    Test Asana connection with provided credentials.
    
    Args:
        config: Asana configuration containing base_url and api_token
        
    Returns:
        AsanaConfigResponse: Success/failure status with user info if successful
    """
    logger.info("Testing Asana connection")
    
    try:
        # Create Asana service with provided credentials
        asana_service = AsanaService(
            base_url=config.base_url,
            api_token=config.api_token
        )
        
        # Test connection
        user_info = await asana_service.test_connection()
        
        return AsanaConfigResponse(
            success=True,
            message="Asana connection successful",
            config={
                "user_email": user_info.get("email"),
                "user_name": user_info.get("name"),
                "user_gid": user_info.get("gid"),
                "photo": user_info.get("photo")
            }
        )
        
    except AsanaAuthenticationError:
        logger.warning("Asana authentication failed")
        return AsanaConfigResponse(
            success=False,
            message="Invalid Asana credentials. Please check your API token."
        )
    except AsanaConnectionError as e:
        logger.error(f"Asana connection error: {e}")
        return AsanaConfigResponse(
            success=False,
            message=f"Connection failed: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error testing Asana connection: {e}")
        return AsanaConfigResponse(
            success=False,
            message="An unexpected error occurred while testing the connection."
        )


@router.post("/config/save", response_model=AsanaConfigResponse)
async def save_asana_config(
    config: AsanaConfigRequest,
    request: Request
):
    """
    Save Asana configuration after successful test
    """
    try:
        logger.info(f"Saving Asana configuration for {config.base_url}")
        
        # Get tenant database using standardized approach
        db = await tenant_router.get_tenant_db_from_request(request)
        tenant_id = request.state.tenant_info["tenant_id"]
        db_name = db.name
        logger.info(f"SAVE: tenant_id={tenant_id} db={db_name}")
        
        # First test the connection
        asana_service = AsanaService(
            base_url=config.base_url,
            api_token=config.api_token
        )
        
        user_info = await asana_service.test_connection()
        
        # If connection successful, save configuration
        sync_service = AsanaSyncService(db)
        logger.info(f"SAVE: About to save Asana config to database {db_name}")
        success = await sync_service.save_asana_config(
            base_url=config.base_url,
            api_token=config.api_token,
            enabled=True
        )
        
        if success:
            logger.info(f"SAVE: Successfully saved Asana config to database {db_name}")
            return AsanaConfigResponse(
                success=True,
                message="Asana configuration saved successfully",
                config={
                    "user_email": user_info.get("email"),
                    "user_name": user_info.get("name"),
                    "base_url": config.base_url
                }
            )
        else:
            logger.error(f"SAVE: Failed to save Asana config to database {db_name}")
            return AsanaConfigResponse(
                success=False,
                message="Failed to save Asana configuration"
            )
            
    except AsanaAuthenticationError:
        return AsanaConfigResponse(
            success=False,
            message="Invalid Asana credentials. Configuration not saved."
        )
    except AsanaConnectionError as e:
        return AsanaConfigResponse(
            success=False,
            message=f"Asana connection failed. Configuration not saved: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Error saving Asana config: {e}")
        return AsanaConfigResponse(
            success=False,
            message="Failed to save Asana configuration"
        )


@router.get("/config", response_model=AsanaConfigResponse)
async def get_asana_config(
    request: Request
):
    """
    Get current Asana configuration for the tenant.
    
    Args:
        request: FastAPI request object
        
    Returns:
        AsanaConfigResponse: Current configuration status
    """
    logger.info("Getting Asana configuration")
    
    # Get tenant database using standardized approach
    db = await tenant_router.get_tenant_db_from_request(request)
    tenant_id = request.state.tenant_info["tenant_id"]
    db_name = db.name
    logger.info(f"LOAD: tenant_id={tenant_id} db={db_name}")
    
    try:
        # Get tenant settings collection
        settings_collection = db["tenant_settings"]
        
        # Find Asana configuration
        asana_config = await settings_collection.find_one({"type": "asana_integration"})
        
        if not asana_config:
            return AsanaConfigResponse(
                success=True,
                message="No Asana configuration found",
                config={"enabled": False}
            )
        
        # Return config without sensitive data
        return AsanaConfigResponse(
            success=True,
            message="Asana configuration retrieved",
            config={
                "enabled": asana_config.get("enabled", False),
                "base_url": asana_config.get("base_url"),
                "has_token": bool(asana_config.get("api_token"))
            }
        )
        
    except Exception as e:
        logger.error(f"Error getting Asana config: {e}")
        return AsanaConfigResponse(
            success=False,
            message="Failed to retrieve Asana configuration"
        )


@router.post("/sync/workspaces", response_model=AsanaSyncResponse)
async def sync_workspaces(
    background_tasks: BackgroundTasks,
    db=Depends(get_tenant_db_from_request)
):
    """
    Sync Asana workspaces to database
    """
    try:
        sync_service = AsanaSyncService(db)
        config = await sync_service.get_asana_config()
        
        if not config:
            return AsanaSyncResponse(
                success=False,
                message="Asana not configured. Please configure Asana integration first."
            )
        
        # Create Asana service with saved credentials
        asana_service = AsanaService(
            base_url=config["base_url"],
            api_token=config["api_token"]
        )
        
        # Sync workspaces
        logger.info("Starting Asana workspaces sync")
        results = await sync_service.sync_workspaces(asana_service)
        
        return AsanaSyncResponse(
            success=True,
            message=f"Workspaces sync completed. New: {results['new_workspaces']}, Updated: {results['updated_workspaces']}",
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error syncing workspaces: {e}")
        return AsanaSyncResponse(
            success=False,
            message=f"Failed to sync workspaces: {str(e)}"
        )


@router.post("/sync/projects", response_model=AsanaSyncResponse)
async def sync_projects(
    background_tasks: BackgroundTasks,
    db=Depends(get_tenant_db_from_request)
):
    """
    Sync Asana projects to database
    """
    try:
        sync_service = AsanaSyncService(db)
        config = await sync_service.get_asana_config()
        
        if not config:
            return AsanaSyncResponse(
                success=False,
                message="Asana not configured. Please configure Asana integration first."
            )
        
        # Create Asana service with saved credentials
        asana_service = AsanaService(
            base_url=config["base_url"],
            api_token=config["api_token"]
        )
        
        # Sync projects
        logger.info("Starting Asana projects sync")
        results = await sync_service.sync_projects(asana_service)
        
        return AsanaSyncResponse(
            success=True,
            message=f"Projects sync completed. New: {results['new_projects']}, Updated: {results['updated_projects']}",
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error syncing projects: {e}")
        return AsanaSyncResponse(
            success=False,
            message=f"Failed to sync projects: {str(e)}"
        )


@router.post("/sync/tasks", response_model=AsanaSyncResponse)
async def sync_tasks(
    background_tasks: BackgroundTasks,
    request: Request = None
):
    """
    Sync Asana tasks to database
    """
    try:
        db = await tenant_router.get_tenant_db_from_request(request)
        sync_service = AsanaSyncService(db)
        config = await sync_service.get_asana_config()
        
        if not config:
            return AsanaSyncResponse(
                success=False,
                message="Asana not configured. Please configure Asana integration first."
            )
        
        # Create Asana service with saved credentials
        asana_service = AsanaService(
            base_url=config["base_url"],
            api_token=config["api_token"]
        )
        
        # Sync tasks
        logger.info("Starting Asana tasks sync")
        results = await sync_service.sync_tasks(asana_service)
        
        return AsanaSyncResponse(
            success=True,
            message=f"Tasks sync completed. New: {results['new_tasks']}, Updated: {results['updated_tasks']}",
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error syncing tasks: {e}")
        return AsanaSyncResponse(
            success=False,
            message=f"Failed to sync tasks: {str(e)}"
        )


@router.post("/sync/teams", response_model=AsanaSyncResponse)
async def sync_teams(
    request: Request
):
    """
    Sync Asana teams to database
    """
    try:
        db = await tenant_router.get_tenant_db_from_request(request)
        sync_service = AsanaSyncService(db)
        config = await sync_service.get_asana_config()
        
        if not config:
            return AsanaSyncResponse(
                success=False,
                message="Asana not configured. Please configure Asana integration first."
            )
        
        asana_service = AsanaService(
            base_url=config["base_url"],
            api_token=config["api_token"]
        )
        
        logger.info("Starting Asana teams sync")
        results = await sync_service.sync_teams(asana_service)
        
        return AsanaSyncResponse(
            success=True,
            message=f"Teams sync completed. New: {results['new_teams']}, Updated: {results['updated_teams']}",
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error syncing teams: {e}")
        return AsanaSyncResponse(
            success=False,
            message=f"Failed to sync teams: {str(e)}"
        )


@router.post("/sync/all", response_model=AsanaSyncResponse)
async def sync_all(
    background_tasks: BackgroundTasks,
    request: Request
):
    """
    Comprehensive Asana sync using the 4-phase process: Workspaces → Projects → Tasks → Teams
    """
    try:
        # Get tenant database
        try:
            db = await tenant_router.get_tenant_db_from_request(request)
        except Exception as e:
            logger.warning(f"Could not get tenant database: {e}")
            return AsanaSyncResponse(
                success=False,
                message="Tenant context not available"
            )
            
        sync_service = AsanaSyncService(db)
        config = await sync_service.get_asana_config()
        
        if not config:
            return AsanaSyncResponse(
                success=False,
                message="Asana not configured. Please configure Asana integration first."
            )
        
        # Create Asana service with saved credentials
        asana_service = AsanaService(
            base_url=config["base_url"],
            api_token=config["api_token"]
        )
        
        # Execute comprehensive sync
        logger.info("Starting comprehensive Asana sync (all information)")
        results = await sync_service.sync_all_information(asana_service)
        
        # Determine success based on overall status
        success = results["overall_status"] in ["completed", "partial_success"]
        
        # Create summary message
        phases_completed = len(results["phases_completed"])
        total_phases = 4
        message = f"Comprehensive sync {results['overall_status']}: {phases_completed}/{total_phases} phases completed"
        
        return AsanaSyncResponse(
            success=success,
            message=message,
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error in comprehensive sync: {e}")
        return AsanaSyncResponse(
            success=False,
            message=f"Failed to complete comprehensive sync: {str(e)}"
        )


@router.delete("/config", response_model=AsanaConfigResponse)
async def disable_asana_integration(
    db=Depends(get_tenant_db_from_request)
):
    """
    Disable Asana integration by removing configuration
    """
    try:
        sync_service = AsanaSyncService(db)
        
        # Set enabled to False instead of deleting
        success = await sync_service.save_asana_config(
            base_url="",
            api_token="",
            enabled=False
        )
        
        if success:
            return AsanaConfigResponse(
                success=True,
                message="Asana integration disabled successfully"
            )
        else:
            return AsanaConfigResponse(
                success=False,
                message="Failed to disable Asana integration"
            )
            
    except Exception as e:
        logger.error(f"Error disabling Asana integration: {e}")
        return AsanaConfigResponse(
            success=False,
            message="Failed to disable Asana integration"
        )

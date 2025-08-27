"""
Notion Integration API endpoints for Qualix
"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, Request
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
import logging
from datetime import datetime

from ..services.notion_service import NotionService, NotionConnectionError, NotionAuthenticationError
from ..services.notion_sync_service import NotionSyncService
from ..db.tenant_router import get_tenant_db_from_request, get_tenant_id, tenant_router

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/notion", tags=["Notion Integration"])


class NotionConfigRequest(BaseModel):
    """Request model for Notion configuration"""
    api_token: str = Field(..., description="Notion API token (Internal Integration Token)")
    base_url: str = Field(default="https://api.notion.com", description="Notion API base URL")


class NotionConfigResponse(BaseModel):
    """Response model for Notion configuration"""
    success: bool
    message: str
    config: Optional[Dict[str, Any]] = None


class NotionSyncResponse(BaseModel):
    """Response model for Notion sync operations"""
    success: bool
    message: str
    results: Optional[Dict[str, Any]] = None


@router.post("/config/test", response_model=NotionConfigResponse)
async def test_notion_connection(config: NotionConfigRequest):
    """Test Notion connection"""
    try:
        notion_service = NotionService(api_token=config.api_token, base_url=config.base_url)
        user_info = await notion_service.test_connection()
        
        return NotionConfigResponse(
            success=True,
            message="Connection successful",
            config={
                "user_name": user_info.get("name", "Unknown"),
                "user_email": user_info.get("person", {}).get("email", ""),
                "api_token": config.api_token,
                "base_url": config.base_url,
                "enabled": False,
                "has_token": True,
                "last_sync": None,
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat()
            }
        )
    except NotionAuthenticationError as e:
        return NotionConfigResponse(
            success=False,
            message=f"Authentication failed: {str(e)}"
        )
    except NotionConnectionError as e:
        return NotionConfigResponse(
            success=False,
            message=f"Connection failed: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error testing Notion connection: {str(e)}")
        return NotionConfigResponse(
            success=False,
            message="An unexpected error occurred"
        )


@router.post("/config/save", response_model=NotionConfigResponse)
async def save_notion_config(
    config: NotionConfigRequest,
    request: Request
):
    """
    Save Notion configuration after successful test
    """
    try:
        logger.info("Saving Notion configuration")
        
        # Get tenant database using standardized approach
        db = await tenant_router.get_tenant_db_from_request(request)
        tenant_id = request.state.tenant_info["tenant_id"]
        db_name = db.name
        logger.info(f"SAVE: tenant_id={tenant_id} db={db_name}")
        
        # First test the connection
        notion_service = NotionService(api_token=config.api_token, base_url=config.base_url)
        user_info = await notion_service.test_connection()
        
        # If connection successful, save configuration
        sync_service = NotionSyncService(db)
        logger.info(f"SAVE: About to save Notion config to database {db_name}")
        success = await sync_service.save_notion_config(
            api_token=config.api_token,
            base_url=config.base_url,
            enabled=True
        )
        
        if success:
            logger.info(f"SAVE: Successfully saved Notion config to database {db_name}")
            return NotionConfigResponse(
                success=True,
                message="Notion configuration saved successfully",
                config={
                    "user_name": user_info.get("name"),
                    "user_id": user_info.get("id"),
                    "base_url": config.base_url,
                    "notion_version": "2022-06-28"
                }
            )
        else:
            logger.error(f"SAVE: Failed to save Notion config to database {db_name}")
            return NotionConfigResponse(
                success=False,
                message="Failed to save Notion configuration"
            )
            
    except NotionAuthenticationError:
        return NotionConfigResponse(
            success=False,
            message="Invalid Notion credentials. Configuration not saved."
        )
    except NotionConnectionError as e:
        return NotionConfigResponse(
            success=False,
            message=f"Notion connection failed. Configuration not saved: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Error saving Notion config: {e}")
        return NotionConfigResponse(
            success=False,
            message="Failed to save Notion configuration"
        )


@router.get("/config", response_model=NotionConfigResponse)
async def get_notion_config(
    request: Request
):
    """
    Get current Notion configuration for the tenant.
    
    Args:
        request: FastAPI request object
        
    Returns:
        NotionConfigResponse: Current configuration status
    """
    logger.info("Getting Notion configuration")
    
    # Get tenant database using standardized approach
    db = await tenant_router.get_tenant_db_from_request(request)
    tenant_id = request.state.tenant_info["tenant_id"]
    db_name = db.name
    logger.info(f"LOAD: tenant_id={tenant_id} db={db_name}")
    
    try:
        # Get tenant settings collection
        settings_collection = db["tenant_settings"]
        
        # Find Notion configuration
        notion_config = await settings_collection.find_one({"type": "notion_integration"})
        
        if not notion_config:
            return NotionConfigResponse(
                success=True,
                message="No Notion configuration found",
                config={"enabled": False}
            )
        
        # Return config without sensitive data
        return NotionConfigResponse(
            success=True,
            message="Notion configuration retrieved",
            config={
                "enabled": notion_config.get("enabled", False),
                "base_url": notion_config.get("base_url", "https://api.notion.com"),
                "notion_version": notion_config.get("notion_version", "2022-06-28"),
                "has_token": bool(notion_config.get("api_token"))
            }
        )
        
    except Exception as e:
        logger.error(f"Error getting Notion config: {e}")
        return NotionConfigResponse(
            success=False,
            message="Failed to retrieve Notion configuration"
        )


@router.post("/sync/databases", response_model=NotionSyncResponse)
async def sync_databases(
    background_tasks: BackgroundTasks,
    request: Request
):
    """
    Sync Notion databases to database
    """
    try:
        db = await tenant_router.get_tenant_db_from_request(request)
        sync_service = NotionSyncService(db)
        config = await sync_service.get_notion_config()
        
        if not config:
            return NotionSyncResponse(
                success=False,
                message="Notion not configured. Please configure Notion integration first."
            )
        
        # Create Notion service with saved credentials
        notion_service = NotionService(api_token=config["api_token"], base_url=config.get("base_url", "https://api.notion.com"))
        
        # Sync databases
        logger.info("Starting Notion databases sync")
        results = await sync_service.sync_databases(notion_service)
        
        return NotionSyncResponse(
            success=True,
            message=f"Databases sync completed. New: {results['new_databases']}, Updated: {results['updated_databases']}",
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error syncing databases: {e}")
        return NotionSyncResponse(
            success=False,
            message=f"Failed to sync databases: {str(e)}"
        )


@router.post("/sync/pages", response_model=NotionSyncResponse)
async def sync_pages(
    background_tasks: BackgroundTasks,
    request: Request
):
    """
    Sync Notion pages to database
    """
    try:
        db = await tenant_router.get_tenant_db_from_request(request)
        sync_service = NotionSyncService(db)
        config = await sync_service.get_notion_config()
        
        if not config:
            return NotionSyncResponse(
                success=False,
                message="Notion not configured. Please configure Notion integration first."
            )
        
        # Create Notion service with saved credentials
        notion_service = NotionService(api_token=config["api_token"], base_url=config.get("base_url", "https://api.notion.com"))
        
        # Sync pages
        logger.info("Starting Notion pages sync")
        results = await sync_service.sync_pages(notion_service)
        
        return NotionSyncResponse(
            success=True,
            message=f"Pages sync completed. New: {results['new_pages']}, Updated: {results['updated_pages']}",
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error syncing pages: {e}")
        return NotionSyncResponse(
            success=False,
            message=f"Failed to sync pages: {str(e)}"
        )


@router.post("/sync/all", response_model=NotionSyncResponse)
async def sync_all(
    background_tasks: BackgroundTasks,
    request: Request
):
    """
    Comprehensive Notion sync using the 2-phase process: Databases → Pages
    """
    try:
        # Get tenant database
        try:
            db = await tenant_router.get_tenant_db_from_request(request)
        except Exception as e:
            logger.warning(f"Could not get tenant database: {e}")
            return NotionSyncResponse(
                success=False,
                message="Tenant context not available"
            )
            
        sync_service = NotionSyncService(db)
        config = await sync_service.get_notion_config()
        
        if not config:
            return NotionSyncResponse(
                success=False,
                message="Notion not configured. Please configure Notion integration first."
            )
        
        # Create Notion service with saved credentials
        notion_service = NotionService(api_token=config["api_token"], base_url=config.get("base_url", "https://api.notion.com"))
        
        # Execute comprehensive sync
        logger.info("Starting comprehensive Notion sync (all information)")
        results = await sync_service.sync_all_information(notion_service)
        
        # Determine success based on overall status
        success = results["overall_status"] in ["completed", "partial_success"]
        
        # Create summary message
        phases_completed = len(results["phases_completed"])
        total_phases = 2
        message = f"Comprehensive sync {results['overall_status']}: {phases_completed}/{total_phases} phases completed"
        
        return NotionSyncResponse(
            success=success,
            message=message,
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error in comprehensive sync: {e}")
        return NotionSyncResponse(
            success=False,
            message=f"Failed to complete comprehensive sync: {str(e)}"
        )


@router.delete("/config", response_model=NotionConfigResponse)
async def disable_notion_integration(
    request: Request
):
    """
    Disable Notion integration by removing configuration
    """
    try:
        db = await tenant_router.get_tenant_db_from_request(request)
        sync_service = NotionSyncService(db)
        
        # Set enabled to False instead of deleting
        success = await sync_service.save_notion_config(
            api_token="",
            enabled=False
        )
        
        if success:
            return NotionConfigResponse(
                success=True,
                message="Notion integration disabled successfully"
            )
        else:
            return NotionConfigResponse(
                success=False,
                message="Failed to disable Notion integration"
            )
            
    except Exception as e:
        logger.error(f"Error disabling Notion integration: {e}")
        return NotionConfigResponse(
            success=False,
            message="Failed to disable Notion integration"
        )

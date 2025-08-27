"""
Azure DevOps Integration API endpoints for Qualix
"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, Request
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
import logging
from datetime import datetime

from ..services.azure_devops_service import AzureDevOpsService, AzureDevOpsConnectionError, AzureDevOpsAuthenticationError
from ..db.tenant_router import get_tenant_db_from_request, get_tenant_id, tenant_router

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/azure-devops", tags=["Azure DevOps Integration"])


class AzureDevOpsConfigRequest(BaseModel):
    """Request model for Azure DevOps configuration"""
    organization: str = Field(..., description="Azure DevOps organization name")
    token: str = Field(..., description="Azure DevOps Personal Access Token (PAT)")


class AzureDevOpsConfigResponse(BaseModel):
    """Response model for Azure DevOps configuration"""
    success: bool
    message: str
    config: Optional[Dict[str, Any]] = None


class AzureDevOpsSyncResponse(BaseModel):
    """Response model for Azure DevOps sync operations"""
    success: bool
    message: str
    results: Optional[Dict[str, Any]] = None


@router.post("/config/test", response_model=AzureDevOpsConfigResponse)
async def test_azure_devops_connection(config: AzureDevOpsConfigRequest):
    """Test Azure DevOps connection"""
    try:
        azure_devops_service = AzureDevOpsService(
            organization=config.organization,
            token=config.token
        )
        user_info = await azure_devops_service.test_connection()
        
        return AzureDevOpsConfigResponse(
            success=True,
            message="Connection successful",
            config={
                "user_name": user_info.get("displayName", "Unknown"),
                "user_email": user_info.get("emailAddress", ""),
                "user_id": user_info.get("id", ""),
                "organization": config.organization,
                "enabled": False,
                "has_token": True,
                "last_sync": None,
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat()
            }
        )
    except AzureDevOpsAuthenticationError as e:
        return AzureDevOpsConfigResponse(
            success=False,
            message=f"Authentication failed: {str(e)}"
        )
    except AzureDevOpsConnectionError as e:
        return AzureDevOpsConfigResponse(
            success=False,
            message=f"Connection failed: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error testing Azure DevOps connection: {str(e)}")
        return AzureDevOpsConfigResponse(
            success=False,
            message="An unexpected error occurred"
        )


@router.post("/config/save", response_model=AzureDevOpsConfigResponse)
async def save_azure_devops_config(
    config: AzureDevOpsConfigRequest,
    request: Request
):
    """
    Save Azure DevOps configuration after successful test
    """
    try:
        logger.info("Saving Azure DevOps configuration")
        
        # Get tenant database using standardized approach
        db = await tenant_router.get_tenant_db_from_request(request)
        tenant_id = request.state.tenant_info["tenant_id"]
        db_name = db.name
        logger.info(f"SAVE: tenant_id={tenant_id} db={db_name}")
        
        # First test the connection
        azure_devops_service = AzureDevOpsService(
            organization=config.organization,
            token=config.token
        )
        user_info = await azure_devops_service.test_connection()
        
        # If connection successful, save configuration
        settings_collection = db["tenant_settings"]
        
        # Prepare configuration document
        config_doc = {
            "type": "azure_devops_integration",
            "organization": config.organization,
            "token": config.token,  # In production, encrypt this
            "enabled": True,
            "user_name": user_info.get("displayName"),
            "user_email": user_info.get("emailAddress"),
            "user_id": user_info.get("id"),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        # Upsert the configuration
        await settings_collection.replace_one(
            {"type": "azure_devops_integration"},
            config_doc,
            upsert=True
        )
        
        logger.info(f"SAVE: Successfully saved Azure DevOps config to database {db_name}")
        return AzureDevOpsConfigResponse(
            success=True,
            message="Azure DevOps configuration saved successfully",
            config={
                "user_name": user_info.get("displayName"),
                "user_email": user_info.get("emailAddress"),
                "organization": config.organization,
                "enabled": True
            }
        )
            
    except AzureDevOpsAuthenticationError:
        return AzureDevOpsConfigResponse(
            success=False,
            message="Invalid Azure DevOps credentials. Configuration not saved."
        )
    except AzureDevOpsConnectionError as e:
        return AzureDevOpsConfigResponse(
            success=False,
            message=f"Azure DevOps connection failed. Configuration not saved: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Error saving Azure DevOps config: {e}")
        return AzureDevOpsConfigResponse(
            success=False,
            message="Failed to save Azure DevOps configuration"
        )


@router.get("/config", response_model=AzureDevOpsConfigResponse)
async def get_azure_devops_config(
    request: Request
):
    """
    Get current Azure DevOps configuration for the tenant.
    
    Args:
        request: FastAPI request object
        
    Returns:
        AzureDevOpsConfigResponse: Current configuration status
    """
    logger.info("Getting Azure DevOps configuration")
    
    # Get tenant database using standardized approach
    db = await tenant_router.get_tenant_db_from_request(request)
    tenant_id = request.state.tenant_info["tenant_id"]
    db_name = db.name
    logger.info(f"LOAD: tenant_id={tenant_id} db={db_name}")
    
    try:
        # Get tenant settings collection
        settings_collection = db["tenant_settings"]
        
        # Find Azure DevOps configuration
        azure_devops_config = await settings_collection.find_one({"type": "azure_devops_integration"})
        
        if not azure_devops_config:
            return AzureDevOpsConfigResponse(
                success=True,
                message="No Azure DevOps configuration found",
                config={"enabled": False}
            )
        
        # Return config without sensitive data
        return AzureDevOpsConfigResponse(
            success=True,
            message="Azure DevOps configuration retrieved",
            config={
                "enabled": azure_devops_config.get("enabled", False),
                "organization": azure_devops_config.get("organization"),
                "user_name": azure_devops_config.get("user_name"),
                "user_email": azure_devops_config.get("user_email"),
                "has_token": bool(azure_devops_config.get("token")),
                "last_sync": azure_devops_config.get("last_sync"),
                "created_at": azure_devops_config.get("created_at"),
                "updated_at": azure_devops_config.get("updated_at")
            }
        )
        
    except Exception as e:
        logger.error(f"Error getting Azure DevOps config: {e}")
        return AzureDevOpsConfigResponse(
            success=False,
            message="Failed to retrieve Azure DevOps configuration"
        )


@router.post("/sync/projects", response_model=AzureDevOpsSyncResponse)
async def sync_projects(
    background_tasks: BackgroundTasks,
    request: Request
):
    """
    Sync Azure DevOps projects to database
    """
    try:
        db = await tenant_router.get_tenant_db_from_request(request)
        
        # Get Azure DevOps configuration
        settings_collection = db["tenant_settings"]
        config = await settings_collection.find_one({"type": "azure_devops_integration"})
        
        if not config or not config.get("enabled"):
            return AzureDevOpsSyncResponse(
                success=False,
                message="Azure DevOps not configured. Please configure Azure DevOps integration first."
            )
        
        # Create Azure DevOps service with saved credentials
        azure_devops_service = AzureDevOpsService(
            organization=config["organization"],
            token=config["token"]
        )
        
        # Sync projects
        logger.info("Starting Azure DevOps projects sync")
        projects = await azure_devops_service.get_projects()
        
        # Save projects to database
        projects_collection = db["azure_devops_projects"]
        new_projects = 0
        updated_projects = 0
        
        for project in projects:
            project_id = project.get("id")
            existing_project = await projects_collection.find_one({"id": project_id})
            
            project["synced_at"] = datetime.utcnow()
            project["tenant_id"] = request.state.tenant_info["tenant_id"]
            
            if existing_project:
                await projects_collection.replace_one({"id": project_id}, project)
                updated_projects += 1
            else:
                await projects_collection.insert_one(project)
                new_projects += 1
        
        results = {
            "new_projects": new_projects,
            "updated_projects": updated_projects,
            "total_projects": len(projects)
        }
        
        return AzureDevOpsSyncResponse(
            success=True,
            message=f"Projects sync completed. New: {new_projects}, Updated: {updated_projects}",
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error syncing projects: {e}")
        return AzureDevOpsSyncResponse(
            success=False,
            message=f"Failed to sync projects: {str(e)}"
        )


@router.post("/sync/work-items", response_model=AzureDevOpsSyncResponse)
async def sync_work_items(
    background_tasks: BackgroundTasks,
    request: Request
):
    """
    Sync Azure DevOps work items to database
    """
    try:
        db = await tenant_router.get_tenant_db_from_request(request)
        
        # Get Azure DevOps configuration
        settings_collection = db["tenant_settings"]
        config = await settings_collection.find_one({"type": "azure_devops_integration"})
        
        if not config or not config.get("enabled"):
            return AzureDevOpsSyncResponse(
                success=False,
                message="Azure DevOps not configured. Please configure Azure DevOps integration first."
            )
        
        # Create Azure DevOps service with saved credentials
        azure_devops_service = AzureDevOpsService(
            organization=config["organization"],
            token=config["token"]
        )
        
        # Get projects first
        projects = await azure_devops_service.get_projects()
        
        # Sync work items for all projects
        logger.info("Starting Azure DevOps work items sync")
        work_items_collection = db["azure_devops_work_items"]
        
        total_work_items = 0
        new_work_items = 0
        updated_work_items = 0
        
        for project in projects:
            project_id = project.get("id")
            project_name = project.get("name")
            
            try:
                work_items = await azure_devops_service.get_work_items(project_id)
                
                for work_item in work_items:
                    work_item_id = work_item.get("id")
                    existing_item = await work_items_collection.find_one({"id": work_item_id})
                    
                    work_item["synced_at"] = datetime.utcnow()
                    work_item["tenant_id"] = request.state.tenant_info["tenant_id"]
                    work_item["project_id"] = project_id
                    work_item["project_name"] = project_name
                    
                    if existing_item:
                        await work_items_collection.replace_one({"id": work_item_id}, work_item)
                        updated_work_items += 1
                    else:
                        await work_items_collection.insert_one(work_item)
                        new_work_items += 1
                    
                    total_work_items += 1
                
            except Exception as e:
                logger.warning(f"Failed to sync work items for project {project_name}: {e}")
                continue
        
        results = {
            "new_work_items": new_work_items,
            "updated_work_items": updated_work_items,
            "total_work_items": total_work_items
        }
        
        return AzureDevOpsSyncResponse(
            success=True,
            message=f"Work items sync completed. New: {new_work_items}, Updated: {updated_work_items}",
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error syncing work items: {e}")
        return AzureDevOpsSyncResponse(
            success=False,
            message=f"Failed to sync work items: {str(e)}"
        )


@router.post("/sync/all", response_model=AzureDevOpsSyncResponse)
async def sync_all(
    background_tasks: BackgroundTasks,
    request: Request
):
    """
    Comprehensive Azure DevOps sync: Projects → Work Items → Repositories → Builds
    """
    try:
        # Get tenant database
        try:
            db = await tenant_router.get_tenant_db_from_request(request)
        except Exception as e:
            logger.warning(f"Could not get tenant database: {e}")
            return AzureDevOpsSyncResponse(
                success=False,
                message="Tenant context not available"
            )
            
        # Get Azure DevOps configuration
        settings_collection = db["tenant_settings"]
        config = await settings_collection.find_one({"type": "azure_devops_integration"})
        
        if not config or not config.get("enabled"):
            return AzureDevOpsSyncResponse(
                success=False,
                message="Azure DevOps not configured. Please configure Azure DevOps integration first."
            )
        
        # Create Azure DevOps service with saved credentials
        azure_devops_service = AzureDevOpsService(
            organization=config["organization"],
            token=config["token"]
        )
        
        # Execute comprehensive sync
        logger.info("Starting comprehensive Azure DevOps sync (all information)")
        all_data = await azure_devops_service.get_all_data()
        
        tenant_id = request.state.tenant_info["tenant_id"]
        sync_timestamp = datetime.utcnow()
        
        # Sync projects
        projects_collection = db["azure_devops_projects"]
        for project in all_data["projects"]:
            project["synced_at"] = sync_timestamp
            project["tenant_id"] = tenant_id
            await projects_collection.replace_one(
                {"id": project["id"]},
                project,
                upsert=True
            )
        
        # Sync work items
        work_items_collection = db["azure_devops_work_items"]
        for work_item in all_data["work_items"]:
            work_item["synced_at"] = sync_timestamp
            work_item["tenant_id"] = tenant_id
            await work_items_collection.replace_one(
                {"id": work_item["id"]},
                work_item,
                upsert=True
            )
        
        # Sync repositories
        repos_collection = db["azure_devops_repositories"]
        for repo in all_data["repositories"]:
            repo["synced_at"] = sync_timestamp
            repo["tenant_id"] = tenant_id
            await repos_collection.replace_one(
                {"id": repo["id"]},
                repo,
                upsert=True
            )
        
        # Sync builds
        builds_collection = db["azure_devops_builds"]
        for build in all_data["builds"]:
            build["synced_at"] = sync_timestamp
            build["tenant_id"] = tenant_id
            await builds_collection.replace_one(
                {"id": build["id"]},
                build,
                upsert=True
            )
        
        # Update last sync timestamp
        await settings_collection.update_one(
            {"type": "azure_devops_integration"},
            {"$set": {"last_sync": sync_timestamp, "updated_at": sync_timestamp}}
        )
        
        results = {
            "overall_status": "completed",
            "phases_completed": ["projects", "work_items", "repositories", "builds"],
            "phases_failed": [],
            "total_phases": 4,
            "completed_count": 4,
            "detailed_results": {
                "projects": {"total_projects": len(all_data["projects"])},
                "work_items": {"total_work_items": len(all_data["work_items"])},
                "repositories": {"total_repositories": len(all_data["repositories"])},
                "builds": {"total_builds": len(all_data["builds"])}
            },
            "sync_timestamp": sync_timestamp.isoformat()
        }
        
        return AzureDevOpsSyncResponse(
            success=True,
            message="Comprehensive sync completed: 4/4 phases completed",
            results=results
        )
        
    except Exception as e:
        logger.error(f"Error in comprehensive sync: {e}")
        return AzureDevOpsSyncResponse(
            success=False,
            message=f"Failed to complete comprehensive sync: {str(e)}"
        )


@router.delete("/config", response_model=AzureDevOpsConfigResponse)
async def disable_azure_devops_integration(
    request: Request
):
    """
    Disable Azure DevOps integration by removing configuration
    """
    try:
        db = await tenant_router.get_tenant_db_from_request(request)
        settings_collection = db["tenant_settings"]
        
        # Set enabled to False instead of deleting
        result = await settings_collection.update_one(
            {"type": "azure_devops_integration"},
            {
                "$set": {
                    "enabled": False,
                    "token": "",
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        if result.modified_count > 0:
            return AzureDevOpsConfigResponse(
                success=True,
                message="Azure DevOps integration disabled successfully"
            )
        else:
            return AzureDevOpsConfigResponse(
                success=False,
                message="No Azure DevOps integration found to disable"
            )
            
    except Exception as e:
        logger.error(f"Error disabling Azure DevOps integration: {e}")
        return AzureDevOpsConfigResponse(
            success=False,
            message="Failed to disable Azure DevOps integration"
        )

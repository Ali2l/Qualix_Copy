"""Settings API routes using MongoDB."""

from fastapi import APIRouter, Request, HTTPException, status
from typing import Dict, Any
from pydantic import BaseModel

from ..services.mongodb_settings_service import MongoDBSettingsService
from ..middleware.auth_middleware import get_current_user
from ..middleware.authorization import require_permission, require_tenant_context
from ..db.tenant_router import get_tenant_db_from_request

router = APIRouter(prefix="/api/settings", tags=["settings"])


class SettingsUpdateRequest(BaseModel):
    """Request model for settings updates."""
    general: Dict[str, Any] = None
    aiModels: Dict[str, Any] = None
    security: Dict[str, Any] = None
    system: Dict[str, Any] = None


@router.get("/")
@require_permission("SETTINGS_READ")
@require_tenant_context
async def get_settings(request: Request):
    """Get all settings for the current tenant."""
    # Authenticate user and check permissions
    user = get_current_user(request)
    
    # Get tenant database and service
    tenant_db = get_tenant_db_from_request(request)
    service = MongoDBSettingsService(tenant_db)
    
    # Get tenant ID from request state
    tenant_info = getattr(request.state, 'tenant_info', {})
    tenant_id = tenant_info.get('tenant_id')
    
    if not tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant ID not found in request"
        )
    
    # Get settings
    settings = await service.get_settings(tenant_id)
    
    return settings


@router.put("/")
async def update_settings(request: Request, settings_update: SettingsUpdateRequest):
    """Update settings for the current tenant using merge-patch semantics."""
    # Authenticate user and check permissions
    user = get_current_user(request)
    
    # Only allow admins to modify settings
    if user.get("role") not in ["super_admin", "tenant_admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to modify settings"
        )
    
    # Get tenant database and service
    tenant_db = get_tenant_db_from_request(request)
    service = MongoDBSettingsService(tenant_db)
    
    # Get tenant ID from request state
    tenant_info = getattr(request.state, 'tenant_info', {})
    tenant_id = tenant_info.get('tenant_id')
    user_id = user.get('uid', user.get('id'))
    
    if not tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant ID not found in request"
        )
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User ID not found in request"
        )
    
    # Convert update request to dictionary, excluding None values
    update_dict = {}
    if settings_update.general is not None:
        update_dict["general"] = settings_update.general
    if settings_update.aiModels is not None:
        update_dict["aiModels"] = settings_update.aiModels
    if settings_update.security is not None:
        update_dict["security"] = settings_update.security
    if settings_update.system is not None:
        update_dict["system"] = settings_update.system
    
    if not update_dict:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No settings provided for update"
        )
    
    # Update settings
    updated_settings = await service.update_settings(tenant_id, update_dict, user_id)
    
    return updated_settings


@router.delete("/")
async def delete_settings(request: Request):
    """Delete all settings for the current tenant (reset to defaults)."""
    # Authenticate user and check permissions
    user = get_current_user(request)
    
    # Only allow super admins to delete settings
    if user.get("role") != "super_admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to delete settings"
        )
    
    # Get tenant database and service
    tenant_db = get_tenant_db_from_request(request)
    service = MongoDBSettingsService(tenant_db)
    
    # Get tenant ID from request state
    tenant_info = getattr(request.state, 'tenant_info', {})
    tenant_id = tenant_info.get('tenant_id')
    
    if not tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant ID not found in request"
        )
    
    # Delete settings
    deleted = await service.delete_settings(tenant_id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Settings not found for tenant"
        )
    
    return {"message": "Settings deleted successfully"}


@router.get("/health")
async def settings_health_check():
    """Health check endpoint for settings API."""
    return {"status": "healthy", "service": "settings"}

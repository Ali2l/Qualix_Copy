"""
API endpoints for integration management.

Provides REST endpoints for managing API integrations including
AI providers and development tools with secure credential storage.
"""

import logging
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import JSONResponse

from ..models.integration import (
    Integration, IntegrationType,
    CreateIntegrationRequest, UpdateIntegrationRequest,
    IntegrationResponse, TestConnectionRequest, TestConnectionResponse,
    IntegrationStatsResponse, INTEGRATION_METADATA
)
from ..services.mongodb_integration_service import MongoDBIntegrationService
from ..db.tenant_router import get_tenant_db_from_request
from ..auth.firebase_service import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/integrations", tags=["integrations"])


def get_integration_service(request: Request) -> MongoDBIntegrationService:
    """Get integration service with tenant database."""
    tenant_db = get_tenant_db_from_request(request)
    return MongoDBIntegrationService(tenant_db)


def get_tenant_id_from_request(request: Request) -> str:
    """Get tenant ID from request state."""
    return request.state.tenant_info["tenant_id"]


@router.get("/metadata", response_model=Dict[str, Any])
async def get_integration_metadata():
    """
    Get metadata for all supported integrations.
    
    Returns information about supported AI providers and dev tools
    including configuration schemas and display information.
    """
    try:
        # Remove sensitive schema information for public metadata
        public_metadata = {}
        for service_name, metadata in INTEGRATION_METADATA.items():
            public_metadata[service_name] = {
                "display_name": metadata["display_name"],
                "description": metadata["description"],
                "type": metadata["type"],
                "icon": metadata["icon"],
                "documentation_url": metadata["documentation_url"],
                "config_fields": []  # Will be populated with field names only
            }
            
            # Add configuration field information without schema details
            if "config_schema" in metadata:
                schema = metadata["config_schema"]
                if hasattr(schema, "__annotations__"):
                    for field_name, field_type in schema.__annotations__.items():
                        field_info = {
                            "name": field_name,
                            "required": field_name in schema.__fields__,
                            "sensitive": field_name in metadata.get("encrypted_fields", [])
                        }
                        public_metadata[service_name]["config_fields"].append(field_info)
        
        return {
            "metadata": public_metadata,
            "types": {
                "ai_provider": [
                    name for name, meta in INTEGRATION_METADATA.items()
                    if meta["type"] == IntegrationType.AI_PROVIDER
                ],
                "dev_tool": [
                    name for name, meta in INTEGRATION_METADATA.items()
                    if meta["type"] == IntegrationType.DEV_TOOL
                ]
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get integration metadata: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get integration metadata")


@router.post("", response_model=IntegrationResponse)
async def create_integration(
    request: Request,
    integration_request: CreateIntegrationRequest,
    current_user: dict = Depends(get_current_user),
    integration_service: MongoDBIntegrationService = Depends(get_integration_service)
):
    """
    Create a new integration.
    
    Creates a new API integration with encrypted credential storage.
    """
    try:
        tenant_id = get_tenant_id_from_request(request)
        user_id = current_user.get("uid")
        
        integration = await integration_service.create_integration(
            tenant_id=tenant_id,
            request=integration_request,
            user_id=user_id
        )
        
        return IntegrationResponse(
            id=integration.id,
            service_name=integration.service_name,
            integration_type=integration.integration_type,
            display_name=integration.display_name,
            description=integration.description,
            config=integration.config,
            status=integration.status,
            last_checked_at=integration.last_checked_at,
            last_error=integration.last_error,
            enabled=integration.enabled,
            created_at=integration.created_at,
            updated_at=integration.updated_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to create integration: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create integration")


@router.get("", response_model=List[IntegrationResponse])
async def list_integrations(
    request: Request,
    integration_type: Optional[IntegrationType] = Query(None, description="Filter by integration type"),
    enabled_only: bool = Query(False, description="Only return enabled integrations"),
    current_user: dict = Depends(get_current_user),
    integration_service: MongoDBIntegrationService = Depends(get_integration_service)
):
    """
    List integrations for the current tenant.
    
    Returns a list of configured integrations with masked credentials.
    """
    try:
        tenant_id = get_tenant_id_from_request(request)
        
        integrations = await integration_service.list_integrations(
            tenant_id=tenant_id,
            integration_type=integration_type,
            enabled_only=enabled_only
        )
        
        return [
            IntegrationResponse(
                id=integration.id,
                service_name=integration.service_name,
                integration_type=integration.integration_type,
                display_name=integration.display_name,
                description=integration.description,
                config=integration.config,
                status=integration.status,
                last_checked_at=integration.last_checked_at,
                last_error=integration.last_error,
                enabled=integration.enabled,
                created_at=integration.created_at,
                updated_at=integration.updated_at
            )
            for integration in integrations
        ]
        
    except Exception as e:
        logger.error(f"Failed to list integrations: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to list integrations")


@router.get("/stats", response_model=IntegrationStatsResponse)
async def get_integration_stats(
    request: Request,
    current_user: dict = Depends(get_current_user),
    integration_service: MongoDBIntegrationService = Depends(get_integration_service)
):
    """
    Get integration statistics for the current tenant.
    
    Returns counts and statistics about configured integrations.
    """
    try:
        tenant_id = get_tenant_id_from_request(request)
        
        stats = await integration_service.get_integration_stats(tenant_id)
        return stats
        
    except Exception as e:
        logger.error(f"Failed to get integration stats: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get integration stats")


@router.get("/{integration_id}", response_model=IntegrationResponse)
async def get_integration(
    request: Request,
    integration_id: str,
    current_user: dict = Depends(get_current_user),
    integration_service: MongoDBIntegrationService = Depends(get_integration_service)
):
    """
    Get a specific integration by ID.
    
    Returns the integration details with masked credentials.
    """
    try:
        tenant_id = get_tenant_id_from_request(request)
        
        integration = await integration_service.get_integration(tenant_id, integration_id)
        if not integration:
            raise HTTPException(status_code=404, detail="Integration not found")
        
        return IntegrationResponse(
            id=integration.id,
            service_name=integration.service_name,
            integration_type=integration.integration_type,
            display_name=integration.display_name,
            description=integration.description,
            config=integration.config,
            status=integration.status,
            last_checked_at=integration.last_checked_at,
            last_error=integration.last_error,
            enabled=integration.enabled,
            created_at=integration.created_at,
            updated_at=integration.updated_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get integration {integration_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get integration")


@router.put("/{integration_id}", response_model=IntegrationResponse)
async def update_integration(
    request: Request,
    integration_id: str,
    integration_request: UpdateIntegrationRequest,
    current_user: dict = Depends(get_current_user),
    integration_service: MongoDBIntegrationService = Depends(get_integration_service)
):
    """
    Update an existing integration.
    
    Updates integration configuration and resets connection status if config changes.
    """
    try:
        tenant_id = get_tenant_id_from_request(request)
        user_id = current_user.get("uid")
        
        integration = await integration_service.update_integration(
            tenant_id=tenant_id,
            integration_id=integration_id,
            request=integration_request,
            user_id=user_id
        )
        
        if not integration:
            raise HTTPException(status_code=404, detail="Integration not found")
        
        return IntegrationResponse(
            id=integration.id,
            service_name=integration.service_name,
            integration_type=integration.integration_type,
            display_name=integration.display_name,
            description=integration.description,
            config=integration.config,
            status=integration.status,
            last_checked_at=integration.last_checked_at,
            last_error=integration.last_error,
            enabled=integration.enabled,
            created_at=integration.created_at,
            updated_at=integration.updated_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update integration {integration_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to update integration")


@router.delete("/{integration_id}")
async def delete_integration(
    request: Request,
    integration_id: str,
    current_user: dict = Depends(get_current_user),
    integration_service: MongoDBIntegrationService = Depends(get_integration_service)
):
    """
    Delete an integration.
    
    Permanently removes the integration and all associated credentials.
    """
    try:
        tenant_id = get_tenant_id_from_request(request)
        
        deleted = await integration_service.delete_integration(tenant_id, integration_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Integration not found")
        
        return JSONResponse(
            status_code=200,
            content={"message": "Integration deleted successfully"}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete integration {integration_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete integration")


@router.post("/{integration_id}/test", response_model=TestConnectionResponse)
async def test_integration_connection(
    request: Request,
    integration_id: str,
    test_request: Optional[TestConnectionRequest] = None,
    current_user: dict = Depends(get_current_user),
    integration_service: MongoDBIntegrationService = Depends(get_integration_service)
):
    """
    Test connection for an integration.
    
    Tests the connection using stored or provided credentials and updates the status.
    """
    try:
        tenant_id = get_tenant_id_from_request(request)
        
        test_config = None
        if test_request and test_request.config:
            test_config = test_request.config
        
        result = await integration_service.test_connection(
            tenant_id=tenant_id,
            integration_id=integration_id,
            test_config=test_config
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Failed to test connection for integration {integration_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to test connection")


@router.get("/service/{service_name}", response_model=Optional[IntegrationResponse])
async def get_integration_by_service(
    request: Request,
    service_name: str,
    current_user: dict = Depends(get_current_user),
    integration_service: MongoDBIntegrationService = Depends(get_integration_service)
):
    """
    Get integration by service name.
    
    Returns the integration for a specific service if it exists.
    """
    try:
        tenant_id = get_tenant_id_from_request(request)
        
        integration = await integration_service.get_integration_by_service(tenant_id, service_name)
        if not integration:
            return None
        
        return IntegrationResponse(
            id=integration.id,
            service_name=integration.service_name,
            integration_type=integration.integration_type,
            display_name=integration.display_name,
            description=integration.description,
            config=integration.config,
            status=integration.status,
            last_checked_at=integration.last_checked_at,
            last_error=integration.last_error,
            enabled=integration.enabled,
            created_at=integration.created_at,
            updated_at=integration.updated_at
        )
        
    except Exception as e:
        logger.error(f"Failed to get integration for service {service_name}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get integration")


# Health check endpoint
@router.get("/health")
async def health_check():
    """Health check endpoint for integration service."""
    from ..services.encryption_service import get_encryption_service
    
    try:
        # Test encryption service
        encryption_service = get_encryption_service()
        encryption_working = encryption_service.validate_encryption_key()
        
        return {
            "status": "healthy" if encryption_working else "degraded",
            "encryption_service": "working" if encryption_working else "error",
            "timestamp": "2024-01-20T00:00:00Z"  # This would be dynamic in real implementation
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "error": str(e),
                "timestamp": "2024-01-20T00:00:00Z"
            }
        )

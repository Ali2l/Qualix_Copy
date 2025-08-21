"""
MongoDB Integration Service.

Provides CRUD operations and connection testing for API integrations
with secure credential storage and status management.
"""

import asyncio
import logging
from datetime import datetime
from typing import List, Optional, Dict, Any
from motor.motor_asyncio import AsyncIOMotorDatabase
import httpx
from fastapi import HTTPException

from ..models.integration import (
    Integration, IntegrationStatus, IntegrationType,
    CreateIntegrationRequest, UpdateIntegrationRequest,
    TestConnectionResponse, IntegrationStatsResponse,
    INTEGRATION_METADATA
)
from .encryption_service import get_encryption_service

logger = logging.getLogger(__name__)


class MongoDBIntegrationService:
    """Service for managing API integrations with MongoDB storage."""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        """Initialize the integration service."""
        self.db = db
        self.collection = db.integrations
        self.encryption_service = get_encryption_service()
        
    async def create_integration(
        self,
        tenant_id: str,
        request: CreateIntegrationRequest,
        user_id: str
    ) -> Integration:
        """Create a new integration."""
        try:
            # Check if integration already exists for this service
            existing = await self.get_integration_by_service(tenant_id, request.service_name)
            if existing:
                raise HTTPException(
                    status_code=400,
                    detail=f"Integration for service '{request.service_name}' already exists"
                )
            
            # Get metadata for the service
            metadata = INTEGRATION_METADATA.get(request.service_name)
            if not metadata:
                raise HTTPException(
                    status_code=400,
                    detail=f"Unsupported integration service: {request.service_name}"
                )
            
            # Encrypt sensitive fields
            encrypted_config = self.encryption_service.encrypt_config(
                request.config,
                metadata["encrypted_fields"]
            )
            
            # Create integration document
            now = datetime.utcnow()
            integration_doc = {
                "tenant_id": tenant_id,
                "service_name": request.service_name,
                "integration_type": request.integration_type.value,
                "display_name": request.display_name,
                "description": request.description,
                "config": encrypted_config,
                "encrypted_fields": metadata["encrypted_fields"],
                "status": IntegrationStatus.NOT_CONFIGURED.value,
                "last_checked_at": None,
                "last_error": None,
                "enabled": request.enabled,
                "created_at": now,
                "updated_at": now,
                "created_by": user_id,
                "updated_by": user_id
            }
            
            # Insert into database
            result = await self.collection.insert_one(integration_doc)
            integration_doc["_id"] = result.inserted_id
            
            # Convert to Integration model
            integration = self._doc_to_integration(integration_doc)
            
            logger.info(f"Created integration {integration.service_name} for tenant {tenant_id}")
            return integration
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to create integration: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to create integration")
    
    async def get_integration(self, tenant_id: str, integration_id: str) -> Optional[Integration]:
        """Get an integration by ID."""
        try:
            from bson import ObjectId
            
            doc = await self.collection.find_one({
                "_id": ObjectId(integration_id),
                "tenant_id": tenant_id
            })
            
            if not doc:
                return None
            
            return self._doc_to_integration(doc)
            
        except Exception as e:
            logger.error(f"Failed to get integration {integration_id}: {str(e)}")
            return None
    
    async def get_integration_by_service(self, tenant_id: str, service_name: str) -> Optional[Integration]:
        """Get an integration by service name."""
        try:
            doc = await self.collection.find_one({
                "tenant_id": tenant_id,
                "service_name": service_name
            })
            
            if not doc:
                return None
            
            return self._doc_to_integration(doc)
            
        except Exception as e:
            logger.error(f"Failed to get integration for service {service_name}: {str(e)}")
            return None
    
    async def list_integrations(
        self,
        tenant_id: str,
        integration_type: Optional[IntegrationType] = None,
        enabled_only: bool = False
    ) -> List[Integration]:
        """List integrations for a tenant."""
        try:
            query = {"tenant_id": tenant_id}
            
            if integration_type:
                query["integration_type"] = integration_type.value
            
            if enabled_only:
                query["enabled"] = True
            
            cursor = self.collection.find(query).sort("display_name", 1)
            docs = await cursor.to_list(length=None)
            
            return [self._doc_to_integration(doc) for doc in docs]
            
        except Exception as e:
            logger.error(f"Failed to list integrations: {str(e)}")
            return []
    
    async def update_integration(
        self,
        tenant_id: str,
        integration_id: str,
        request: UpdateIntegrationRequest,
        user_id: str
    ) -> Optional[Integration]:
        """Update an integration."""
        try:
            from bson import ObjectId
            
            # Get existing integration
            existing = await self.get_integration(tenant_id, integration_id)
            if not existing:
                return None
            
            # Prepare update document
            update_doc = {
                "updated_at": datetime.utcnow(),
                "updated_by": user_id
            }
            
            # Update fields if provided
            if request.display_name is not None:
                update_doc["display_name"] = request.display_name
            
            if request.description is not None:
                update_doc["description"] = request.description
            
            if request.enabled is not None:
                update_doc["enabled"] = request.enabled
            
            # Update configuration if provided
            if request.config is not None:
                metadata = INTEGRATION_METADATA.get(existing.service_name)
                if metadata:
                    encrypted_config = self.encryption_service.encrypt_config(
                        request.config,
                        metadata["encrypted_fields"]
                    )
                    update_doc["config"] = encrypted_config
                    # Reset status when config changes
                    update_doc["status"] = IntegrationStatus.NOT_CONFIGURED.value
                    update_doc["last_checked_at"] = None
                    update_doc["last_error"] = None
            
            # Update in database
            result = await self.collection.update_one(
                {"_id": ObjectId(integration_id), "tenant_id": tenant_id},
                {"$set": update_doc}
            )
            
            if result.modified_count == 0:
                return None
            
            # Return updated integration
            return await self.get_integration(tenant_id, integration_id)
            
        except Exception as e:
            logger.error(f"Failed to update integration {integration_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to update integration")
    
    async def delete_integration(self, tenant_id: str, integration_id: str) -> bool:
        """Delete an integration."""
        try:
            from bson import ObjectId
            
            result = await self.collection.delete_one({
                "_id": ObjectId(integration_id),
                "tenant_id": tenant_id
            })
            
            deleted = result.deleted_count > 0
            if deleted:
                logger.info(f"Deleted integration {integration_id} for tenant {tenant_id}")
            
            return deleted
            
        except Exception as e:
            logger.error(f"Failed to delete integration {integration_id}: {str(e)}")
            return False
    
    async def test_connection(
        self,
        tenant_id: str,
        integration_id: str,
        test_config: Optional[Dict[str, Any]] = None
    ) -> TestConnectionResponse:
        """Test connection for an integration."""
        try:
            # Get integration
            integration = await self.get_integration(tenant_id, integration_id)
            if not integration:
                return TestConnectionResponse(
                    success=False,
                    status=IntegrationStatus.ERROR,
                    message="Integration not found",
                    tested_at=datetime.utcnow()
                )
            
            # Use test config or stored config
            config_to_test = test_config or integration.config
            
            # Get metadata
            metadata = INTEGRATION_METADATA.get(integration.service_name)
            if not metadata:
                return TestConnectionResponse(
                    success=False,
                    status=IntegrationStatus.ERROR,
                    message="Unsupported integration service",
                    tested_at=datetime.utcnow()
                )
            
            # Decrypt configuration for testing
            if not test_config:
                # Get the raw document to decrypt properly
                from bson import ObjectId
                doc = await self.collection.find_one({
                    "_id": ObjectId(integration_id),
                    "tenant_id": tenant_id
                })
                if doc:
                    config_to_test = self.encryption_service.decrypt_config(
                        doc["config"],
                        metadata["encrypted_fields"]
                    )
            
            # Perform connection test
            test_result = await self._test_service_connection(
                integration.service_name,
                config_to_test,
                metadata
            )
            
            # Update integration status in database
            if not test_config:  # Only update status if testing stored config
                await self._update_integration_status(
                    tenant_id,
                    integration_id,
                    test_result["status"],
                    test_result.get("error")
                )
            
            return TestConnectionResponse(
                success=test_result["success"],
                status=test_result["status"],
                message=test_result["message"],
                details=test_result.get("details"),
                tested_at=datetime.utcnow()
            )
            
        except Exception as e:
            logger.error(f"Failed to test connection for integration {integration_id}: {str(e)}")
            return TestConnectionResponse(
                success=False,
                status=IntegrationStatus.ERROR,
                message=f"Connection test failed: {str(e)}",
                tested_at=datetime.utcnow()
            )
    
    def _doc_to_integration(self, doc: Dict[str, Any]) -> Integration:
        """Convert MongoDB document to Integration model."""
        # Get metadata for masking
        metadata = INTEGRATION_METADATA.get(doc["service_name"], {})
        encrypted_fields = doc.get("encrypted_fields", metadata.get("encrypted_fields", []))
        
        # Mask sensitive fields for response
        config = self.encryption_service.mask_config_for_response(
            doc["config"],
            encrypted_fields
        )
        
        return Integration(
            id=str(doc["_id"]),
            service_name=doc["service_name"],
            integration_type=IntegrationType(doc["integration_type"]),
            display_name=doc["display_name"],
            description=doc.get("description"),
            config=config,
            encrypted_fields=encrypted_fields,
            status=IntegrationStatus(doc["status"]),
            last_checked_at=doc.get("last_checked_at"),
            last_error=doc.get("last_error"),
            enabled=doc.get("enabled", True),
            created_at=doc.get("created_at"),
            updated_at=doc.get("updated_at"),
            created_by=doc.get("created_by"),
            updated_by=doc.get("updated_by")
        )
    
    async def _update_integration_status(
        self,
        tenant_id: str,
        integration_id: str,
        status: IntegrationStatus,
        error: Optional[str] = None
    ):
        """Update integration status in database."""
        try:
            from bson import ObjectId
            
            update_doc = {
                "status": status.value,
                "last_checked_at": datetime.utcnow(),
                "last_error": error
            }
            
            await self.collection.update_one(
                {"_id": ObjectId(integration_id), "tenant_id": tenant_id},
                {"$set": update_doc}
            )
            
        except Exception as e:
            logger.error(f"Failed to update integration status: {str(e)}")
    
    async def _test_service_connection(
        self,
        service_name: str,
        config: Dict[str, Any],
        metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Test connection to a specific service."""
        try:
            # Test basic connection based on service type
            if service_name in ["openai", "anthropic", "azure_openai"]:
                return await self._test_api_connection(service_name, config)
            elif service_name == "ollama":
                return await self._test_ollama_connection(config)
            elif service_name in ["jira", "github", "slack", "notion"]:
                return await self._test_api_connection(service_name, config)
            else:
                return {
                    "success": False,
                    "status": IntegrationStatus.ERROR,
                    "message": f"Connection testing not implemented for {service_name}"
                }
                
        except Exception as e:
            return {
                "success": False,
                "status": IntegrationStatus.ERROR,
                "message": f"Connection test failed: {str(e)}",
                "error": str(e)
            }
    
    async def _test_api_connection(self, service_name: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Test API connection for various services."""
        try:
            # Define test endpoints and headers for each service
            test_configs = {
                "openai": {
                    "url": f"{config.get('base_url', 'https://api.openai.com/v1')}/models",
                    "headers": {"Authorization": f"Bearer {config['api_key']}"}
                },
                "anthropic": {
                    "url": f"{config.get('base_url', 'https://api.anthropic.com')}/v1/messages",
                    "headers": {
                        "x-api-key": config["api_key"],
                        "anthropic-version": "2023-06-01"
                    },
                    "method": "POST",
                    "json": {
                        "model": config.get("model", "claude-3-sonnet-20240229"),
                        "max_tokens": 1,
                        "messages": [{"role": "user", "content": "test"}]
                    }
                },
                "github": {
                    "url": f"{config.get('base_url', 'https://api.github.com')}/user",
                    "headers": {
                        "Authorization": f"token {config['personal_access_token']}",
                        "Accept": "application/vnd.github.v3+json"
                    }
                },
                "slack": {
                    "url": "https://slack.com/api/auth.test",
                    "headers": {"Authorization": f"Bearer {config['bot_token']}"}
                }
            }
            
            test_config = test_configs.get(service_name)
            if not test_config:
                return {
                    "success": False,
                    "status": IntegrationStatus.ERROR,
                    "message": f"No test configuration for {service_name}"
                }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                method = test_config.get("method", "GET")
                
                if method == "GET":
                    response = await client.get(test_config["url"], headers=test_config["headers"])
                else:
                    response = await client.post(
                        test_config["url"],
                        headers=test_config["headers"],
                        json=test_config.get("json")
                    )
                
                if response.status_code in [200, 201]:
                    return {
                        "success": True,
                        "status": IntegrationStatus.CONNECTED,
                        "message": f"Connected successfully to {service_name}"
                    }
                elif response.status_code == 401:
                    return {
                        "success": False,
                        "status": IntegrationStatus.TOKEN_EXPIRED,
                        "message": "Invalid or expired credentials"
                    }
                else:
                    return {
                        "success": False,
                        "status": IntegrationStatus.ERROR,
                        "message": f"API returned status {response.status_code}"
                    }
                    
        except httpx.TimeoutException:
            return {
                "success": False,
                "status": IntegrationStatus.ERROR,
                "message": "Connection timeout"
            }
        except Exception as e:
            return {
                "success": False,
                "status": IntegrationStatus.ERROR,
                "message": f"Connection failed: {str(e)}"
            }
    
    async def _test_ollama_connection(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Test Ollama connection."""
        try:
            base_url = config.get("base_url", "http://localhost:11434")
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(f"{base_url}/api/tags")
                
                if response.status_code == 200:
                    data = response.json()
                    model_count = len(data.get("models", []))
                    return {
                        "success": True,
                        "status": IntegrationStatus.CONNECTED,
                        "message": f"Connected successfully. {model_count} models available.",
                        "details": {"model_count": model_count}
                    }
                else:
                    return {
                        "success": False,
                        "status": IntegrationStatus.ERROR,
                        "message": f"API returned status {response.status_code}"
                    }
                    
        except Exception as e:
            return {
                "success": False,
                "status": IntegrationStatus.ERROR,
                "message": f"Connection failed: {str(e)}"
            }

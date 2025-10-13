"""
AI Providers Service for managing AI provider configurations and models
"""
from typing import Dict, Any, Optional, List
import logging
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import UpdateOne
from datetime import datetime

logger = logging.getLogger(__name__)


class AIProvidersService:
    """Service for managing AI provider configurations and models"""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.ai_providers_collection = db.ai_providers_configs
        self.ai_models_collection = db.ai_provider_models
    
    async def save_ai_provider_config(
        self,
        provider_id: str,
        name: str,
        api_key: str,
        base_url: Optional[str] = None,
        enabled: bool = True,
        status: str = "connected",
        available_models: List[str] = None,
        http_method: Optional[str] = None,
        request_body: Optional[str] = None,
        curl_command: Optional[str] = None,
        config_type: Optional[str] = None
    ) -> bool:
        """
        Save AI provider configuration and models to database
        
        Args:
            provider_id: Unique identifier for the provider (e.g., 'openai', 'gemini')
            name: Human-readable name of the provider
            api_key: API key for authentication
            base_url: Base URL for self-hosted providers
            enabled: Whether the provider is enabled
            status: Connection status
            available_models: List of available model names
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if available_models is None:
                available_models = []
                
            # Save provider configuration
            provider_config = {
                "provider_id": provider_id,
                "name": name,
                "api_key": api_key,  # In production, this should be encrypted
                "base_url": base_url,
                "enabled": enabled,
                "status": status,
                "models_count": len(available_models),
                "http_method": http_method,
                "request_body": request_body,
                "curl_command": curl_command,
                "config_type": config_type,
                "updated_at": datetime.utcnow(),
                "created_at": datetime.utcnow()
            }
            
            # Upsert provider configuration
            update_data = provider_config.copy()
            update_data.pop("created_at", None)  # Remove created_at from update data
            
            await self.ai_providers_collection.update_one(
                {"provider_id": provider_id},
                {
                    "$set": {
                        **update_data,
                        "updated_at": datetime.utcnow()
                    },
                    "$setOnInsert": {
                        "created_at": datetime.utcnow()
                    }
                },
                upsert=True
            )
            
            # Save available models
            if available_models:
                # Remove existing models for this provider
                await self.ai_models_collection.delete_many({"provider_id": provider_id})
                
                # Insert new models
                model_docs = [
                    {
                        "provider_id": provider_id,
                        "provider_name": name,
                        "model_id": model,
                        "model_name": model,
                        "enabled": True,
                        "created_at": datetime.utcnow(),
                        "updated_at": datetime.utcnow()
                    }
                    for model in available_models
                ]
                
                await self.ai_models_collection.insert_many(model_docs)
            
            logger.info(f"Successfully saved {provider_id} config with {len(available_models)} models")
            return True
            
        except Exception as e:
            logger.error(f"Error saving {provider_id} config: {str(e)}")
            return False
    
    async def get_ai_provider_config(self, provider_id: str) -> Optional[Dict[str, Any]]:
        """
        Get AI provider configuration by provider ID
        
        Args:
            provider_id: Provider identifier
            
        Returns:
            Dict with provider configuration or None if not found
        """
        try:
            config = await self.ai_providers_collection.find_one(
                {"provider_id": provider_id},
                {"_id": 0}  # Exclude MongoDB _id field
            )
            return config
        except Exception as e:
            logger.error(f"Error getting {provider_id} config: {str(e)}")
            return None
    
    async def get_all_ai_provider_configs(self) -> List[Dict[str, Any]]:
        """
        Get all AI provider configurations with their models
        
        Returns:
            List of provider configurations with models
        """
        try:
            configs = []
            async for config in self.ai_providers_collection.find({}, {"_id": 0}):
                # Get models for this provider
                provider_id = config.get("provider_id")
                if provider_id:
                    models = await self.get_provider_models(provider_id)
                    config["models"] = models
                configs.append(config)
            return configs
        except Exception as e:
            logger.error(f"Error getting all AI provider configs: {str(e)}")
            return []
    
    async def delete_ai_provider_config(self, provider_id: str) -> bool:
        """
        Delete AI provider configuration and associated models
        
        Args:
            provider_id: Provider identifier
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Delete provider configuration
            result = await self.ai_providers_collection.delete_one({"provider_id": provider_id})
            
            # Delete associated models
            await self.ai_models_collection.delete_many({"provider_id": provider_id})
            
            if result.deleted_count > 0:
                logger.info(f"Successfully deleted {provider_id} config and models")
                return True
            else:
                logger.warning(f"No {provider_id} config found to delete")
                return False
                
        except Exception as e:
            logger.error(f"Error deleting {provider_id} config: {str(e)}")
            return False
    
    async def get_provider_models(self, provider_id: str) -> List[str]:
        """
        Get available models for a specific provider
        
        Args:
            provider_id: Provider identifier
            
        Returns:
            List of model names
        """
        try:
            models = []
            async for model_doc in self.ai_models_collection.find(
                {"provider_id": provider_id},
                {"model_name": 1, "_id": 0}
            ):
                models.append(model_doc["model_name"])
            return models
        except Exception as e:
            logger.error(f"Error getting {provider_id} models: {str(e)}")
            return []
    
    async def update_provider_status(self, provider_id: str, status: str) -> bool:
        """
        Update provider connection status
        
        Args:
            provider_id: Provider identifier
            status: New status ('connected', 'disconnected', 'error')
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            result = await self.ai_providers_collection.update_one(
                {"provider_id": provider_id},
                {
                    "$set": {
                        "status": status,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error updating {provider_id} status: {str(e)}")
            return False
    
    async def toggle_provider_enabled(self, provider_id: str, enabled: bool) -> bool:
        """
        Enable or disable an AI provider
        
        Args:
            provider_id: Provider identifier
            enabled: Whether to enable or disable the provider
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            result = await self.ai_providers_collection.update_one(
                {"provider_id": provider_id},
                {
                    "$set": {
                        "enabled": enabled,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error toggling {provider_id} enabled status: {str(e)}")
            return False
    
    async def get_enabled_providers(self) -> List[Dict[str, Any]]:
        """
        Get all enabled AI providers
        
        Returns:
            List of enabled provider configurations
        """
        try:
            providers = []
            async for provider in self.ai_providers_collection.find(
                {"enabled": True, "status": "connected"},
                {"_id": 0}
            ):
                providers.append(provider)
            return providers
        except Exception as e:
            logger.error(f"Error getting enabled providers: {str(e)}")
            return []
    
    async def get_models_by_providers(self, provider_ids: List[str]) -> Dict[str, List[str]]:
        """
        Get models for multiple providers
        
        Args:
            provider_ids: List of provider identifiers
            
        Returns:
            Dict mapping provider_id to list of model names
        """
        try:
            result = {}
            for provider_id in provider_ids:
                models = await self.get_provider_models(provider_id)
                result[provider_id] = models
            return result
        except Exception as e:
            logger.error(f"Error getting models for providers {provider_ids}: {str(e)}")
            return {}
    
    async def create_indexes(self) -> None:
        """
        Create database indexes for AI providers collections
        """
        try:
            # Indexes for ai_providers_configs collection
            await self.ai_providers_collection.create_index("provider_id", unique=True)
            await self.ai_providers_collection.create_index("enabled")
            await self.ai_providers_collection.create_index("status")
            await self.ai_providers_collection.create_index("updated_at")
            
            # Indexes for ai_provider_models collection
            await self.ai_models_collection.create_index([("provider_id", 1), ("model_id", 1)], unique=True)
            await self.ai_models_collection.create_index("provider_id")
            await self.ai_models_collection.create_index("enabled")
            await self.ai_models_collection.create_index("updated_at")
            
            logger.info("Successfully created AI providers database indexes")
            
        except Exception as e:
            logger.error(f"Error creating AI providers indexes: {str(e)}")

"""
MongoDB Settings Service.

Provides CRUD operations for tenant-specific settings with support for
general, AI models, security, and system configuration management.
"""

import logging
from datetime import datetime
from typing import Optional, Dict, Any
from motor.motor_asyncio import AsyncIOMotorDatabase
from fastapi import HTTPException

from .encryption_service import get_encryption_service

logger = logging.getLogger(__name__)


class MongoDBSettingsService:
    """Service for managing tenant settings with MongoDB storage."""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        """Initialize the settings service."""
        self.db = db
        self.collection = db.settings
        self.encryption_service = get_encryption_service()
        
        # Define sensitive fields that should be encrypted
        self.encrypted_fields = [
            'general.smtpPassword',
            'system.licenseKey'
        ]
    
    async def get_settings(self, tenant_id: str) -> Dict[str, Any]:
        """Get all settings for a tenant."""
        try:
            doc = await self.collection.find_one({"tenant_id": tenant_id})
            
            if not doc:
                # Return default settings if none exist
                return self._get_default_settings()
            
            # Decrypt sensitive fields
            settings = self._decrypt_settings(doc)
            
            # Remove internal fields
            settings.pop("_id", None)
            settings.pop("tenant_id", None)
            settings.pop("created_at", None)
            settings.pop("updated_at", None)
            
            return settings
            
        except Exception as e:
            logger.error(f"Failed to get settings for tenant {tenant_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to retrieve settings")
    
    async def update_settings(
        self, 
        tenant_id: str, 
        settings_update: Dict[str, Any],
        user_id: str
    ) -> Dict[str, Any]:
        """Update settings for a tenant using merge-patch semantics."""
        try:
            # Get existing settings
            existing_doc = await self.collection.find_one({"tenant_id": tenant_id})
            
            if existing_doc:
                # Decrypt existing settings
                current_settings = self._decrypt_settings(existing_doc)
                # Remove internal fields for merging
                current_settings.pop("_id", None)
                current_settings.pop("tenant_id", None)
                current_settings.pop("created_at", None)
                current_settings.pop("updated_at", None)
            else:
                # Use default settings as base
                current_settings = self._get_default_settings()
            
            # Merge updates into current settings
            merged_settings = self._merge_settings(current_settings, settings_update)
            
            # Encrypt sensitive fields
            encrypted_settings = self._encrypt_settings(merged_settings)
            
            # Prepare document for storage
            now = datetime.utcnow()
            doc = {
                "tenant_id": tenant_id,
                **encrypted_settings,
                "updated_at": now,
                "updated_by": user_id
            }
            
            if existing_doc:
                # Update existing document
                doc["created_at"] = existing_doc.get("created_at", now)
                doc["created_by"] = existing_doc.get("created_by", user_id)
                
                await self.collection.replace_one(
                    {"tenant_id": tenant_id},
                    doc
                )
            else:
                # Create new document
                doc["created_at"] = now
                doc["created_by"] = user_id
                
                await self.collection.insert_one(doc)
            
            logger.info(f"Updated settings for tenant {tenant_id}")
            
            # Return the merged settings (decrypted for response)
            return merged_settings
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to update settings for tenant {tenant_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to update settings")
    
    async def delete_settings(self, tenant_id: str) -> bool:
        """Delete all settings for a tenant."""
        try:
            result = await self.collection.delete_one({"tenant_id": tenant_id})
            
            deleted = result.deleted_count > 0
            if deleted:
                logger.info(f"Deleted settings for tenant {tenant_id}")
            
            return deleted
            
        except Exception as e:
            logger.error(f"Failed to delete settings for tenant {tenant_id}: {str(e)}")
            return False
    
    def _get_default_settings(self) -> Dict[str, Any]:
        """Get default settings structure."""
        return {
            "general": {
                "companyName": "",
                "logoUrl": "",
                "faviconUrl": "",
                "timezone": "UTC",
                "language": "en",
                "dateFormat": "YYYY-MM-DD",
                "emailNotifications": True,
                "smtpHost": "",
                "smtpPort": 587,
                "smtpUser": "",
                "smtpPassword": "",
                "enableSMTP": False,
                "storageProvider": "local",
                "maxFileSize": 10
            },
            "aiModels": {
                "defaultProvider": "openai",
                "defaultModel": "gpt-4",
                "temperature": 0.7,
                "topP": 1.0,
                "maxTokens": 2048,
                "enableCloudModels": True,
                "enableLocalModels": False,
                "enableFallback": True,
                "fallbackProvider": "anthropic",
                "enableCaching": True,
                "batchSize": 10
            },
            "security": {
                "enforcePasswordPolicy": True,
                "passwordMinLength": 8,
                "passwordComplexity": True,
                "sessionTimeout": 24,
                "cookieLifetime": 30,
                "twoFactorAuth": False,
                "auditLogging": True,
                "dataRetention": 365,
                "allowApiAccess": True,
                "ipWhitelist": "",
                "allowDownloads": True,
                "privacyPolicyUrl": "",
                "termsOfServiceUrl": ""
            },
            "system": {
                "licenseKey": "",
                "updateChannel": "stable",
                "enablePremiumFeatures": False,
                "enableAdvancedAnalytics": False,
                "enableCustomBranding": False,
                "maxUsers": 100,
                "requestTimeout": 30,
                "enableCaching": True,
                "logLevel": "info",
                "enableMetrics": True,
                "allowRegistration": True,
                "maintenanceMode": False
            }
        }
    
    def _merge_settings(self, current: Dict[str, Any], update: Dict[str, Any]) -> Dict[str, Any]:
        """Merge settings using merge-patch semantics."""
        result = current.copy()
        
        for key, value in update.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                # Recursively merge nested dictionaries
                result[key] = self._merge_settings(result[key], value)
            else:
                # Replace or add the value
                result[key] = value
        
        return result
    
    def _encrypt_settings(self, settings: Dict[str, Any]) -> Dict[str, Any]:
        """Encrypt sensitive fields in settings."""
        result = settings.copy()
        
        for field_path in self.encrypted_fields:
            try:
                value = self._get_nested_value(result, field_path)
                if value and isinstance(value, str) and value.strip():
                    encrypted_value = self.encryption_service.encrypt(value)
                    self._set_nested_value(result, field_path, encrypted_value)
            except (KeyError, TypeError):
                # Field doesn't exist or isn't a string, skip
                continue
        
        return result
    
    def _decrypt_settings(self, doc: Dict[str, Any]) -> Dict[str, Any]:
        """Decrypt sensitive fields in settings document."""
        result = doc.copy()
        
        for field_path in self.encrypted_fields:
            try:
                value = self._get_nested_value(result, field_path)
                if value and isinstance(value, str):
                    try:
                        decrypted_value = self.encryption_service.decrypt(value)
                        self._set_nested_value(result, field_path, decrypted_value)
                    except Exception:
                        # If decryption fails, treat as plain text (for backward compatibility)
                        pass
            except (KeyError, TypeError):
                # Field doesn't exist or isn't a string, skip
                continue
        
        return result
    
    def _get_nested_value(self, data: Dict[str, Any], path: str) -> Any:
        """Get a nested value using dot notation."""
        keys = path.split('.')
        value = data
        for key in keys:
            value = value[key]
        return value
    
    def _set_nested_value(self, data: Dict[str, Any], path: str, value: Any) -> None:
        """Set a nested value using dot notation."""
        keys = path.split('.')
        current = data
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        current[keys[-1]] = value

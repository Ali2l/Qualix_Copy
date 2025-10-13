"""Permission management service for Qualix."""

from typing import Dict, Optional, List, Any
from fastapi import Request, HTTPException, status
from datetime import datetime
import logging
from motor.motor_asyncio import AsyncIOMotorDatabase

from ..config.role_permissions import (
    get_role_permissions, 
    get_all_permissions, 
    validate_permission, 
    validate_role,
    PERMISSION_DESCRIPTIONS,
    PERMISSION_CATEGORIES
)
from ..db.tenant_router import tenant_router

logger = logging.getLogger(__name__)

def _ensure_firebase_initialized():
    """Ensure Firebase Admin SDK is initialized."""
    try:
        # Try to get the default app, if it exists Firebase is already initialized
        from firebase_admin import get_app
        get_app()
        logger.debug("Firebase Admin SDK already initialized")
    except ValueError:
        # App doesn't exist, need to initialize
        import firebase_admin
        from firebase_admin import credentials
        import os
        
        # Try to initialize with service account
        cred_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
        if cred_path and os.path.exists(cred_path):
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
            logger.info("Firebase Admin SDK initialized with service account")
        else:
            # Try Application Default Credentials
            try:
                cred = credentials.ApplicationDefault()
                firebase_admin.initialize_app(cred)
                logger.info("Firebase Admin SDK initialized with ADC")
            except Exception as e:
                logger.error(f"Failed to initialize Firebase Admin SDK: {e}")
                raise

class PermissionService:
    """Service for managing user permissions with role-based defaults and individual overrides."""
    
    def __init__(self):
        self.collection_name = "users"
    
    async def _get_db_from_request(self, request: Request) -> AsyncIOMotorDatabase:
        """Get tenant-specific database from request."""
        return await tenant_router.get_tenant_db_from_request(request)
    
    async def get_user_permissions(self, request: Request, uid: str) -> Dict[str, bool]:
        """
        Get resolved permissions for a user (role defaults + individual overrides).
        
        Args:
            request: FastAPI request object for tenant context
            uid: User's Firebase UID
            
        Returns:
            Dictionary of permission name -> boolean value
        """
        try:
            db = await self._get_db_from_request(request)
            
            # Get user document
            user_doc = await db[self.collection_name].find_one({"uid": uid})
            if not user_doc:
                # Try to find by _id as fallback (for debugging)
                try:
                    from bson import ObjectId
                    if len(uid) == 24:  # Could be ObjectId
                        user_doc = await db[self.collection_name].find_one({"_id": ObjectId(uid)})
                        if user_doc:
                            logger.info(f"Found user by ObjectId {uid}, but they should have a Firebase uid field")
                        else:
                            logger.warning(f"User not found by uid or _id: {uid}")
                    else:
                        logger.warning(f"User not found by uid: {uid}")
                except:
                    logger.warning(f"User not found: {uid}")
                
                if not user_doc:
                    return {}
            
            user_role = user_doc.get("role")
            if not user_role:
                logger.warning(f"User {uid} has no role assigned")
                return {}
            
            # Get role default permissions
            role_permissions = get_role_permissions(user_role)
            if not role_permissions:
                logger.warning(f"No permissions defined for role: {user_role}")
                return {}
            
            # Start with role defaults
            final_permissions = role_permissions.copy()
            
            # Apply individual overrides
            permission_overrides = user_doc.get("permission_overrides", {})
            if permission_overrides:
                for perm, value in permission_overrides.items():
                    if value is not None and validate_permission(perm):
                        final_permissions[perm] = value
                        logger.debug(f"Applied override for {uid}: {perm} = {value}")
            
            logger.debug(f"Resolved permissions for {uid}: {final_permissions}")
            return final_permissions
            
        except Exception as e:
            logger.error(f"Failed to get user permissions for {uid}: {e}")
            return {}
    
    async def has_permission(self, request: Request, uid: str, permission: str) -> bool:
        """
        Check if user has a specific permission.
        
        Args:
            request: FastAPI request object for tenant context
            uid: User's Firebase UID
            permission: Permission to check
            
        Returns:
            True if user has permission, False otherwise
        """
        if not validate_permission(permission):
            logger.warning(f"Invalid permission requested: {permission}")
            return False
        
        user_permissions = await self.get_user_permissions(request, uid)
        return user_permissions.get(permission, False)
    
    async def update_user_permission(
        self, 
        request: Request, 
        uid: str, 
        permission: str, 
        value: bool, 
        updated_by: str
    ) -> bool:
        """
        Update an individual user permission (create override).
        
        Args:
            request: FastAPI request object for tenant context
            uid: User's Firebase UID
            permission: Permission to update
            value: New permission value
            updated_by: Email of admin making the change
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not validate_permission(permission):
                raise ValueError(f"Invalid permission: {permission}")
            
            db = await self._get_db_from_request(request)
            
            # Verify user exists
            user_doc = await db[self.collection_name].find_one({"uid": uid})
            if not user_doc:
                raise ValueError(f"User not found: {uid}")
            
            # Check if this is actually an override (different from role default)
            user_role = user_doc.get("role")
            role_permissions = get_role_permissions(user_role)
            role_default = role_permissions.get(permission, False)
            
            update_data = {
                "permissions_updated_at": datetime.utcnow(),
                "permissions_updated_by": updated_by
            }
            
            if value == role_default:
                # Value matches role default - remove override if it exists
                update_data[f"$unset"] = {f"permission_overrides.{permission}": ""}
                operation = "removed override (matches role default)"
            else:
                # Value differs from role default - create/update override
                update_data[f"$set"] = {f"permission_overrides.{permission}": value}
                operation = f"set override to {value}"
            
            # Prepare the update operation
            if "$unset" in update_data:
                unset_data = update_data.pop("$unset")
                result = await db[self.collection_name].update_one(
                    {"uid": uid},
                    {
                        "$set": update_data,
                        "$unset": unset_data
                    }
                )
            else:
                set_data = update_data.pop("$set")
                update_data.update(set_data)
                result = await db[self.collection_name].update_one(
                    {"uid": uid},
                    {"$set": update_data}
                )
            
            if result.modified_count > 0:
                logger.info(f"Permission updated for {uid}: {permission} {operation} by {updated_by}")
                return True
            else:
                logger.warning(f"No changes made to permission {permission} for user {uid}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to update permission {permission} for {uid}: {e}")
            return False
    
    async def reset_user_permissions(self, request: Request, uid: str, updated_by: str) -> bool:
        """
        Reset user permissions to role defaults (remove all overrides).
        
        Args:
            request: FastAPI request object for tenant context
            uid: User's Firebase UID
            updated_by: Email of admin making the change
            
        Returns:
            True if successful, False otherwise
        """
        try:
            db = await self._get_db_from_request(request)
            
            result = await db[self.collection_name].update_one(
                {"uid": uid},
                {
                    "$unset": {"permission_overrides": ""},
                    "$set": {
                        "permissions_updated_at": datetime.utcnow(),
                        "permissions_updated_by": updated_by
                    }
                }
            )
            
            if result.modified_count > 0:
                logger.info(f"Reset permissions to role defaults for {uid} by {updated_by}")
                return True
            else:
                logger.warning(f"No permission overrides found to reset for user {uid}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to reset permissions for {uid}: {e}")
            return False
    
    async def update_user_role_and_clear_overrides(
        self, 
        request: Request, 
        uid: str, 
        new_role: str, 
        updated_by: str
    ) -> bool:
        """
        Update user role and clear all permission overrides.
        
        Args:
            request: FastAPI request object for tenant context
            uid: User's Firebase UID
            new_role: New role to assign
            updated_by: Email of admin making the change
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not validate_role(new_role):
                raise ValueError(f"Invalid role: {new_role}")
            
            db = await self._get_db_from_request(request)
            
            result = await db[self.collection_name].update_one(
                {"uid": uid},
                {
                    "$set": {
                        "role": new_role,
                        "permissions_updated_at": datetime.utcnow(),
                        "permissions_updated_by": updated_by
                    },
                    "$unset": {"permission_overrides": ""}
                }
            )
            
            if result.modified_count > 0:
                logger.info(f"Updated role to {new_role} and cleared overrides for {uid} by {updated_by}")
                return True
            else:
                logger.warning(f"No changes made when updating role for user {uid}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to update role for {uid}: {e}")
            return False
    
    async def get_users_with_permission_overrides(self, request: Request) -> List[Dict[str, Any]]:
        """
        Get all users who have permission overrides.
        
        Args:
            request: FastAPI request object for tenant context
            
        Returns:
            List of user documents with permission overrides
        """
        try:
            db = await self._get_db_from_request(request)
            
            cursor = db[self.collection_name].find(
                {"permission_overrides": {"$exists": True, "$ne": {}}},
                {
                    "uid": 1, 
                    "email": 1, 
                    "name": 1, 
                    "role": 1, 
                    "permission_overrides": 1,
                    "permissions_updated_at": 1,
                    "permissions_updated_by": 1
                }
            )
            
            users = await cursor.to_list(length=1000)
            logger.info(f"Found {len(users)} users with permission overrides")
            return users
            
        except Exception as e:
            logger.error(f"Failed to get users with permission overrides: {e}")
            return []
    
    def get_permission_metadata(self) -> Dict[str, Any]:
        """
        Get permission metadata for UI.
        
        Returns:
            Dictionary containing permission descriptions, categories, etc.
        """
        return {
            "permissions": get_all_permissions(),
            "descriptions": PERMISSION_DESCRIPTIONS,
            "categories": PERMISSION_CATEGORIES,
            "roles": list(get_role_permissions("viewer").keys())  # Get roles from config
        }

# Global instance
permission_service = PermissionService()

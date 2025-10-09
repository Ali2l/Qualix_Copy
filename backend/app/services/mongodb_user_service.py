"""User management service using MongoDB with Firebase Auth integration."""

from typing import Dict, Any, Optional, List
from datetime import datetime
from fastapi import HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from ..db.tenant_router import tenant_router
from firebase_admin import auth
import logging

logger = logging.getLogger(__name__)

class MongoDBUserService:
    """Service for user profile management operations using MongoDB."""
    
    def __init__(self):
        """Initialize the user service."""
        self._db: Optional[AsyncIOMotorDatabase] = None
        self.collection_name = "users"
    
    async def _get_db_from_request(self, request: Request) -> AsyncIOMotorDatabase:
        """Get tenant database instance from request."""
        return await tenant_router.get_tenant_db_from_request(request)
    
    async def create_user_profile(
        self,
        request: Request,
        uid: str,
        email: str,
        display_name: str,
        role: str = "pending",
        user_status: str = "pending"
    ) -> Dict[str, Any]:
        """
        Create a new user profile in MongoDB.
        
        Args:
            uid: Firebase Auth UID
            email: User email
            display_name: User display name
            role: User role (default: "pending")
            user_status: User status (default: "pending")
            
        Returns:
            Created user profile data
        """
        try:
            db = await self._get_db_from_request(request)
            
            user_data = {
                "_id": uid,  # Use Firebase UID as MongoDB document ID
                "uid": uid,
                "email": email,
                "displayName": display_name,
                "role": role,
                "status": user_status,
                "createdAt": datetime.utcnow().isoformat() + 'Z',
                "approvedAt": None,
                "approvedBy": None
            }
            
            # Insert user profile
            await db[self.collection_name].insert_one(user_data)
            
            # Remove _id for response (keep uid) and sanitize
            user_data.pop("_id", None)
            return self._sanitize_doc(user_data)
            
        except Exception as e:
            logger.error(f"Failed to create user profile: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create user profile: {str(e)}"
            )
    
    async def get_user_profile(self, request: Request, uid: str) -> Optional[Dict[str, Any]]:
        """
        Get user profile by UID.
        
        Args:
            uid: Firebase Auth UID
            
        Returns:
            User profile data or None if not found
        """
        try:
            db = await self._get_db_from_request(request)

            user_data = await self._find_user_by_uid(db, uid)
            
            if not user_data:
                return None
            
            # Remove _id and ensure uid is present
            user_data.pop("_id", None)
            user_data["uid"] = uid

            return self._sanitize_doc(user_data)
            
        except Exception as e:
            logger.error(f"Failed to get user profile: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get user profile: {str(e)}"
            )
    
    async def update_user_status(
        self,
        request: Request,
        uid: str,
        new_status: str,
        approved_by: str,
        new_role: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Update user status (approve/reject).
        
        Args:
            uid: Firebase Auth UID
            new_status: New status ("approved" or "rejected")
            approved_by: UID or email of approving admin
            new_role: Optional new role to assign
            
        Returns:
            Updated user profile data or None if not found
        """
        try:
            db = await self._get_db_from_request(request)

            # Check if user exists (support ObjectId or string IDs)
            existing_user = await self._find_user_by_uid(db, uid)
            if not existing_user:
                return None
            
            update_data = {
                "status": new_status,
                "approvedBy": approved_by,
                "updatedAt": datetime.utcnow().isoformat() + 'Z'
            }
            
            if new_status in ("approved", "active"):
                update_data["approvedAt"] = datetime.utcnow().isoformat() + 'Z'
                if new_role:
                    update_data["role"] = new_role
            
            # Update user profile (use the found _id value)
            target_id = existing_user.get("_id", uid)
            await db[self.collection_name].update_one(
                {"_id": target_id},
                {"$set": update_data}
            )
            
            # Return updated document
            updated_user = await db[self.collection_name].find_one({"_id": target_id})
            if updated_user:
                updated_user.pop("_id", None)
                updated_user["uid"] = uid

            return self._sanitize_doc(updated_user) if updated_user else None
            
        except Exception as e:
            logger.error(f"Failed to update user status: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to update user status: {str(e)}"
            )
    
    async def approve_user_with_role(
        self,
        request: Request,
        uid: str,
        role: str,
        approved_by: str,
        approved_by_email: str
    ) -> Optional[Dict[str, Any]]:
        """
        Approve user and set their role in both MongoDB and Firebase Auth.
        
        Args:
            uid: Firebase Auth UID
            role: Role to assign
            approved_by: UID of approving admin
            approved_by_email: Email of approving admin
            
        Returns:
            Updated user profile data or None if not found
        """
        try:
            # Update MongoDB profile
            updated_profile = await self.update_user_status(
                request=request,
                uid=uid,
                new_status="active",
                approved_by=approved_by_email,
                new_role=role
            )
            
            if not updated_profile:
                return None
            
            # Get tenant info from request state
            tenant_info = request.state.tenant_info if hasattr(request.state, "tenant_info") else {}
            tenant_id = tenant_info.get("tenant_id", "master")
            
            # Set Firebase Auth custom claims
            custom_claims = {
                'role': role,
                'tenant_id': tenant_id
            }
            
            auth.set_custom_user_claims(uid, custom_claims)
            
            return updated_profile
            
        except Exception as e:
            logger.error(f"Failed to approve user with role: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to approve user with role: {str(e)}"
            )
    
    async def list_pending_users(self, request: Request) -> List[Dict[str, Any]]:
        """
        Get all users with pending status.
        
        Returns:
            List of pending user profiles
        """
        try:
            db = await self._get_db_from_request(request)
            
            cursor = db[self.collection_name].find({"status": "pending"})
            users = await cursor.to_list(length=None)
            
            # Clean and sanitize docs
            cleaned: List[Dict[str, Any]] = []
            for doc in users:
                uid = doc.pop("_id", None)
                if uid:
                    doc["uid"] = uid
                cleaned.append(self._sanitize_doc(doc))

            return cleaned
            
        except Exception as e:
            logger.error(f"Failed to list pending users: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to list pending users: {str(e)}"
            )
    
    async def list_all_users(self, request: Request) -> List[Dict[str, Any]]:
        """
        Get all user profiles.
        
        Returns:
            List of all user profiles
        """
        try:
            db = await self._get_db_from_request(request)
            
            cursor = db[self.collection_name].find({})
            users = await cursor.to_list(length=None)

            # Clean and sanitize docs
            cleaned: List[Dict[str, Any]] = []
            for doc in users:
                uid = doc.pop("_id", None)
                if uid:
                    doc["uid"] = uid
                cleaned.append(self._sanitize_doc(doc))

            return cleaned
            
        except Exception as e:
            logger.error(f"Failed to list users: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to list users: {str(e)}"
            )
    
    async def delete_user_profile(self, request: Request, uid: str) -> bool:
        """
        Delete user profile.
        
        Args:
            uid: Firebase Auth UID
            
        Returns:
            True if deleted, False if not found
        """
        try:
            db = await self._get_db_from_request(request)

            # Resolve the correct _id to delete
            existing_user = await self._find_user_by_uid(db, uid)
            if not existing_user:
                return False
            target_id = existing_user.get("_id", uid)

            result = await db[self.collection_name].delete_one({"_id": target_id})
            
            return result.deleted_count > 0
            
        except Exception as e:
            logger.error(f"Failed to delete user profile: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to delete user profile: {str(e)}"
            )

    # ----------------------
    # Helpers
    # ----------------------
    def _sanitize_value(self, value: Any) -> Any:
        """Recursively convert Mongo types to JSON-serializable values."""
        try:
            from bson import ObjectId
        except Exception:
            ObjectId = None  # type: ignore

        if ObjectId is not None and isinstance(value, ObjectId):
            return str(value)
        if isinstance(value, datetime):
            return value.isoformat() + 'Z'
        if isinstance(value, list):
            return [self._sanitize_value(v) for v in value]
        if isinstance(value, dict):
            return {k: self._sanitize_value(v) for k, v in value.items()}
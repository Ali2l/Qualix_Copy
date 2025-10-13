"""User management service using MongoDB with Firebase Auth integration."""

from typing import Dict, Any, Optional, List
from datetime import datetime
from fastapi import HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from ..db.tenant_router import tenant_router
from firebase_admin import auth, credentials
import firebase_admin
import os
import logging

logger = logging.getLogger(__name__)

def _ensure_firebase_initialized() -> None:
    """Ensure Firebase Admin SDK is initialized with a project ID.
    This is needed when services use firebase_admin independently of middleware.
    """
    try:
        if firebase_admin._apps:
            return
        project_id = (
            os.getenv("FIREBASE_PROJECT_ID")
            or os.getenv("GOOGLE_CLOUD_PROJECT")
            or os.getenv("GCLOUD_PROJECT")
            or "qualix-app-54546"
        )
        service_account_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        if service_account_path and os.path.exists(service_account_path):
            cred = credentials.Certificate(service_account_path)
            firebase_admin.initialize_app(cred, {"projectId": project_id})
            logger.info(f"[FirebaseInit] Initialized with service account (project={project_id})")
        else:
            cred = credentials.ApplicationDefault()
            firebase_admin.initialize_app(cred, {"projectId": project_id})
            logger.info(f"[FirebaseInit] Initialized with ADC (project={project_id})")
    except Exception as e:
        logger.error(f"[FirebaseInit] Failed to initialize Firebase Admin SDK: {e}")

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
            
            user_data = await db[self.collection_name].find_one({"_id": uid})
            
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
            
            # Try to import ObjectId for MongoDB lookups
            try:
                from bson import ObjectId
                # Try to find by ObjectId first (for legacy users)
                if len(uid) == 24:  # ObjectId string length
                    try:
                        existing_user = await db[self.collection_name].find_one({"_id": ObjectId(uid)})
                        if existing_user:
                            logger.info(f"Found user by ObjectId: {uid}")
                        else:
                            # Fallback to string _id
                            existing_user = await db[self.collection_name].find_one({"_id": uid})
                    except Exception:
                        # Not a valid ObjectId, try as string
                        existing_user = await db[self.collection_name].find_one({"_id": uid})
                else:
                    existing_user = await db[self.collection_name].find_one({"_id": uid})
            except ImportError:
                # No bson module, use string lookup
                existing_user = await db[self.collection_name].find_one({"_id": uid})
                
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
            
            # Update user profile - use same _id as found
            doc_id = existing_user["_id"]
            await db[self.collection_name].update_one(
                {"_id": doc_id},
                {"$set": update_data}
            )
            
            # Return updated document
            updated_user = await db[self.collection_name].find_one({"_id": doc_id})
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
            
            # Ensure Firebase is initialized before using auth APIs
            _ensure_firebase_initialized()

            # Get tenant info from request state
            tenant_info = request.state.tenant_info if hasattr(request.state, "tenant_info") else {}
            tenant_id = tenant_info.get("tenant_id", "master")
            
            # Handle Firebase UID resolution
            firebase_uid = uid
            
            # Check if this is an ObjectId-based user (legacy access request) or Firebase UID
            if len(uid) == 24:  # ObjectId-based user
                # Look for existing Firebase user by email
                try:
                    email = updated_profile.get("email")
                    logger.info(f"Looking up Firebase user for approved access request: {email}")
                    
                    try:
                        existing_firebase_user = auth.get_user_by_email(email)
                        firebase_uid = existing_firebase_user.uid
                        logger.info(f"Found existing Firebase user: {email} (UID: {firebase_uid})")
                        
                        # Update MongoDB with the actual Firebase UID
                        db = await self._get_db_from_request(request)
                        from bson import ObjectId
                        await db[self.collection_name].update_one(
                            {"_id": ObjectId(uid)},
                            {"$set": {"firebase_uid": firebase_uid}}
                        )
                        updated_profile["firebase_uid"] = firebase_uid
                        
                    except auth.UserNotFoundError:
                        logger.warning(f"No Firebase user found for {email} - user needs to register first")
                        # Don't create a new Firebase user - let them register normally
                        firebase_uid = None
                        
                except Exception as e:
                    logger.error(f"Failed to lookup Firebase user for {email}: {e}")
                    firebase_uid = None
            
            # Set Firebase Auth custom claims (only if we have a valid Firebase UID)
            if firebase_uid:
                try:
                    custom_claims = {
                        'role': role,
                        'tenant_id': tenant_id,
                        'approved': True
                    }
                    
                    auth.set_custom_user_claims(firebase_uid, custom_claims)
                    logger.info(f"Set Firebase custom claims for uid={firebase_uid}")
                except Exception as e:
                    logger.warning(f"Failed to set Firebase custom claims for uid={firebase_uid}: {e}")
            else:
                logger.warning(f"No Firebase UID available to set custom claims for user {updated_profile.get('email')}")
            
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
                    # Convert ObjectId to string if needed
                    doc["uid"] = str(uid)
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
                # Remove the _id field but preserve the original uid if it exists
                doc.pop("_id", None)
                
                # Only set uid from _id if there's no existing uid (fallback)
                if "uid" not in doc or not doc["uid"]:
                    # This should rarely happen - most users should have Firebase UIDs
                    logger.warning(f"User without uid found, this may cause permission lookup issues")
                    doc["uid"] = "unknown"
                    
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
        Delete user profile from both MongoDB and Firebase.
        
        Args:
            uid: Firebase Auth UID or ObjectId string
            
        Returns:
            True if deleted, False if not found
        """
        try:
            # Ensure Firebase is initialized before using auth APIs
            _ensure_firebase_initialized()
            
            db = await self._get_db_from_request(request)
            user_doc = None
            firebase_uid = None
            deleted_from_mongodb = False
            
            # First, get the user document to find Firebase UID if needed
            try:
                from bson import ObjectId
                if len(uid) == 24:  # ObjectId-based user
                    try:
                        user_doc = await db[self.collection_name].find_one({"_id": ObjectId(uid)})
                        if user_doc:
                            firebase_uid = user_doc.get("firebase_uid") or user_doc.get("uid")
                            result = await db[self.collection_name].delete_one({"_id": ObjectId(uid)})
                            deleted_from_mongodb = result.deleted_count > 0
                    except Exception:
                        pass
                else:  # Firebase UID-based user
                    firebase_uid = uid
                    user_doc = await db[self.collection_name].find_one({"_id": uid})
                    if user_doc:
                        result = await db[self.collection_name].delete_one({"_id": uid})
                        deleted_from_mongodb = result.deleted_count > 0
                        
            except ImportError:
                # No bson module, try string lookup
                user_doc = await db[self.collection_name].find_one({"_id": uid})
                if user_doc:
                    firebase_uid = user_doc.get("firebase_uid") or uid
                    result = await db[self.collection_name].delete_one({"_id": uid})
                    deleted_from_mongodb = result.deleted_count > 0
            
            if not deleted_from_mongodb:
                logger.warning(f"User not found in MongoDB: {uid}")
                return False
                
            logger.info(f"Successfully deleted user from MongoDB: {uid}")
            
            # Delete from Firebase if we have a Firebase UID
            if firebase_uid:
                try:
                    # Check if user exists in Firebase first
                    try:
                        firebase_user = auth.get_user(firebase_uid)
                        logger.info(f"Found Firebase user to delete: {firebase_user.email} (UID: {firebase_uid})")
                        
                        # Delete from Firebase Auth
                        auth.delete_user(firebase_uid)
                        logger.info(f"Successfully deleted user from Firebase: {firebase_uid}")
                        
                    except auth.UserNotFoundError:
                        logger.info(f"Firebase user not found (already deleted?): {firebase_uid}")
                        # Not an error - user might have been deleted already
                        
                except Exception as e:
                    logger.error(f"Failed to delete user from Firebase (uid: {firebase_uid}): {e}")
                    # Don't fail the whole operation - MongoDB deletion succeeded
            else:
                logger.warning(f"No Firebase UID available to delete from Firebase Auth")
            
            return True
            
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
        return value

    def _sanitize_doc(self, doc: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        if doc is None:
            return None
        return self._sanitize_value(doc)
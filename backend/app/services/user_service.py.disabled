"""User management service for Firestore user profiles."""

from typing import Dict, Any, Optional
from datetime import datetime
from firebase_admin import firestore
from fastapi import HTTPException, status


class UserService:
    """Service for user profile management operations."""
    
    def __init__(self):
        """Initialize the user service."""
        self.db = firestore.client()
        self.collection_name = "users"
    
    async def create_user_profile(
        self,
        uid: str,
        email: str,
        display_name: str,
        role: str = "pending",
        user_status: str = "pending"
    ) -> Dict[str, Any]:
        """
        Create a new user profile in Firestore.
        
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
            user_data = {
                "uid": uid,
                "email": email,
                "displayName": display_name,
                "role": role,
                "status": user_status,
                "createdAt": datetime.utcnow().isoformat() + 'Z',
                "approvedAt": None,
                "approvedBy": None
            }
            
            # Use uid as document ID
            doc_ref = self.db.collection(self.collection_name).document(uid)
            doc_ref.set(user_data)
            
            return user_data
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create user profile: {str(e)}"
            )
    
    async def get_user_profile(self, uid: str) -> Optional[Dict[str, Any]]:
        """
        Get user profile by UID.
        
        Args:
            uid: Firebase Auth UID
            
        Returns:
            User profile data or None if not found
        """
        try:
            doc_ref = self.db.collection(self.collection_name).document(uid)
            doc = doc_ref.get()
            
            if not doc.exists:
                return None
            
            return doc.to_dict()
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get user profile: {str(e)}"
            )
    
    async def update_user_status(
        self,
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
            doc_ref = self.db.collection(self.collection_name).document(uid)
            doc = doc_ref.get()
            
            if not doc.exists:
                return None
            
            update_data = {
                "status": new_status,
                "approvedBy": approved_by,
                "updatedAt": datetime.utcnow().isoformat() + 'Z'
            }
            
            if new_status == "approved":
                update_data["approvedAt"] = datetime.utcnow().isoformat() + 'Z'
                if new_role:
                    update_data["role"] = new_role
            
            doc_ref.update(update_data)
            
            # Return updated document
            updated_doc = doc_ref.get()
            return updated_doc.to_dict()
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to update user status: {str(e)}"
            )
    
    async def approve_user_with_role(
        self,
        uid: str,
        role: str,
        approved_by: str,
        approved_by_email: str
    ) -> Optional[Dict[str, Any]]:
        """
        Approve user and set their role in both Firestore and Firebase Auth.
        
        Args:
            uid: Firebase Auth UID
            role: Role to assign
            approved_by: UID of approving admin
            approved_by_email: Email of approving admin
            
        Returns:
            Updated user profile data or None if not found
        """
        try:
            # Update Firestore profile
            updated_profile = await self.update_user_status(
                uid=uid,
                new_status="approved",
                approved_by=approved_by_email,
                new_role=role
            )
            
            if not updated_profile:
                return None
            
            # Set Firebase Auth custom claims
            from firebase_admin import auth
            custom_claims = {
                'role': role,
                'tenant_id': 'default-tenant'  # You can make this dynamic based on admin's tenant
            }
            
            auth.set_custom_user_claims(uid, custom_claims)
            
            return updated_profile
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to approve user with role: {str(e)}"
            )
    
    async def list_pending_users(self) -> list[Dict[str, Any]]:
        """
        Get all users with pending status.
        
        Returns:
            List of pending user profiles
        """
        try:
            query = self.db.collection(self.collection_name).where("status", "==", "pending")
            docs = query.stream()
            
            users = []
            for doc in docs:
                user_data = doc.to_dict()
                users.append(user_data)
            
            return users
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to list pending users: {str(e)}"
            )
    
    async def list_all_users(self) -> list[Dict[str, Any]]:
        """
        Get all user profiles.
        
        Returns:
            List of all user profiles
        """
        try:
            docs = self.db.collection(self.collection_name).stream()
            
            users = []
            for doc in docs:
                user_data = doc.to_dict()
                users.append(user_data)
            
            return users
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to list users: {str(e)}"
            )
    
    async def delete_user_profile(self, uid: str) -> bool:
        """
        Delete user profile.
        
        Args:
            uid: Firebase Auth UID
            
        Returns:
            True if deleted, False if not found
        """
        try:
            doc_ref = self.db.collection(self.collection_name).document(uid)
            doc = doc_ref.get()
            
            if not doc.exists:
                return False
            
            doc_ref.delete()
            return True
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to delete user profile: {str(e)}"
            )
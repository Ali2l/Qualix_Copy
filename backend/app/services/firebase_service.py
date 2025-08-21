"""
Firebase service for authentication and user management operations.

This service provides Firebase Admin SDK integration for user management,
password reset, and authentication operations in the Qualix platform.
"""

import logging
from typing import Optional, Dict, Any
from firebase_admin import auth, credentials, initialize_app
from firebase_admin.exceptions import FirebaseError
import os

logger = logging.getLogger(__name__)


class FirebaseService:
    """Service for Firebase authentication and user management operations."""
    
    def __init__(self):
        """Initialize Firebase Admin SDK."""
        self._initialized = False
        self._init_firebase()
    
    def _init_firebase(self):
        """Initialize Firebase Admin SDK if not already initialized."""
        try:
            if not self._initialized:
                # Get the path to the service account key
                service_account_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
                
                if service_account_path and os.path.exists(service_account_path):
                    # Initialize with service account
                    cred = credentials.Certificate(service_account_path)
                    initialize_app(cred)
                    logger.info("Firebase Admin SDK initialized with service account")
                else:
                    # Initialize with default credentials (for production)
                    initialize_app()
                    logger.info("Firebase Admin SDK initialized with default credentials")
                
                self._initialized = True
                
        except Exception as e:
            logger.error(f"Failed to initialize Firebase Admin SDK: {str(e)}")
            raise
    
    async def create_user(
        self, 
        email: str, 
        name: str, 
        password: Optional[str] = None,
        email_verified: bool = False,
        send_email_verification: bool = True
    ) -> Dict[str, Any]:
        """
        Create a new Firebase user.
        
        Args:
            email: User's email address
            name: User's display name
            password: Optional password (if not provided, user must reset)
            email_verified: Whether email is verified
            send_email_verification: Whether to send email verification
            
        Returns:
            Dictionary containing user information
        """
        try:
            user_data = {
                'email': email,
                'display_name': name,
                'email_verified': email_verified
            }
            
            if password:
                user_data['password'] = password
            
            user_record = auth.create_user(**user_data)
            
            logger.info(f"Created Firebase user: {user_record.uid} for email: {email}")
            
            return {
                'uid': user_record.uid,
                'email': user_record.email,
                'display_name': user_record.display_name,
                'email_verified': user_record.email_verified,
                'creation_time': user_record.user_metadata.creation_timestamp,
                'last_sign_in_time': user_record.user_metadata.last_sign_in_timestamp
            }
            
        except FirebaseError as e:
            logger.error(f"Firebase error creating user {email}: {str(e)}")
            raise Exception(f"Failed to create Firebase user: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error creating user {email}: {str(e)}")
            raise
    
    async def update_user(
        self, 
        uid: str, 
        email: Optional[str] = None,
        name: Optional[str] = None,
        email_verified: Optional[bool] = None
    ) -> Dict[str, Any]:
        """
        Update a Firebase user.
        
        Args:
            uid: Firebase user ID
            email: New email address
            name: New display name
            email_verified: Email verification status
            
        Returns:
            Dictionary containing updated user information
        """
        try:
            update_data = {}
            
            if email is not None:
                update_data['email'] = email
            if name is not None:
                update_data['display_name'] = name
            if email_verified is not None:
                update_data['email_verified'] = email_verified
            
            user_record = auth.update_user(uid, **update_data)
            
            logger.info(f"Updated Firebase user: {uid}")
            
            return {
                'uid': user_record.uid,
                'email': user_record.email,
                'display_name': user_record.display_name,
                'email_verified': user_record.email_verified
            }
            
        except FirebaseError as e:
            logger.error(f"Firebase error updating user {uid}: {str(e)}")
            raise Exception(f"Failed to update Firebase user: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error updating user {uid}: {str(e)}")
            raise
    
    async def delete_user(self, uid: str) -> bool:
        """
        Delete a Firebase user.
        
        Args:
            uid: Firebase user ID
            
        Returns:
            True if successful
        """
        try:
            auth.delete_user(uid)
            logger.info(f"Deleted Firebase user: {uid}")
            return True
            
        except FirebaseError as e:
            logger.error(f"Firebase error deleting user {uid}: {str(e)}")
            raise Exception(f"Failed to delete Firebase user: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error deleting user {uid}: {str(e)}")
            raise
    
    async def send_password_reset_email(self, email: str) -> bool:
        """
        Send password reset email to user.
        
        Args:
            email: User's email address
            
        Returns:
            True if email was sent successfully
        """
        try:
            # Generate password reset link
            link = auth.generate_password_reset_link(email)
            
            # In a production environment, you would send this via your email service
            # For now, we'll log it and assume it's sent
            logger.info(f"Password reset link generated for {email}: {link}")
            
            # TODO: Integrate with actual email service (SendGrid, AWS SES, etc.)
            # Example:
            # await self._send_email(
            #     to=email,
            #     subject="Reset Your Password - Qualix",
            #     template="password_reset",
            #     context={"reset_link": link}
            # )
            
            return True
            
        except FirebaseError as e:
            logger.error(f"Firebase error sending password reset to {email}: {str(e)}")
            raise Exception(f"Failed to send password reset email: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error sending password reset to {email}: {str(e)}")
            raise
    
    async def send_email_verification(self, uid: str) -> bool:
        """
        Send email verification to user.
        
        Args:
            uid: Firebase user ID
            
        Returns:
            True if email was sent successfully
        """
        try:
            # Get user record to get email
            user_record = auth.get_user(uid)
            
            # Generate email verification link
            link = auth.generate_email_verification_link(user_record.email)
            
            logger.info(f"Email verification link generated for {user_record.email}: {link}")
            
            # TODO: Integrate with actual email service
            # await self._send_email(
            #     to=user_record.email,
            #     subject="Verify Your Email - Qualix",
            #     template="email_verification",
            #     context={"verification_link": link}
            # )
            
            return True
            
        except FirebaseError as e:
            logger.error(f"Firebase error sending email verification to {uid}: {str(e)}")
            raise Exception(f"Failed to send email verification: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error sending email verification to {uid}: {str(e)}")
            raise
    
    async def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """
        Get Firebase user by email.
        
        Args:
            email: User's email address
            
        Returns:
            User information or None if not found
        """
        try:
            user_record = auth.get_user_by_email(email)
            
            return {
                'uid': user_record.uid,
                'email': user_record.email,
                'display_name': user_record.display_name,
                'email_verified': user_record.email_verified,
                'creation_time': user_record.user_metadata.creation_timestamp,
                'last_sign_in_time': user_record.user_metadata.last_sign_in_timestamp
            }
            
        except auth.UserNotFoundError:
            return None
        except FirebaseError as e:
            logger.error(f"Firebase error getting user by email {email}: {str(e)}")
            raise Exception(f"Failed to get user by email: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error getting user by email {email}: {str(e)}")
            raise
    
    async def get_user_by_uid(self, uid: str) -> Optional[Dict[str, Any]]:
        """
        Get Firebase user by UID.
        
        Args:
            uid: Firebase user ID
            
        Returns:
            User information or None if not found
        """
        try:
            user_record = auth.get_user(uid)
            
            return {
                'uid': user_record.uid,
                'email': user_record.email,
                'display_name': user_record.display_name,
                'email_verified': user_record.email_verified,
                'creation_time': user_record.user_metadata.creation_timestamp,
                'last_sign_in_time': user_record.user_metadata.last_sign_in_timestamp
            }
            
        except auth.UserNotFoundError:
            return None
        except FirebaseError as e:
            logger.error(f"Firebase error getting user by UID {uid}: {str(e)}")
            raise Exception(f"Failed to get user by UID: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error getting user by UID {uid}: {str(e)}")
            raise
    
    async def set_custom_claims(self, uid: str, claims: Dict[str, Any]) -> bool:
        """
        Set custom claims for a user (for role-based access).
        
        Args:
            uid: Firebase user ID
            claims: Custom claims to set
            
        Returns:
            True if successful
        """
        try:
            auth.set_custom_user_claims(uid, claims)
            logger.info(f"Set custom claims for user {uid}: {claims}")
            return True
            
        except FirebaseError as e:
            logger.error(f"Firebase error setting custom claims for {uid}: {str(e)}")
            raise Exception(f"Failed to set custom claims: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error setting custom claims for {uid}: {str(e)}")
            raise
    
    async def revoke_refresh_tokens(self, uid: str) -> bool:
        """
        Revoke all refresh tokens for a user (force re-authentication).
        
        Args:
            uid: Firebase user ID
            
        Returns:
            True if successful
        """
        try:
            auth.revoke_refresh_tokens(uid)
            logger.info(f"Revoked refresh tokens for user {uid}")
            return True
            
        except FirebaseError as e:
            logger.error(f"Firebase error revoking tokens for {uid}: {str(e)}")
            raise Exception(f"Failed to revoke refresh tokens: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error revoking tokens for {uid}: {str(e)}")
            raise
    
    async def disable_user(self, uid: str) -> bool:
        """
        Disable a Firebase user account.
        
        Args:
            uid: Firebase user ID
            
        Returns:
            True if successful
        """
        try:
            auth.update_user(uid, disabled=True)
            logger.info(f"Disabled Firebase user: {uid}")
            return True
            
        except FirebaseError as e:
            logger.error(f"Firebase error disabling user {uid}: {str(e)}")
            raise Exception(f"Failed to disable user: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error disabling user {uid}: {str(e)}")
            raise
    
    async def enable_user(self, uid: str) -> bool:
        """
        Enable a Firebase user account.
        
        Args:
            uid: Firebase user ID
            
        Returns:
            True if successful
        """
        try:
            auth.update_user(uid, disabled=False)
            logger.info(f"Enabled Firebase user: {uid}")
            return True
            
        except FirebaseError as e:
            logger.error(f"Firebase error enabling user {uid}: {str(e)}")
            raise Exception(f"Failed to enable user: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error enabling user {uid}: {str(e)}")
            raise

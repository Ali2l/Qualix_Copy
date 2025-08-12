"""
Firebase Authentication utilities for Qualix.

This module provides standardized functions for Firebase token verification
and custom claims management.
"""
from typing import Dict, Any, Optional
import logging
from firebase_admin import auth
from fastapi import HTTPException, status

logger = logging.getLogger(__name__)

def verify_id_token(token: str) -> Dict[str, Any]:
    """
    Verify a Firebase ID token and extract user information.
    
    Args:
        token: The Firebase ID token to verify
        
    Returns:
        Dictionary containing uid, email, and custom claims
        
    Raises:
        HTTPException: If token is invalid, expired, or verification fails
    """
    try:
        # Verify the token using Firebase Admin SDK
        decoded_token = auth.verify_id_token(token)
        
        # Extract standard claims
        uid = decoded_token.get("uid")
        email = decoded_token.get("email")
        
        # Extract custom claims (tenant_id, role, approved)
        claims = decoded_token.get("claims", {})
        tenant_id = claims.get("tenant_id")
        role = claims.get("role", "viewer")
        approved = claims.get("approved", False)
        
        # Construct and return a standardized user info dictionary
        return {
            "uid": uid,
            "email": email,
            "claims": {
                "tenant_id": tenant_id,
                "role": role,
                "approved": approved
            }
        }
    except auth.InvalidIdTokenError:
        logger.error("Invalid ID token provided")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token"
        )
    except auth.ExpiredIdTokenError:
        logger.error("Expired ID token provided")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token has expired"
        )
    except Exception as e:
        logger.error(f"Error verifying Firebase ID token: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Authentication failed: {str(e)}"
        )

def set_custom_claims(uid: str, claims: Dict[str, Any]) -> None:
    """
    Set or update custom claims for a Firebase user.
    
    Args:
        uid: The user's Firebase UID
        claims: Dictionary containing claims to set 
               (tenant_id, role, approved)
    
    Raises:
        HTTPException: If setting claims fails
    """
    try:
        # Validate required claims
        tenant_id = claims.get("tenant_id")
        role = claims.get("role", "viewer")
        approved = claims.get("approved", False)
        
        # Prepare standardized claims object
        custom_claims = {
            "tenant_id": tenant_id,
            "role": role,
            "approved": approved
        }
        
        # Set custom claims for the user
        auth.set_custom_user_claims(uid, custom_claims)
        
        logger.info(f"Custom claims set for user {uid}: {custom_claims}")
    except Exception as e:
        logger.error(f"Error setting custom claims for user {uid}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to set user claims: {str(e)}"
        )

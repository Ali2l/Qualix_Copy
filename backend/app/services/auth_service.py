"""Authentication and authorization service."""

from typing import Optional, Dict, Any
from firebase_admin import auth
from fastapi import HTTPException, status


class AuthService:
    """Service for handling authentication and authorization operations."""
    
    def __init__(self):
        """Initialize the authentication service."""
        pass
    
    async def verify_token(self, token: str) -> Dict[str, Any]:
        """
        Verify Firebase JWT token and return user claims.
        
        Args:
            token: Firebase JWT token
            
        Returns:
            Dict containing user information and custom claims
            
        Raises:
            HTTPException: If token is invalid or expired
        """
        try:
            decoded_token = auth.verify_id_token(token)
            return decoded_token
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid authentication token: {str(e)}"
            )
    
    async def get_user_role(self, user_claims: Dict[str, Any]) -> str:
        """
        Extract user role from Firebase custom claims.
        
        Args:
            user_claims: Decoded JWT token claims
            
        Returns:
            User role string
        """
        custom_claims = user_claims.get("custom_claims", {})
        return custom_claims.get("role", "viewer")
    
    async def get_user_tenant(self, user_claims: Dict[str, Any]) -> Optional[str]:
        """
        Extract tenant ID from Firebase custom claims.
        
        Args:
            user_claims: Decoded JWT token claims
            
        Returns:
            Tenant ID or None for super_admin
        """
        custom_claims = user_claims.get("custom_claims", {})
        return custom_claims.get("tenant_id")
    
    async def check_role_permission(self, user_role: str, required_role: str) -> bool:
        """
        Check if user role has permission for required role.
        
        Args:
            user_role: Current user's role
            required_role: Required role for operation
            
        Returns:
            True if user has permission, False otherwise
        """
        role_hierarchy = {
            "super_admin": 5,
            "tenant_admin": 4,
            "project_manager": 3,
            "qa_engineer": 2,
            "viewer": 1
        }
        
        user_level = role_hierarchy.get(user_role, 0)
        required_level = role_hierarchy.get(required_role, 0)
        
        return user_level >= required_level
    
    async def enforce_tenant_access(self, user_tenant: Optional[str], resource_tenant: str) -> None:
        """
        Enforce tenant isolation for resource access.
        
        Args:
            user_tenant: User's tenant ID (None for super_admin)
            resource_tenant: Resource's tenant ID
            
        Raises:
            HTTPException: If user doesn't have access to resource tenant
        """
        # Super admin can access all tenants
        if user_tenant is None:
            return
            
        if user_tenant != resource_tenant:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: insufficient tenant permissions"
            )
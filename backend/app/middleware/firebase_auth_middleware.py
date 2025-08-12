"""
Firebase Authentication middleware for Qualix.

This middleware extracts and validates Firebase JWT tokens from requests,
attaches user information to request.state, and enforces approval status
for tenant routes.
"""
from fastapi import Request, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import logging

from app.utils.firebase_auth import verify_id_token

logger = logging.getLogger(__name__)

class FirebaseAuthMiddleware:
    """Middleware for Firebase authentication and user context management."""
    
    def __init__(self):
        """Initialize the Firebase authentication middleware."""
        self.security = HTTPBearer(auto_error=False)
    
    async def __call__(self, request: Request):
        """
        Process the request, extract and verify Firebase token.
        
        Args:
            request: The FastAPI request object
            
        Returns:
            Original request with user info attached to state
        """
        # Skip authentication for public endpoints
        if self._is_public_endpoint(request.url.path):
            return await request
        
        # Extract Bearer token
        credentials: HTTPAuthorizationCredentials = await self.security(request)
        
        if not credentials:
            # No token provided for protected route
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication credentials not provided",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Verify token and extract user info
        token = credentials.credentials
        user_info = verify_id_token(token)
        
        # Check approval status for tenant routes
        if not self._is_public_endpoint(request.url.path) and not self._is_admin_endpoint(request.url.path):
            approved = user_info.get("claims", {}).get("approved", False)
            if not approved:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Account not approved. Please contact your administrator.",
                )
        
        # Attach user info to request state
        request.state.user = {
            "uid": user_info.get("uid"),
            "email": user_info.get("email"),
            "role": user_info.get("claims", {}).get("role", "viewer"),
            "tenant_id": user_info.get("claims", {}).get("tenant_id"),
            "approved": user_info.get("claims", {}).get("approved", False)
        }
        
        return await request
    
    def _is_public_endpoint(self, path: str) -> bool:
        """
        Check if the endpoint is public (doesn't require authentication).
        
        Args:
            path: Request URL path
            
        Returns:
            True if endpoint is public, False otherwise
        """
        public_paths = [
            "/",
            "/health",
            "/docs",
            "/openapi.json",
            "/redoc",
            "/favicon.ico",
            "/api/auth/login",
            "/api/auth/register"
        ]
        
        return path in public_paths or path.startswith("/docs") or path.startswith("/openapi")
    
    def _is_admin_endpoint(self, path: str) -> bool:
        """
        Check if the endpoint is an admin endpoint.
        
        Args:
            path: Request URL path
            
        Returns:
            True if endpoint is admin-related, False otherwise
        """
        return path.startswith("/api/admin")


def get_current_user(request: Request) -> dict:
    """
    Get the current authenticated user from request state.
    
    Args:
        request: The FastAPI request object
        
    Returns:
        User information dictionary
        
    Raises:
        HTTPException: If user is not authenticated
    """
    if not hasattr(request.state, "user") or request.state.user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not authenticated"
        )
    
    return request.state.user


def require_role(required_role: str):
    """
    Decorator to require specific role for endpoint access.
    
    Args:
        required_role: Required user role
        
    Returns:
        Decorator function
    """
    def decorator(func):
        async def wrapper(request: Request, *args, **kwargs):
            user = get_current_user(request)
            user_role = user.get("role", "viewer")
            
            # Define role hierarchy
            role_hierarchy = {
                "viewer": 0,
                "qa_engineer": 1,
                "project_manager": 2,
                "tenant_admin": 3,
                "super_admin": 4
            }
            
            required_level = role_hierarchy.get(required_role, 0)
            user_level = role_hierarchy.get(user_role, 0)
            
            if user_level < required_level:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Insufficient permissions. Required role: {required_role}"
                )
            
            return await func(request, *args, **kwargs)
        
        return wrapper
    
    return decorator

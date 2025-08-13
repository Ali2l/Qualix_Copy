"""
Authentication middleware for JWT token validation using Firebase Admin SDK.
"""
from typing import Optional, List, Union
from functools import wraps
from fastapi import HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import firebase_admin
from firebase_admin import auth, credentials
import os
import logging

logger = logging.getLogger(__name__)

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Initialize Firebase Admin SDK if not already initialized
FIREBASE_INITIALIZED = False
DEVELOPMENT_MODE = os.getenv("DEVELOPMENT_MODE", "true").lower() == "true"

def initialize_firebase():
    """Initialize Firebase Admin SDK with proper configuration."""
    global FIREBASE_INITIALIZED
    
    if firebase_admin._apps:
        FIREBASE_INITIALIZED = True
        return
    
    try:
        project_id = os.getenv("FIREBASE_PROJECT_ID", "qualix-app-54546")
        
        if DEVELOPMENT_MODE:
            # Use Firebase emulator for development
            emulator_host = os.getenv("FIREBASE_AUTH_EMULATOR_HOST", "localhost:9099")
            os.environ["FIREBASE_AUTH_EMULATOR_HOST"] = emulator_host
            
            # Initialize with project ID for emulator
            cred = credentials.Certificate({
                "type": "service_account",
                "project_id": project_id,
                "private_key_id": "dev-key-id",
                "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC7VJTUt9Us8cKB\nxhXctbdgZATkr+IfaU1ZWFWOiS2XZjXYlIr02c8EbzRR1fWGxGgXBraSg/M/zfvj\nrqOgwK4hhEeJ537WuVUBDlSfHMysKALlzFkxQOBOAcMtHvFV6K+jx7wYdgfmuVhP\n7GjHx6tVgzgaxvd8kh2GE8WJHxMR1n3rAoGBANjANRKLBtcBmxRANkkmVzVrHMzz\n4SzYiYyCjRbbNq2DoM8Sfigdd3LdJaZG3aAuK9+0gK/KwSFNs8d+vVK5U5fLiGI3\nG4HPAKB4jx+0bQ+gA+nDWSY5JlTLm8V4+szHb+7d6s4f2s+f6s4f2s+f6s4f2s+f\n6s4f2s+f6s4f2s+f6s4f2s+f6s4f2s+f6s4f2s+f6s4f2s+f6s4f2s+f6s4f2s+f\n-----END PRIVATE KEY-----\n",
                "client_email": f"firebase-adminsdk@{project_id}.iam.gserviceaccount.com",
                "client_id": "123456789",
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token"
            })
            
            firebase_admin.initialize_app(cred, {
                'projectId': project_id,
            })
            
            logger.info(f"Firebase initialized for development with emulator (project: {project_id})")
            FIREBASE_INITIALIZED = True
        else:
            # Production mode - use service account file or default credentials
            service_account_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
            
            if service_account_path and os.path.exists(service_account_path):
                cred = credentials.Certificate(service_account_path)
                firebase_admin.initialize_app(cred)
                logger.info("Firebase initialized with service account file")
            else:
                # Try default credentials
                cred = credentials.ApplicationDefault()
                firebase_admin.initialize_app(cred)
                logger.info("Firebase initialized with default credentials")
            
            FIREBASE_INITIALIZED = True
            
    except Exception as e:
        logger.error(f"Firebase initialization failed: {e}")
        FIREBASE_INITIALIZED = False

# Initialize Firebase on module load
initialize_firebase()


class AuthMiddleware:
    """Middleware for handling JWT token validation and user context."""
    
    def __init__(self):
        self.security = HTTPBearer(auto_error=False)
    
    async def __call__(self, request: Request):
        """
        Validate JWT token and extract user information.
        
        Args:
            request: FastAPI request object
            
        Returns:
            User context information
            
        Raises:
            HTTPException: If token is invalid or missing for protected routes
        """
        # Skip auth for public endpoints
        if self._is_public_endpoint(request.url.path):
            return None
            
        # Extract token from Authorization header
        authorization: Optional[HTTPAuthorizationCredentials] = await self.security(request)
        
        if not authorization:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authorization header missing",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        token = authorization.credentials
        
        try:
            # Handle mock token for development
            if DEVELOPMENT_MODE and token == "mock-dev-token":
                logger.info("Using mock authentication for development")
                user_context = {
                    "uid": "dev-user-001",
                    "email": "dev@example.com",
                    "email_verified": True,
                    "tenant_id": "tenant-001",
                    "role": "project_manager",
                    "custom_claims": {},
                    "token": token
                }
            elif FIREBASE_INITIALIZED:
                # Verify the token with Firebase (works with emulator too)
                decoded_token = auth.verify_id_token(token)
                
                # Extract user information
                user_context = {
                    "uid": decoded_token["uid"],
                    "email": decoded_token.get("email"),
                    "email_verified": decoded_token.get("email_verified", False),
                    "tenant_id": decoded_token.get("tenant_id", "tenant-001"),
                    "role": decoded_token.get("role", "project_manager"),
                    "custom_claims": decoded_token,
                    "token": token
                }
            else:
                # Fallback for when Firebase is not available
                logger.warning("Firebase not initialized, authentication disabled")
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Authentication service unavailable"
                )
            
            # Store user context in request state
            request.state.user = user_context
            
            return user_context
            
        except auth.InvalidIdTokenError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except auth.ExpiredIdTokenError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication token has expired",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication failed",
                headers={"WWW-Authenticate": "Bearer"},
            )
    
    def _is_public_endpoint(self, path: str) -> bool:
        """
        Check if the endpoint is public and doesn't require authentication.
        
        Args:
            path: Request path
            
        Returns:
            True if endpoint is public, False otherwise
        """
        public_paths = [
            "/",
            "/health",
            "/docs",
            "/openapi.json",
            "/redoc",
            "/favicon.ico"
        ]
        
        return path in public_paths or path.startswith("/docs") or path.startswith("/openapi")


def get_current_user(request: Request) -> dict:
    """
    Get current authenticated user from request state.
    
    Args:
        request: FastAPI request object
        
    Returns:
        User context dictionary
        
    Raises:
        HTTPException: If user is not authenticated
    """
    if not hasattr(request.state, "user") or request.state.user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not authenticated"
        )
    
    return request.state.user


def require_role(required_role: Union[str, List[str]]):
    """
    Decorator to require specific role for endpoint access.
    
    Args:
        required_role: Required user role
        
    Returns:
        Decorator function
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Try to extract Request from kwargs or args
            request: Optional[Request] = kwargs.get("request")
            if request is None:
                for a in args:
                    if isinstance(a, Request):
                        request = a
                        break
            if request is None:
                raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Request object not found")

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
            
            # Support single role or list of roles
            if isinstance(required_role, list):
                if user_role not in required_role:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail=f"Insufficient permissions. Required one of roles: {required_role}"
                    )
            else:
                required_level = role_hierarchy.get(required_role, 0)
                user_level = role_hierarchy.get(user_role, 0)
                if user_level < required_level:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail=f"Insufficient permissions. Required role: {required_role}"
                    )
            
            return await func(*args, **kwargs)
        
        return wrapper
    return decorator
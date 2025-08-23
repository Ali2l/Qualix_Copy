"""
FastAPI application entry point for Qualix QA platform.

This module creates the FastAPI application with proper CORS configuration,
middleware setup, and basic health check endpoint.
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from datetime import datetime
import logging
import os
import re
from .routes import register_routes
from .middleware.auth_middleware import AuthMiddleware
from .middleware.tenant_context import TenantContextMiddleware
from .middleware.audit_middleware import AuditLoggingMiddleware
from .db.tenant_router import tenant_router

# Configure logging (configurable via LOG_LEVEL env var)
log_level_str = os.getenv("LOG_LEVEL", "INFO").upper()
log_level = getattr(logging, log_level_str, logging.INFO)
logging.basicConfig(level=log_level)
logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """
    Application factory that creates and configures the FastAPI application.
    
    Returns:
        FastAPI: Configured FastAPI application instance
    """
    app = FastAPI(
        title="Qualix API",
        description="Multi-tenant QA platform with AI-powered test case generation",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc"
    )
    
    # Add startup and shutdown events for tenant DB router
    @app.on_event("startup")
    async def startup_event():
        """Initialize MongoDB connection on startup."""
        await tenant_router.connect()
        logger.info("🚀 Application startup complete")
    
    @app.on_event("shutdown")
    async def shutdown_event():
        """Close MongoDB connection on shutdown."""
        await tenant_router.disconnect()
        logger.info("🛑 Application shutdown complete")
    
    # Initialize middleware instances
    auth_middleware = AuthMiddleware()
    
    # Resolve base domains from environment for tenant extraction
    # Support comma-separated lists and provide sensible defaults including nip.io for local
    local_domains_env = os.getenv("LOCAL_BASE_DOMAINS") or os.getenv("LOCAL_BASE_DOMAIN", "127.0.0.1.nip.io,qualix.local")
    prod_domains_env = os.getenv("PROD_BASE_DOMAINS") or os.getenv("PROD_BASE_DOMAIN", "qualix.com")
    local_domains = [d.strip() for d in local_domains_env.split(",") if d.strip()]
    prod_domains = [d.strip() for d in prod_domains_env.split(",") if d.strip()]
    base_domains = local_domains + prod_domains
    # Always include nip.io wildcard base to support local subdomains
    if "127.0.0.1.nip.io" not in base_domains:
        base_domains.append("127.0.0.1.nip.io")

    # Add audit logging middleware (should be before tenant context) - DISABLED FOR NOW
    # app.add_middleware(
    #     AuditLoggingMiddleware,
    #     enable_audit=True
    # )
    
    # Add tenant context middleware (should be inside CORS)
    app.add_middleware(
        TenantContextMiddleware,
        base_domains=base_domains
    )

    # Prepare CORS config values (middleware will be added after user-defined middlewares to be outermost)
    escaped_domains = [d.replace(".", r"\.") for d in base_domains]
    domains_pattern = "(" + "|".join(escaped_domains) + ")"
    origin_regex_str = rf"^https?://(?:[a-zA-Z0-9-]+\.)*{domains_pattern}(?::\d+)?$"
    dev_mode = os.getenv("DEVELOPMENT_MODE", "false").lower() == "true"
    allow_all = os.getenv("CORS_ALLOW_ALL", "false").lower() == "true"
    if allow_all:
        origin_regex_str = r"^https?://.*$"
        logger.warning("CORS: Using permissive allow-all origins (CORS_ALLOW_ALL=true)")
    elif dev_mode:
        logger.info("CORS: Development mode active (restricted by regex)")
    logger.info(f"CORS base domains: {base_domains}")
    logger.info(f"CORS allow_origin_regex: {origin_regex_str}")
    allow_credentials = not allow_all
    
    # Add custom middleware for authentication and tenant isolation
    @app.middleware("http")
    async def auth_and_tenant_middleware(request: Request, call_next):
        """
        Combined middleware for authentication and tenant isolation.
        
        This middleware runs authentication first, then tenant isolation,
        before passing the request to the route handler.
        """
        try:
            # Allow CORS preflight requests to pass through without auth
            if request.method == "OPTIONS":
                return await call_next(request)
            
            # Skip auth for development testing
            import os
            if os.getenv("SKIP_AUTH", "false").lower() == "true":
                # Set dummy user context for testing
                request.state.user = {
                    "uid": "test-user-001",
                    "email": "test@example.com",
                    "tenant_id": "tenant-001",
                    "role": "super_admin"
                }
            else:
                # Authentication middleware
                await auth_middleware(request)
                # Note: Tenant context is now handled by TenantContextMiddleware
            
            # Process the request
            response = await call_next(request)
            return response
            
        except Exception as e:
            logger.error(f"Middleware error: {e}")
            # Re-raise the exception to be handled by FastAPI's exception handlers
            raise
    
    # After all other middlewares are set up, add CORS as the OUTERMOST middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ],
        allow_origin_regex=origin_regex_str,
        allow_credentials=allow_credentials,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )

    # Health check endpoint
    @app.get("/health", tags=["Health"])
    async def health_check():
        """
        Health check endpoint to verify API availability.
        
        Returns:
            dict: Health status with timestamp
        """
        return JSONResponse(
            status_code=200,
            content={
                "status": "healthy",
                "timestamp": datetime.utcnow().isoformat(),
                "service": "qualix-api",
                "version": "1.0.0"
            }
        )
    
    # Root endpoint
    @app.get("/", tags=["Root"])
    async def root():
        """
        Root endpoint providing API information.
        
        Returns:
            dict: API welcome message and documentation links
        """
        return {
            "message": "Welcome to Qualix API",
            "documentation": "/docs",
            "health": "/health",
            "version": "1.0.0"
        }
    
    # Register all API routes
    register_routes(app)
    
    return app


# Create the application instance
app = create_app()


if __name__ == "__main__":
    # Development server configuration
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
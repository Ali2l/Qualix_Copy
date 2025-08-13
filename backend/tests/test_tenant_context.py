"""
Tests for the tenant context middleware and database router.

These tests verify that:
1. Tenant slugs are correctly extracted from subdomains
2. Tenant databases are properly mapped and set in request state
3. Admin routes bypass tenant context and use the master database
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi import Request, Response, FastAPI
from starlette.datastructures import Headers
from app.middleware.tenant_context import TenantContextMiddleware
from app.db.tenant_router import TenantDBRouter

@pytest.fixture
def mock_tenant_router():
    """Fixture for mocked tenant router."""
    router = MagicMock(spec=TenantDBRouter)
    router.get_tenant_by_slug = AsyncMock()
    router.get_master_db = MagicMock()
    router.get_tenant_db = MagicMock()
    return router

@pytest.fixture
def tenant_middleware():
    """Fixture for tenant context middleware."""
    app = FastAPI()
    return TenantContextMiddleware(app=app, base_domains=["qualix.local", "qualix.com"])

@pytest.mark.asyncio
async def test_tenant_slug_extraction(tenant_middleware):
    """Test extraction of tenant slug from different hostname formats."""
    # Valid hostnames with tenant slugs
    assert tenant_middleware._extract_tenant_slug("tenant1.qualix.local") == "tenant1"
    assert tenant_middleware._extract_tenant_slug("corp-acme.qualix.com") == "corp-acme"
    assert tenant_middleware._extract_tenant_slug("tenant1.qualix.local:8000") == "tenant1"
    assert tenant_middleware._extract_tenant_slug("test-tenant.qualix.com:8080") == "test-tenant"
    
    # Invalid or missing tenant slugs
    assert tenant_middleware._extract_tenant_slug("qualix.local") is None
    assert tenant_middleware._extract_tenant_slug("www.example.com") is None
    assert tenant_middleware._extract_tenant_slug("") is None
    assert tenant_middleware._extract_tenant_slug(None) is None

@pytest.mark.asyncio
@patch("app.middleware.tenant_context.tenant_router")
async def test_tenant_lookup_success(mock_router, tenant_middleware):
    """Test successful tenant lookup and context setting."""
    # Mock the tenant data returned from the database
    mock_tenant = {
        "_id": "tenant-123",
        "slug": "acme",
        "db_name": "acme_qualix",
        "name": "ACME Corporation",
        "settings": {"theme": "dark"}
    }
    mock_router.get_tenant_by_slug.return_value = mock_tenant
    
    # Create a mock request with our test tenant
    mock_request = MagicMock(spec=Request)
    mock_request.url = MagicMock()
    mock_request.url.path = "/api/projects"
    mock_request.headers = Headers({"host": "acme.qualix.com"})
    mock_request.state = MagicMock()
    
    # Mock the next call handler
    mock_call_next = AsyncMock()
    mock_call_next.return_value = Response(content="Test response")
    
    # Execute the middleware
    await tenant_middleware.dispatch(mock_request, mock_call_next)
    
    # Verify tenant context was properly set in request state
    mock_router.get_tenant_by_slug.assert_called_once_with("acme")
    assert hasattr(mock_request.state, "tenant_info")
    assert mock_request.state.tenant_info["tenant_id"] == "tenant-123"
    assert mock_request.state.tenant_info["slug"] == "acme"
    assert mock_request.state.tenant_info["db_name"] == "acme_qualix"
    
    # Verify the next handler was called
    mock_call_next.assert_called_once_with(mock_request)

@pytest.mark.asyncio
@patch("app.middleware.tenant_context.tenant_router")
async def test_tenant_not_found(mock_router, tenant_middleware):
    """Test behavior when tenant is not found."""
    # Mock tenant not found
    mock_router.get_tenant_by_slug.return_value = None
    
    # Create a mock request with non-existent tenant
    mock_request = MagicMock(spec=Request)
    mock_request.url = MagicMock()
    mock_request.url.path = "/api/projects"
    mock_request.headers = Headers({"host": "nonexistent.qualix.com"})
    
    # Mock the next call handler
    mock_call_next = AsyncMock()
    
    # Execute the middleware
    response = await tenant_middleware.dispatch(mock_request, mock_call_next)
    
    # Verify tenant lookup was attempted
    mock_router.get_tenant_by_slug.assert_called_once_with("nonexistent")
    
    # Verify a 404 response was returned
    assert response.status_code == 404
    assert "Tenant 'nonexistent' not found" in response.body.decode()
    
    # Verify the next handler was NOT called
    mock_call_next.assert_not_called()

@pytest.mark.asyncio
@patch("app.middleware.tenant_context.tenant_router")
async def test_admin_routes_use_master_db(mock_router, tenant_middleware):
    """Test that admin routes bypass tenant lookup and use master DB."""
    # Create a mock request for an admin route
    mock_request = MagicMock(spec=Request)
    mock_request.url = MagicMock()
    mock_request.url.path = "/admin/users"
    mock_request.state = MagicMock()
    
    # Mock the next call handler
    mock_call_next = AsyncMock()
    mock_call_next.return_value = Response(content="Admin response")
    
    # Execute the middleware
    await tenant_middleware.dispatch(mock_request, mock_call_next)
    
    # Verify tenant lookup was NOT attempted
    mock_router.get_tenant_by_slug.assert_not_called()
    
    # Verify admin context was properly set
    assert mock_request.state.tenant_info["is_admin_route"] is True
    assert mock_request.state.tenant_info["db_name"] == "qualix"
    assert mock_request.state.tenant_info["tenant_id"] is None
    
    # Verify the next handler was called
    mock_call_next.assert_called_once_with(mock_request)

@pytest.mark.asyncio
@patch("app.middleware.tenant_context.tenant_router")
async def test_public_endpoints_bypass_tenant_check(mock_router, tenant_middleware):
    """Test that public endpoints bypass tenant checks."""
    # Create a mock request for a public endpoint
    mock_request = MagicMock(spec=Request)
    mock_request.url = MagicMock()
    mock_request.url.path = "/docs"
    
    # Mock the next call handler
    mock_call_next = AsyncMock()
    mock_call_next.return_value = Response(content="Public response")
    
    # Execute the middleware
    await tenant_middleware.dispatch(mock_request, mock_call_next)
    
    # Verify tenant lookup was NOT attempted
    mock_router.get_tenant_by_slug.assert_not_called()
    
    # Verify the next handler was called
    mock_call_next.assert_called_once_with(mock_request)

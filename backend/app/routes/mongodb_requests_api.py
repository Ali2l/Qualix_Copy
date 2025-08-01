"""Requests API routes using MongoDB."""

from typing import Optional
from fastapi import APIRouter, Request, Query
from ..services.mongodb_request_service import MongoDBRequestService
from ..services.mongodb_user_service import MongoDBUserService
from ..middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/api/v1/requests", tags=["requests"], redirect_slashes=False)

@router.get("")
async def get_requests(
    request: Request,
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = Query(None)
):
    """Get requests with optional filtering."""
    user = get_current_user(request)
    service = MongoDBRequestService()
    
    requests = await service.get_requests(
        tenant_id=user["tenant_id"],
        limit=limit,
        status_filter=status
    )
    
    return {
        "data": requests,
        "total": len(requests),
        "limit": limit
    }

@router.get("/counts")
async def get_request_counts(request: Request):
    """Get request counts by status."""
    user = get_current_user(request)
    service = MongoDBRequestService()
    
    counts = await service.get_request_counts(tenant_id=user["tenant_id"])
    
    return counts
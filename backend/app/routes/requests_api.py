"""Requests API routes."""

from typing import Optional
from fastapi import APIRouter, Depends, Request, Query
from ..services.request_service import RequestService
from ..middleware.auth_middleware import get_current_user
from ..middleware.authorization import RoleHierarchy

router = APIRouter(prefix="/api/v1/requests", tags=["requests"])


@router.get("/")
async def list_requests(
    request: Request,
    status: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """List requests with filtering and pagination."""
    user = get_current_user(request)
    service = RequestService()
    
    requests_data = await service.list_requests(
        tenant_id=user["tenant_id"],
        status_filter=status,
        limit=limit,
        offset=offset
    )
    
    return {
        "data": requests_data,
        "total": len(requests_data),
        "limit": limit,
        "offset": offset
    }


@router.get("/counts")
async def get_request_counts(request: Request):
    """Get request counts by status."""
    user = get_current_user(request)
    service = RequestService()
    
    return await service.get_request_counts(tenant_id=user["tenant_id"])


@router.put("/{request_id}/status")
async def update_request_status(
    request_id: str,
    request: Request,
    new_status: str = Query(..., regex="^(approved|rejected)$")
):
    """Update request status (approve/reject)."""
    user = get_current_user(request)
    service = RequestService()
    
    updated_request = await service.update_request_status(
        request_id=request_id,
        new_status=new_status,
        tenant_id=user["tenant_id"],
        user_id=user["uid"]
    )
    
    if not updated_request:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Request not found"
        )
    
    return updated_request


@router.patch("/{request_id}")
async def patch_request_status(
    request_id: str,
    request: Request,
    status: str = Query(..., regex="^(approved|rejected)$")
):
    """PATCH endpoint to update request status (approve/reject)."""
    user = get_current_user(request)
    service = RequestService()
    
    updated_request = await service.update_request_status(
        request_id=request_id,
        new_status=status,
        tenant_id=user["tenant_id"],
        user_id=user["uid"]
    )
    
    if not updated_request:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Request not found"
        )
    
    return {
        "data": updated_request,
        "message": f"Request {status} successfully"
    }
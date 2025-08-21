"""Test cases API routes using MongoDB."""

from typing import Optional
from fastapi import APIRouter, Request, Query
from ..services.mongodb_test_case_service import MongoDBTestCaseService
from ..middleware.auth_middleware import get_current_user
from ..middleware.authorization import require_permission, require_tenant_context

router = APIRouter(prefix="/api/v1/test-cases", tags=["test-cases"])

@router.get("/")
@require_permission("TESTCASE_READ")
@require_tenant_context
async def get_test_cases(
    request: Request,
    user_story_id: Optional[str] = Query(None),
    project_id: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=1000)
):
    """Get test cases with optional filtering."""
    user = get_current_user(request)
    service = MongoDBTestCaseService()
    
    test_cases = await service.get_test_cases(
        request=request,
        user_story_id=user_story_id,
        project_id=project_id,
        status=status,
        limit=limit
    )
    
    return {
        "data": {
            "testCases": test_cases,
            "total": len(test_cases),
            "page": 1,
            "limit": limit
        }
    }
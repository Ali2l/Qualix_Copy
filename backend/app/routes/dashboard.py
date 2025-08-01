"""Dashboard API routes."""

from typing import Optional
from fastapi import APIRouter, Depends, Request
from ..services.mongodb_dashboard_service import MongoDBDashboardService
from ..middleware.auth_middleware import get_current_user
from ..middleware.authorization import RoleHierarchy

router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])


@router.get("/stats")
async def get_dashboard_stats(
    request: Request,
    project_id: Optional[str] = None,
    release_id: Optional[str] = None
):
    """Get dashboard statistics."""
    user = get_current_user(request)
    service = MongoDBDashboardService()
    
    return await service.get_dashboard_stats(
        tenant_id=user["tenant_id"],
        project_id=project_id,
        release_id=release_id
    )


@router.get("/metrics")
async def get_dashboard_metrics(
    request: Request,
    project_id: Optional[str] = None,
    release: Optional[str] = None
):
    """Get comprehensive dashboard metrics with filtering."""
    try:
        user = get_current_user(request)
        service = MongoDBDashboardService()
        
        # Get tenant_id from user context
        tenant_id = user.get("tenant_id", "default_tenant")
        
        # Get all metrics in one call for better performance
        stats = await service.get_dashboard_stats(
            tenant_id=tenant_id,
            project_id=project_id,
            release_id=release
        )
        
        test_case_status = await service.get_test_case_status_data(
            tenant_id=tenant_id,
            project_id=project_id,
            release_id=release
        )
        
        approval_data = await service.get_approval_data(
            tenant_id=tenant_id,
            project_id=project_id,
            release_id=release
        )
        
        time_series = await service.get_time_series_data(
            tenant_id=tenant_id,
            days=14,
            project_id=project_id,
            release_id=release
        )
        
        return {
            "stats": stats,
            "charts": {
                "testCaseStatus": test_case_status,
                "approvalRate": approval_data,
                "timeSeries": time_series
            }
        }
    except Exception as e:
        # Return default empty data if there's an error
        return {
            "stats": {
                "totalProjects": 0,
                "rawUserStories": 0,
                "cleanedUserStories": 0,
                "generatedTestCases": 0,
                "validTestCases": 0,
                "invalidTestCases": 0,
                "sprintMappings": 0,
                "approvalRate": 0.0
            },
            "charts": {
                "testCaseStatus": [],
                "approvalRate": [
                    {"name": "Approved", "value": 0, "color": "#52c41a"},
                    {"name": "Unapproved", "value": 100, "color": "#ff4d4f"}
                ],
                "timeSeries": []
            }
        }


@router.get("/charts/test-case-status")
async def get_test_case_status_data(
    request: Request,
    project_id: Optional[str] = None,
    release_id: Optional[str] = None
):
    """Get test case status data for bar chart."""
    user = get_current_user(request)
    service = MongoDBDashboardService()
    
    return await service.get_test_case_status_data(
        tenant_id=user["tenant_id"],
        project_id=project_id,
        release_id=release_id
    )


@router.get("/charts/approval-rate")
async def get_approval_data(
    request: Request,
    project_id: Optional[str] = None,
    release_id: Optional[str] = None
):
    """Get approval rate data for pie chart."""
    user = get_current_user(request)
    service = MongoDBDashboardService()
    
    return await service.get_approval_data(
        tenant_id=user["tenant_id"],
        project_id=project_id,
        release_id=release_id
    )


@router.get("/charts/time-series")
async def get_time_series_data(
    request: Request,
    days: int = 14,
    project_id: Optional[str] = None,
    release_id: Optional[str] = None
):
    """Get time series data for line chart."""
    user = get_current_user(request)
    service = MongoDBDashboardService()
    
    return await service.get_time_series_data(
        tenant_id=user["tenant_id"],
        days=days,
        project_id=project_id,
        release_id=release_id
    )


@router.get("/releases")
async def get_available_releases(
    request: Request,
    project_id: Optional[str] = None
):
    """Get available releases for filtering."""
    user = get_current_user(request)
    service = MongoDBDashboardService()
    
    releases = await service.get_available_releases(
        tenant_id=user["tenant_id"],
        project_id=project_id
    )
    
    return {"releases": releases}
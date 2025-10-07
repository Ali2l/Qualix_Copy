"""
Admin Dashboard routes for cross-tenant analytics and metrics.

Provides Super Admin endpoints to view dashboard metrics across all tenants
or for specific tenants, plus tenant management for dropdown selection.
"""

from typing import Dict, Any, List, Optional
import logging
from fastapi import APIRouter, HTTPException, Request, status, Query
from fastapi.responses import JSONResponse

from ..middleware.auth_middleware import get_current_user, require_role
from ..services.mongodb_admin_dashboard_service import MongoDBAdminDashboardService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/admin/dashboard", tags=["admin-dashboard"])


@router.get("/tenants")
@require_role("super_admin")
async def get_tenants_for_dropdown(request: Request):
    """
    Get all tenants for admin dashboard dropdown selection.
    
    Returns:
        Dictionary containing list of tenants with basic info
        
    Raises:
        HTTPException: If user lacks permissions or operation fails
    """
    try:
        service = MongoDBAdminDashboardService()
        tenants = await service.get_all_tenants()
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"tenants": tenants}
        )
        
    except Exception as e:
        logger.error(f"Failed to get tenants for dropdown: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve tenants"
        )


@router.get("/metrics")
@require_role("super_admin")
async def get_admin_dashboard_metrics(
    request: Request,
    tenant_slug: Optional[str] = Query(None, description="Tenant slug for filtering. If not provided, returns aggregated data from all tenants"),
    project_id: Optional[str] = Query("all", description="Project ID for filtering"),
    release_id: Optional[str] = Query("all", description="Release ID for filtering")
):
    """
    Get comprehensive dashboard metrics for admin dashboard.
    
    When no tenant is selected (tenant_slug=None), returns aggregated data from all tenants.
    When a tenant is selected, returns data specific to that tenant.
    
    Args:
        tenant_slug: Optional tenant slug for filtering
        project_id: Optional project ID for filtering
        release_id: Optional release ID for filtering
        
    Returns:
        Dictionary with stats and charts data
        
    Raises:
        HTTPException: If user lacks permissions or operation fails
    """
    try:
        service = MongoDBAdminDashboardService()
        
        # Normalize query parameters
        if project_id == "all":
            project_id = None
        if release_id == "all":
            release_id = None
        
        # Get stats based on whether tenant is selected
        if tenant_slug:
            # Get tenant-specific data
            stats = await service.get_tenant_dashboard_stats(
                tenant_slug=tenant_slug,
                project_id=project_id,
                release_id=release_id
            )
            
            # Get tenant-specific chart data
            test_case_status = await service.get_tenant_chart_data(
                tenant_slug=tenant_slug,
                chart_type="testCaseStatus",
                project_id=project_id,
                release_id=release_id
            )
            
            approval_rate = await service.get_tenant_chart_data(
                tenant_slug=tenant_slug,
                chart_type="approvalRate",
                project_id=project_id,
                release_id=release_id
            )
            
            time_series = await service.get_tenant_chart_data(
                tenant_slug=tenant_slug,
                chart_type="timeSeries",
                project_id=project_id,
                release_id=release_id,
                days=14
            )
            
        else:
            # Get aggregated data from all tenants
            stats = await service.get_aggregated_dashboard_stats(
                project_id=project_id,
                release_id=release_id
            )
            
            # Get aggregated chart data
            test_case_status = await service.get_aggregated_chart_data(
                chart_type="testCaseStatus",
                project_id=project_id,
                release_id=release_id
            )
            
            approval_rate = await service.get_aggregated_chart_data(
                chart_type="approvalRate",
                project_id=project_id,
                release_id=release_id
            )
            
            time_series = await service.get_aggregated_chart_data(
                chart_type="timeSeries",
                project_id=project_id,
                release_id=release_id,
                days=14
            )
        
        response_data = {
            "stats": stats,
            "charts": {
                "testCaseStatus": test_case_status,
                "approvalRate": approval_rate,
                "timeSeries": time_series
            }
        }
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=response_data
        )
        
    except Exception as e:
        logger.error(f"Failed to get admin dashboard metrics: {e}")
        # Return empty data structure on error to avoid frontend crashes
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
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
        )


@router.get("/stats")
@require_role("super_admin")
async def get_admin_dashboard_stats(
    request: Request,
    tenant_slug: Optional[str] = Query(None, description="Tenant slug for filtering"),
    project_id: Optional[str] = Query("all", description="Project ID for filtering"),
    release_id: Optional[str] = Query("all", description="Release ID for filtering")
):
    """
    Get dashboard statistics only (without chart data).
    
    Args:
        tenant_slug: Optional tenant slug for filtering
        project_id: Optional project ID for filtering
        release_id: Optional release ID for filtering
        
    Returns:
        Dictionary with statistics
        
    Raises:
        HTTPException: If user lacks permissions or operation fails
    """
    try:
        service = MongoDBAdminDashboardService()
        
        # Normalize query parameters
        if project_id == "all":
            project_id = None
        if release_id == "all":
            release_id = None
        
        if tenant_slug:
            stats = await service.get_tenant_dashboard_stats(
                tenant_slug=tenant_slug,
                project_id=project_id,
                release_id=release_id
            )
        else:
            stats = await service.get_aggregated_dashboard_stats(
                project_id=project_id,
                release_id=release_id
            )
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"stats": stats}
        )
        
    except Exception as e:
        logger.error(f"Failed to get admin dashboard stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve dashboard statistics"
        )


@router.get("/charts/{chart_type}")
@require_role("super_admin")
async def get_admin_dashboard_chart_data(
    request: Request,
    chart_type: str,
    tenant_slug: Optional[str] = Query(None, description="Tenant slug for filtering"),
    project_id: Optional[str] = Query("all", description="Project ID for filtering"),
    release_id: Optional[str] = Query("all", description="Release ID for filtering"),
    days: int = Query(14, description="Number of days for time series data")
):
    """
    Get specific chart data for admin dashboard.
    
    Args:
        chart_type: Type of chart (testCaseStatus, approvalRate, timeSeries)
        tenant_slug: Optional tenant slug for filtering
        project_id: Optional project ID for filtering
        release_id: Optional release ID for filtering
        days: Number of days for time series data
        
    Returns:
        List of chart data points
        
    Raises:
        HTTPException: If chart type is invalid or operation fails
    """
    try:
        # Validate chart type
        valid_chart_types = ["testCaseStatus", "approvalRate", "timeSeries"]
        if chart_type not in valid_chart_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid chart type. Must be one of: {', '.join(valid_chart_types)}"
            )
        
        service = MongoDBAdminDashboardService()
        
        # Normalize query parameters
        if project_id == "all":
            project_id = None
        if release_id == "all":
            release_id = None
        
        if tenant_slug:
            chart_data = await service.get_tenant_chart_data(
                tenant_slug=tenant_slug,
                chart_type=chart_type,
                project_id=project_id,
                release_id=release_id,
                days=days
            )
        else:
            chart_data = await service.get_aggregated_chart_data(
                chart_type=chart_type,
                project_id=project_id,
                release_id=release_id,
                days=days
            )
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"data": chart_data}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get chart data for {chart_type}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve chart data for {chart_type}"
        )


@router.get("/projects")
@require_role("super_admin")
async def get_admin_dashboard_projects(
    request: Request,
    tenant_slug: Optional[str] = Query(None, description="Tenant slug for filtering")
):
    """
    Get available projects for admin dashboard filtering.
    
    When no tenant is selected, returns projects from all tenants.
    When a tenant is selected, returns projects for that specific tenant.
    
    Args:
        tenant_slug: Optional tenant slug for filtering
        
    Returns:
        Dictionary with list of projects
        
    Raises:
        HTTPException: If user lacks permissions or operation fails
    """
    try:
        dashboard_service = MongoDBAdminDashboardService()
        projects = await dashboard_service.get_projects_for_dropdown(tenant_slug)
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"projects": projects}
        )
        
    except Exception as e:
        logger.error(f"Failed to get admin dashboard projects: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve projects"
        )


@router.get("/releases")
@require_role("super_admin")
async def get_admin_dashboard_releases(
    request: Request,
    tenant_slug: Optional[str] = Query(None, description="Tenant slug for filtering"),
    project_id: Optional[str] = Query("all", description="Project ID for filtering")
):
    """
    Get available releases for admin dashboard filtering.
    
    Args:
        tenant_slug: Optional tenant slug for filtering
        project_id: Optional project ID for filtering
        
    Returns:
        Dictionary with list of releases
        
    Raises:
        HTTPException: If user lacks permissions or operation fails
    """
    try:
        # For now, return a basic structure since release filtering
        # is handled by the existing ReleaseSelect component
        releases = [
            {"id": "all", "name": "All Releases"}
        ]
        
        # TODO: Implement actual release fetching based on tenant_slug and project_id
        # This would require extending the service to fetch releases
        # from either all tenants or a specific tenant/project combination
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"releases": releases}
        )
        
    except Exception as e:
        logger.error(f"Failed to get admin dashboard releases: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve releases"
        )


@router.get("/charts/ai-model-usage")
@require_role("super_admin")
async def get_ai_model_usage_chart(
    request: Request,
    tenant_slug: Optional[str] = Query(None, description="Tenant slug for filtering"),
    project_id: Optional[str] = Query("all", description="Project ID for filtering")
):
    """
    Get AI model usage statistics for dashboard chart.
    
    Args:
        tenant_slug: Optional tenant slug for filtering
        project_id: Optional project ID for filtering
        
    Returns:
        List of AI model usage data
    """
    try:
        service = MongoDBAdminDashboardService()
        
        if project_id == "all":
            project_id = None
        
        chart_data = await service.get_ai_model_usage_chart(tenant_slug, project_id)
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"data": chart_data}
        )
        
    except Exception as e:
        logger.error(f"Failed to get AI model usage chart: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve AI model usage data"
        )


@router.get("/charts/tenant-activity")
@require_role("super_admin")
async def get_tenant_activity_chart(
    request: Request,
    project_id: Optional[str] = Query("all", description="Project ID for filtering")
):
    """
    Get tenant activity comparison chart data.
    
    Args:
        project_id: Optional project ID for filtering
        
    Returns:
        List of tenant activity data
    """
    try:
        service = MongoDBAdminDashboardService()
        
        if project_id == "all":
            project_id = None
        
        chart_data = await service.get_tenant_activity_chart(project_id)
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"data": chart_data}
        )
        
    except Exception as e:
        logger.error(f"Failed to get tenant activity chart: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve tenant activity data"
        )


@router.get("/charts/ai-success-rate")
@require_role("super_admin")
async def get_ai_success_rate_chart(
    request: Request,
    tenant_slug: Optional[str] = Query(None, description="Tenant slug for filtering"),
    project_id: Optional[str] = Query("all", description="Project ID for filtering")
):
    """
    Get AI generation success rate chart data.
    
    Args:
        tenant_slug: Optional tenant slug for filtering
        project_id: Optional project ID for filtering
        
    Returns:
        Success/failure rate data
    """
    try:
        service = MongoDBAdminDashboardService()
        
        if project_id == "all":
            project_id = None
        
        chart_data = await service.get_ai_success_rate_chart(tenant_slug, project_id)
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"data": chart_data}
        )
        
    except Exception as e:
        logger.error(f"Failed to get AI success rate chart: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve AI success rate data"
        )


@router.get("/charts/project-summaries-status")
@require_role("super_admin")
async def get_project_summaries_status_chart(
    request: Request,
    tenant_slug: Optional[str] = Query(None, description="Tenant slug for filtering"),
    project_id: Optional[str] = Query("all", description="Project ID for filtering")
):
    """
    Get project summaries status breakdown chart data.
    
    Args:
        tenant_slug: Optional tenant slug for filtering
        project_id: Optional project ID for filtering
        
    Returns:
        Summary status breakdown data
    """
    try:
        service = MongoDBAdminDashboardService()
        
        if project_id == "all":
            project_id = None
        
        chart_data = await service.get_project_summaries_status_chart(tenant_slug, project_id)
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"data": chart_data}
        )
        
    except Exception as e:
        logger.error(f"Failed to get project summaries status chart: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve project summaries status data"
        )


@router.get("/charts/test-case-validation")
@require_role("super_admin")
async def get_test_case_validation_chart(
    request: Request,
    tenant_slug: Optional[str] = Query(None, description="Tenant slug for filtering"),
    project_id: Optional[str] = Query("all", description="Project ID for filtering")
):
    """
    Get test case validation status chart data.
    
    Args:
        tenant_slug: Optional tenant slug for filtering
        project_id: Optional project ID for filtering
        
    Returns:
        Test case validation status data
    """
    try:
        service = MongoDBAdminDashboardService()
        
        if project_id == "all":
            project_id = None
        
        chart_data = await service.get_test_case_validation_chart(tenant_slug, project_id)
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"data": chart_data}
        )
        
    except Exception as e:
        logger.error(f"Failed to get test case validation chart: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve test case validation data"
        )

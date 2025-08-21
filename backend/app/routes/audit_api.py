"""
Audit Log API Routes
Provides endpoints for retrieving and exporting audit/activity logs.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from app.auth.dependencies import require_auth, require_roles
from app.services.mongodb_activity_log_service import MongoDBActivityLogService
from app.db.tenant_router import get_tenant_db_from_request
import csv
import io

router = APIRouter(prefix="/api/v1/audit", tags=["audit"])


@router.get("/logs")
async def get_activity_logs(
    request: Request,
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of logs to return"),
    offset: int = Query(0, ge=0, description="Number of logs to skip"),
    actor_id: Optional[str] = Query(None, description="Filter by actor ID"),
    action: Optional[str] = Query(None, description="Filter by action (supports wildcards like 'user.*')"),
    entity_type: Optional[str] = Query(None, description="Filter by entity type"),
    start_date: Optional[datetime] = Query(None, description="Filter by start date (ISO format)"),
    end_date: Optional[datetime] = Query(None, description="Filter by end date (ISO format)"),
    current_user: dict = Depends(require_roles(["tenant_admin", "super_admin"]))
) -> Dict[str, Any]:
    """
    Retrieve activity logs with filtering and pagination.
    Only accessible to tenant admins and super admins.
    
    **Query Parameters:**
    - **limit**: Maximum number of logs to return (1-1000, default 100)
    - **offset**: Number of logs to skip for pagination (default 0)
    - **actor_id**: Filter by the ID of the user who performed the action
    - **action**: Filter by action type (supports wildcards like 'user.*' for all user actions)
    - **entity_type**: Filter by the type of entity affected (user, test_case, settings, etc.)
    - **start_date**: Filter logs from this date onwards (ISO format)
    - **end_date**: Filter logs up to this date (ISO format)
    
    **Returns:**
    - Paginated activity logs with metadata
    """
    try:
        # Get tenant database
        tenant_db = await get_tenant_db_from_request(request)
        tenant_id = request.state.tenant_info["tenant_id"]
        
        # Initialize audit service
        audit_service = MongoDBActivityLogService(tenant_db)
        
        # Retrieve logs with filters
        result = await audit_service.get_activity_logs(
            tenant_id=tenant_id,
            limit=limit,
            offset=offset,
            actor_id=actor_id,
            action_filter=action,
            entity_type_filter=entity_type,
            start_date=start_date,
            end_date=end_date
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve activity logs: {str(e)}")


@router.get("/stats")
async def get_activity_stats(
    request: Request,
    start_date: Optional[datetime] = Query(None, description="Start date for statistics"),
    end_date: Optional[datetime] = Query(None, description="End date for statistics"),
    current_user: dict = Depends(require_roles(["tenant_admin", "super_admin"]))
) -> Dict[str, Any]:
    """
    Get activity statistics for dashboard display.
    Only accessible to tenant admins and super admins.
    
    **Query Parameters:**
    - **start_date**: Start date for statistics calculation (ISO format)
    - **end_date**: End date for statistics calculation (ISO format)
    
    **Returns:**
    - Activity statistics including total activities and breakdown by category
    """
    try:
        # Get tenant database
        tenant_db = await get_tenant_db_from_request(request)
        tenant_id = request.state.tenant_info["tenant_id"]
        
        # Initialize audit service
        audit_service = MongoDBActivityLogService(tenant_db)
        
        # Get statistics
        stats = await audit_service.get_activity_stats(
            tenant_id=tenant_id,
            start_date=start_date,
            end_date=end_date
        )
        
        return stats
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve activity stats: {str(e)}")


@router.get("/export")
async def export_activity_logs(
    request: Request,
    format: str = Query("csv", regex="^(csv)$", description="Export format (currently only CSV)"),
    actor_id: Optional[str] = Query(None, description="Filter by actor ID"),
    action: Optional[str] = Query(None, description="Filter by action"),
    entity_type: Optional[str] = Query(None, description="Filter by entity type"),
    start_date: Optional[datetime] = Query(None, description="Filter by start date"),
    end_date: Optional[datetime] = Query(None, description="Filter by end date"),
    current_user: dict = Depends(require_roles(["tenant_admin", "super_admin"]))
):
    """
    Export activity logs to CSV format.
    Only accessible to tenant admins and super admins.
    
    **Query Parameters:**
    - **format**: Export format (currently only 'csv' is supported)
    - **actor_id**: Filter by the ID of the user who performed the action
    - **action**: Filter by action type
    - **entity_type**: Filter by the type of entity affected
    - **start_date**: Filter logs from this date onwards (ISO format)
    - **end_date**: Filter logs up to this date (ISO format)
    
    **Returns:**
    - CSV file containing the filtered activity logs
    """
    try:
        # Get tenant database
        tenant_db = await get_tenant_db_from_request(request)
        tenant_id = request.state.tenant_info["tenant_id"]
        
        # Initialize audit service
        audit_service = MongoDBActivityLogService(tenant_db)
        
        # Get logs for export
        logs = await audit_service.export_activity_logs(
            tenant_id=tenant_id,
            start_date=start_date,
            end_date=end_date,
            actor_id=actor_id,
            action_filter=action,
            entity_type_filter=entity_type
        )
        
        if format == "csv":
            return _generate_csv_response(logs, request.state.tenant_info.get("tenant_name", "tenant"))
        
        raise HTTPException(status_code=400, detail=f"Unsupported export format: {format}")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export activity logs: {str(e)}")


@router.get("/actions")
async def get_available_actions(
    current_user: dict = Depends(require_roles(["tenant_admin", "super_admin"]))
) -> List[str]:
    """
    Get list of available action types for filtering.
    Only accessible to tenant admins and super admins.
    
    **Returns:**
    - List of available action types that can be used for filtering
    """
    try:
        # Return predefined action categories
        actions = [
            "user.create",
            "user.update", 
            "user.delete",
            "testcase.generate",
            "testcase.approve",
            "testcase.create",
            "testcase.update",
            "testcase.delete",
            "settings.update",
            "settings.delete",
            "integration.connect",
            "integration.update",
            "integration.disconnect",
            "tenant.create",
            "tenant.update",
            "tenant.delete",
            "auth.login",
            "auth.logout",
            "auth.password_change"
        ]
        
        return sorted(actions)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get available actions: {str(e)}")


@router.get("/entity-types")
async def get_available_entity_types(
    current_user: dict = Depends(require_roles(["tenant_admin", "super_admin"]))
) -> List[str]:
    """
    Get list of available entity types for filtering.
    Only accessible to tenant admins and super admins.
    
    **Returns:**
    - List of available entity types that can be used for filtering
    """
    try:
        # Return predefined entity types
        entity_types = [
            "user",
            "test_case",
            "settings",
            "integration",
            "tenant",
            "auth"
        ]
        
        return sorted(entity_types)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get available entity types: {str(e)}")


def _generate_csv_response(logs: List[Dict[str, Any]], tenant_name: str) -> Response:
    """
    Generate CSV response from logs data.
    
    Args:
        logs: List of flattened log entries
        tenant_name: Name of the tenant for filename
        
    Returns:
        FastAPI Response with CSV content
    """
    # Create CSV content
    output = io.StringIO()
    
    if logs:
        # Define CSV headers
        headers = [
            "timestamp",
            "actor_email", 
            "actor_role",
            "action",
            "entity_type",
            "entity_id",
            "ip_address",
            "user_agent",
            "metadata"
        ]
        
        writer = csv.DictWriter(output, fieldnames=headers)
        writer.writeheader()
        
        # Write log entries
        for log in logs:
            writer.writerow(log)
    else:
        # Empty CSV with headers only
        writer = csv.writer(output)
        writer.writerow([
            "timestamp",
            "actor_email",
            "actor_role", 
            "action",
            "entity_type",
            "entity_id",
            "ip_address",
            "user_agent",
            "metadata"
        ])
    
    csv_content = output.getvalue()
    output.close()
    
    # Generate filename with current date
    current_date = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"activity_logs_{tenant_name}_{current_date}.csv"
    
    # Return CSV response
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )

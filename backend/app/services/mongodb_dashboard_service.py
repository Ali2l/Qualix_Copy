"""Dashboard analytics service using MongoDB."""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from fastapi import HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorDatabase
import logging
from ..db.tenant_router import tenant_router

logger = logging.getLogger(__name__)

class MongoDBDashboardService:
    """Service for dashboard analytics and metrics using MongoDB (DB-per-tenant via request.state.db)."""
    
    def __init__(self):
        """Initialize the dashboard service."""
        self._db: Optional[AsyncIOMotorDatabase] = None
    
    async def _get_db_from_request(self, request: Request) -> AsyncIOMotorDatabase:
        """Get tenant database instance from request."""
        # Use centralized tenant router to ensure consistent behavior and better errors
        return await tenant_router.get_tenant_db_from_request(request)
    
    async def get_dashboard_stats(
        self, 
        request: Request,
        project_id: Optional[str] = None,
        release_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get dashboard statistics for a tenant with optional project and release filtering.
        
        Args:
            request: Request object (tenant DB via request.state.db; no tenant_id needed)
            project_id: Optional project ID filter
            release_id: Optional release ID filter
            
        Returns:
            Dictionary containing dashboard statistics
        """
        try:
            db = await self._get_db_from_request(request)
            stats = {}
            tenant_slug = getattr(getattr(request.state, "tenant_info", {}), "get", lambda *_: None)("slug") if hasattr(request.state, "tenant_info") else None
            logging.info(
                f"[DashboardStats] tenant={tenant_slug} db={getattr(db, 'name', '?')} project_id={project_id} release_id={release_id}"
            )
            
            # Build base query filter - no tenant_id needed with DB-per-tenant
            base_filter = {}
            
            # Get project statistics
            project_filter = base_filter.copy()
            if project_id and project_id != "all":
                project_filter["_id"] = project_id
            
            stats["totalProjects"] = await db.projects.count_documents(project_filter)
            
            # Get user stories statistics
            stories_filter = base_filter.copy()
            if project_id and project_id != "all":
                stories_filter["project_id"] = project_id
            if release_id and release_id != "all":
                stories_filter["release"] = release_id
            
            # Count raw issues from JIRA (excluding epics)
            raw_issues_filter = {**stories_filter, "jira_issue_type": {"$ne": "Epic"}}
            stats["rawUserStories"] = await db.raw_all_issues.count_documents(raw_issues_filter)
            
            # Count cleaned stories (those with cleaned_story field)
            cleaned_filter = {**raw_issues_filter, "cleaned_story": {"$exists": True, "$ne": ""}}
            stats["cleanedUserStories"] = await db.raw_all_issues.count_documents(cleaned_filter)
            
            # Get test cases statistics
            testcases_filter = base_filter.copy()
            if project_id and project_id != "all":
                testcases_filter["project_id"] = project_id
            if release_id and release_id != "all":
                testcases_filter["release"] = release_id
            
            stats["generatedTestCases"] = await db.generated_testcases.count_documents(testcases_filter)
            
            # Count valid test cases
            valid_filter = {**testcases_filter, "status": "valid"}
            stats["validTestCases"] = await db.generated_testcases.count_documents(valid_filter)
            stats["invalidTestCases"] = stats["generatedTestCases"] - stats["validTestCases"]
            
            # Count approved test cases and calculate approval rate
            approved_filter = {**testcases_filter, "approved": True}
            approved_count = await db.generated_testcases.count_documents(approved_filter)
            logging.info(f"[ApprovalData] approved_count={approved_count}")
            
            if stats["generatedTestCases"] > 0:
                stats["approvalRate"] = round((approved_count / stats["generatedTestCases"]) * 100, 2)
            else:
                stats["approvalRate"] = 0.0
            
            # Get sprint mappings count
            sprints_filter = base_filter.copy()
            if project_id and project_id != "all":
                sprints_filter["project_id"] = project_id
            if release_id and release_id != "all":
                sprints_filter["release"] = release_id
            
            stats["sprintMappings"] = await db.sprint_mappings.count_documents(sprints_filter)
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get dashboard stats: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get dashboard stats: {str(e)}"
            )
    
    async def get_test_case_status_data(
        self, 
        request: Request,
        project_id: Optional[str] = None,
        release_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get test case status data for charts with optional filtering."""
        try:
            db = await self._get_db_from_request(request)
            
            # Build query filter - no tenant_id needed with DB-per-tenant
            match_filter = {}
            if project_id and project_id != "all":
                match_filter["project_id"] = project_id
            if release_id and release_id != "all":
                match_filter["release"] = release_id
            logging.info(f"[TestCaseStatus] db={getattr(db, 'name', '?')} match_filter={match_filter}")
            
            # Aggregation pipeline to group by project and count valid/invalid
            pipeline = [
                {"$match": match_filter},
                {
                    "$group": {
                        "_id": "$project_id",
                        "valid": {
                            "$sum": {
                                "$cond": [{"$eq": ["$status", "valid"]}, 1, 0]
                            }
                        },
                        "invalid": {
                            "$sum": {
                                "$cond": [{"$ne": ["$status", "valid"]}, 1, 0]
                            }
                        }
                    }
                },
                {"$limit": 6}  # Top 6 projects
            ]
            
            cursor = db.generated_testcases.aggregate(pipeline)
            project_stats = await cursor.to_list(length=None)
            
            # Get project names and format chart data
            chart_data = []
            for stat in project_stats:
                project_id_key = stat["_id"]
                
                # Get project name
                try:
                    project = await db.projects.find_one({"_id": project_id_key})
                    project_name = project.get("name", f"Project {project_id_key[:8]}") if project else f"Project {project_id_key[:8]}"
                except:
                    project_name = f"Project {project_id_key[:8]}"
                
                chart_data.append({
                    "name": project_name,
                    "valid": stat["valid"],
                    "invalid": stat["invalid"]
                })
            
            return chart_data
            
        except Exception as e:
            logger.error(f"Failed to get test case status data: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get test case status data: {str(e)}"
            )
    
    async def get_approval_data(
        self, 
        request: Request,
        project_id: Optional[str] = None,
        release_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get approval rate data for pie chart with optional filtering."""
        try:
            db = await self._get_db_from_request(request)
            
            # Build query filter - no tenant_id needed with DB-per-tenant
            match_filter = {}
            if project_id and project_id != "all":
                match_filter["project_id"] = project_id
            if release_id and release_id != "all":
                match_filter["release"] = release_id
            
            # Get total count and approved count
            total_count = await db.generated_testcases.count_documents(match_filter)
            logging.info(
                f"[ApprovalData] db={getattr(db, 'name', '?')} match_filter={match_filter} total={total_count}"
            )
            
            if total_count == 0:
                return [
                    {"name": "Approved", "value": 0, "color": "#52c41a"},
                    {"name": "Unapproved", "value": 100, "color": "#ff4d4f"}
                ]
            
            approved_filter = {**match_filter, "approved": True}
            approved_count = await db.generated_testcases.count_documents(approved_filter)
            
            approved_percentage = (approved_count / total_count) * 100
            unapproved_percentage = 100 - approved_percentage
            
            return [
                {"name": "Approved", "value": round(approved_percentage, 2), "color": "#52c41a"},
                {"name": "Unapproved", "value": round(unapproved_percentage, 2), "color": "#ff4d4f"}
            ]
            
        except Exception as e:
            logger.error(f"Failed to get approval data: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get approval data: {str(e)}"
            )
    
    async def get_time_series_data(
        self, 
        request: Request, 
        days: int = 14,
        project_id: Optional[str] = None,
        release_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get time series data for test cases generated over time with optional filtering."""
        try:
            db = await self._get_db_from_request(request)
            
            # Calculate date range
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days)
            logging.info(
                f"[TimeSeries] db={getattr(db, 'name', '?')} days={days} project_id={project_id} release_id={release_id} range={start_date.isoformat()}..{end_date.isoformat()}"
            )
            
            # Build query filter - no tenant_id needed with DB-per-tenant
            match_filter = {
                "created_at": {
                    "$gte": start_date.isoformat() + 'Z',
                    "$lte": end_date.isoformat() + 'Z'
                }
            }
            
            if project_id and project_id != "all":
                match_filter["project_id"] = project_id
            if release_id and release_id != "all":
                match_filter["release"] = release_id
            
            # Aggregation pipeline to group by date
            pipeline = [
                {"$match": match_filter},
                {
                    "$group": {
                        "_id": {
                            "$dateToString": {
                                "format": "%Y-%m-%d",
                                "date": {
                                    "$dateFromString": {
                                        "dateString": "$created_at"
                                    }
                                }
                            }
                        },
                        "count": {"$sum": 1}
                    }
                },
                {"$sort": {"_id": 1}}
            ]
            
            cursor = db.generated_testcases.aggregate(pipeline)
            date_counts_raw = await cursor.to_list(length=None)
            
            # Convert to dictionary for easy lookup
            date_counts = {item["_id"]: item["count"] for item in date_counts_raw}
            
            # Generate complete date range with zeros for missing dates
            chart_data = []
            current_date = start_date
            
            while current_date <= end_date:
                date_key = current_date.strftime('%Y-%m-%d')
                count = date_counts.get(date_key, 0)
                
                chart_data.append({
                    "date": date_key,
                    "testCases": count
                })
                
                current_date += timedelta(days=1)
            
            return chart_data
            
        except Exception as e:
            logger.error(f"Failed to get time series data: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get time series data: {str(e)}"
            )
    
    async def get_available_releases(self, request: Request, project_id: Optional[str] = None) -> List[str]:
        """Get available releases for filtering."""
        try:
            db = await self._get_db_from_request(request)
            releases = set()
            
            # Build query filter - no tenant_id needed with DB-per-tenant
            base_filter = {}
            if project_id and project_id != "all":
                base_filter["project_id"] = project_id
            logging.info(f"[AvailableReleases] db={getattr(db, 'name', '?')} base_filter={base_filter}")
            
            # Get releases from JIRA issues (excluding epics)
            raw_issues_filter = {**base_filter, "jira_issue_type": {"$ne": "Epic"}}
            stories_cursor = db.raw_all_issues.find(
                raw_issues_filter, 
                {"release": 1}
            )
            
            async for story in stories_cursor:
                release = story.get("release")
                if release:
                    releases.add(release)
            
            # Get releases from test cases
            testcases_cursor = db.generated_testcases.find(
                base_filter,
                {"release": 1}
            )
            
            async for testcase in testcases_cursor:
                release = testcase.get("release")
                if release:
                    releases.add(release)
            
            return sorted(list(releases))
            
        except Exception as e:
            logger.error(f"Failed to get available releases: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get available releases: {str(e)}"
            )
"""
Admin Dashboard Service for cross-tenant analytics and metrics.

This service provides dashboard metrics that can work across multiple tenant databases
or for a specific tenant, used by super admins for system-wide oversight.
"""

from typing import Dict, Any, List, Optional
import logging
from datetime import datetime, timedelta
from fastapi import Request
from ..db.tenant_router import get_tenant_db_from_request, get_master_db, tenant_router

logger = logging.getLogger(__name__)


class MongoDBAdminDashboardService:
    """Service for admin dashboard metrics across tenant databases."""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    async def get_all_tenants(self) -> List[Dict[str, Any]]:
        """
        Get all tenants from master database for dropdown selection.
        
        Returns:
            List of tenants with id, name, slug, and status
        """
        try:
            master_db = await get_master_db()
            tenants_col = master_db["tenants"]
            
            tenants = []
            async for tenant_doc in tenants_col.find(
                {"status": {"$ne": "deleted"}}, 
                {"name": 1, "slug": 1, "status": 1, "db_name": 1}
            ).sort("name", 1):
                # Handle ObjectId format for tenant _id
                tenant_id = str(tenant_doc["_id"])
                
                tenants.append({
                    "id": tenant_id,
                    "name": tenant_doc.get("name", ""),
                    "slug": tenant_doc.get("slug", ""),
                    "status": tenant_doc.get("status", "active"),
                    "db_name": tenant_doc.get("db_name", "")
                })
            
            self.logger.info(f"Retrieved {len(tenants)} active tenants from master database")
            return tenants
        except Exception as e:
            self.logger.error(f"Error fetching tenants from master database: {e}")
            return []

    async def get_aggregated_dashboard_stats(
        self,
        project_id: Optional[str] = None,
        release_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get aggregated dashboard statistics from all tenant databases.
        
        Args:
            project_id: Optional project filter (applied per tenant)
            release_id: Optional release filter (applied per tenant)
            
        Returns:
            Dictionary with aggregated stats across all tenants
        """
        try:
            # Get all active tenants
            tenants = await self.get_all_tenants()
            
            # Initialize aggregated stats with new metrics
            aggregated_stats = {
                "totalTenants": len(tenants),
                "totalProjects": 0,
                "totalUserStories": 0,
                "generatedTestCases": 0,
                "testCaseValidationRate": 0.0,
                "aiGenerationJobs": 0,
                "projectSummaries": 0,
                "summaryApprovalRate": 0.0
            }
            
            total_validated = 0
            total_test_cases = 0
            total_approved_summaries = 0
            total_summaries = 0
            
            for tenant in tenants:
                if tenant["status"] != "active":
                    continue
                    
                try:
                    # Get tenant database
                    tenant_db = tenant_router.get_tenant_db(tenant["db_name"])
                    if tenant_db is None:
                        self.logger.warning(f"Could not connect to database for tenant {tenant['slug']}")
                        continue
                        
                    self.logger.debug(f"Processing tenant {tenant['slug']} with database {tenant['db_name']}")
                    
                    # Get stats for this tenant with new metrics
                    tenant_stats = await self._get_tenant_stats_new(
                        tenant_db, project_id, release_id
                    )
                    
                    # Aggregate the stats
                    aggregated_stats["totalProjects"] += tenant_stats.get("totalProjects", 0)
                    aggregated_stats["totalUserStories"] += tenant_stats.get("totalUserStories", 0)
                    aggregated_stats["generatedTestCases"] += tenant_stats.get("generatedTestCases", 0)
                    aggregated_stats["aiGenerationJobs"] += tenant_stats.get("aiGenerationJobs", 0)
                    aggregated_stats["projectSummaries"] += tenant_stats.get("projectSummaries", 0)
                    
                    # Track validation rate calculation
                    tenant_validated = tenant_stats.get("validatedTestCases", 0)
                    tenant_test_cases = tenant_stats.get("generatedTestCases", 0)
                    total_validated += tenant_validated
                    total_test_cases += tenant_test_cases
                    
                    # Track summary approval rate
                    tenant_approved_summaries = tenant_stats.get("approvedSummaries", 0)
                    tenant_summaries = tenant_stats.get("projectSummaries", 0)
                    total_approved_summaries += tenant_approved_summaries
                    total_summaries += tenant_summaries
                    
                except Exception as e:
                    self.logger.warning(f"Error processing tenant {tenant['slug']}: {e}")
                    continue
            
            # Calculate overall validation rate
            if total_test_cases > 0:
                aggregated_stats["testCaseValidationRate"] = round((total_validated / total_test_cases) * 100, 1)
            
            # Calculate overall summary approval rate
            if total_summaries > 0:
                aggregated_stats["summaryApprovalRate"] = round((total_approved_summaries / total_summaries) * 100, 1)
            
            return aggregated_stats
            
        except Exception as e:
            self.logger.error(f"Error getting aggregated dashboard stats: {e}")
            return self._get_empty_stats()

    async def get_tenant_dashboard_stats(
        self,
        tenant_slug: str,
        project_id: Optional[str] = None,
        release_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get dashboard statistics for a specific tenant.
        
        Args:
            tenant_slug: Slug of the tenant to get stats for
            project_id: Optional project filter
            release_id: Optional release filter
            
        Returns:
            Dictionary with tenant-specific stats
        """
        try:
            # Get tenant info from master database
            master_db = await get_master_db()
            tenants_col = master_db["tenants"]
            
            tenant_doc = await tenants_col.find_one({"slug": tenant_slug})
            if not tenant_doc:
                return self._get_empty_stats()
            
            # Get tenant database
            tenant_db = tenant_router.get_tenant_db(tenant_doc["db_name"])
            if tenant_db is None:
                return self._get_empty_stats()
            
            # Get stats for this specific tenant with new metrics
            stats = await self._get_tenant_stats_new(tenant_db, project_id, release_id)
            
            # Calculate validation rate
            if stats.get("generatedTestCases", 0) > 0:
                stats["testCaseValidationRate"] = round(
                    (stats.get("validatedTestCases", 0) / stats["generatedTestCases"]) * 100, 1
                )
            else:
                stats["testCaseValidationRate"] = 0.0
            
            # Calculate summary approval rate
            if stats.get("projectSummaries", 0) > 0:
                stats["summaryApprovalRate"] = round(
                    (stats.get("approvedSummaries", 0) / stats["projectSummaries"]) * 100, 1
                )
            else:
                stats["summaryApprovalRate"] = 0.0
            
            return stats
            
        except Exception as e:
            self.logger.error(f"Error getting tenant dashboard stats for {tenant_slug}: {e}")
            return self._get_empty_stats()

    async def _get_tenant_stats(
        self,
        tenant_db,
        project_id: Optional[str] = None,
        release_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get statistics for a specific tenant database.
        
        Args:
            tenant_db: MongoDB database instance for the tenant
            project_id: Optional project filter
            release_id: Optional release filter
            
        Returns:
            Dictionary with tenant stats
        """
        stats = {
            "totalProjects": 0,
            "rawUserStories": 0,
            "cleanedUserStories": 0,
            "generatedTestCases": 0,
            "validTestCases": 0,
            "invalidTestCases": 0,
            "sprintMappings": 0,
            "approvedTestCases": 0
        }
        
        try:
            # Build filters based on project and release
            project_filter = {}
            user_story_filter = {}
            test_case_filter = {}
            
            if project_id and project_id != "all":
                project_filter["_id"] = project_id
                user_story_filter["project_id"] = project_id
                test_case_filter["project_id"] = project_id
            
            if release_id and release_id != "all":
                user_story_filter["release_id"] = release_id
                test_case_filter["release_id"] = release_id
            
            # Get projects count - projects have string _id format
            try:
                projects_col = tenant_db.get_collection("projects")
                stats["totalProjects"] = await projects_col.count_documents(project_filter)
            except Exception as e:
                self.logger.warning(f"Error counting projects: {e}")
                stats["totalProjects"] = 0
            
            # Get JIRA issues stats (excluding epics)
            try:
                raw_issues_col = tenant_db.get_collection("raw_all_issues")
                jira_issues_filter = {**user_story_filter, "jira_issue_type": {"$ne": "Epic"}}
                stats["rawUserStories"] = await raw_issues_col.count_documents(jira_issues_filter)
                
                # Count cleaned user stories (those with cleaned_story field)
                cleaned_filter = {**jira_issues_filter, "cleaned_story": {"$exists": True, "$ne": ""}}
                stats["cleanedUserStories"] = await raw_issues_col.count_documents(cleaned_filter)
            except Exception as e:
                self.logger.warning(f"Error counting JIRA issues: {e}")
                stats["rawUserStories"] = 0
                stats["cleanedUserStories"] = 0
            
            # Get test cases stats
            try:
                test_cases_col = tenant_db.get_collection("generated_testcases")
                stats["generatedTestCases"] = await test_cases_col.count_documents(test_case_filter)
                
                # Count valid test cases
                valid_filter = {**test_case_filter, "status": "valid"}
                stats["validTestCases"] = await test_cases_col.count_documents(valid_filter)
                
                # Count invalid test cases
                invalid_filter = {**test_case_filter, "status": "invalid"}
                stats["invalidTestCases"] = await test_cases_col.count_documents(invalid_filter)
                
                # Count approved test cases
                approved_filter = {**test_case_filter, "approved": True}
                stats["approvedTestCases"] = await test_cases_col.count_documents(approved_filter)
            except Exception as e:
                self.logger.warning(f"Error counting test cases: {e}")
                stats["generatedTestCases"] = 0
                stats["validTestCases"] = 0
                stats["invalidTestCases"] = 0
                stats["approvedTestCases"] = 0
            
            # Get sprint mappings count (if collection exists)
            try:
                sprint_mappings_col = tenant_db.get_collection("sprint_mappings")
                sprint_filter = {}
                if project_id and project_id != "all":
                    sprint_filter["project_id"] = project_id
                stats["sprintMappings"] = await sprint_mappings_col.count_documents(sprint_filter)
            except Exception:
                stats["sprintMappings"] = 0
            
            return stats
            
        except Exception as e:
            self.logger.error(f"Error getting stats from tenant database: {e}")
            return stats

    async def _get_tenant_stats_new(
        self,
        tenant_db,
        project_id: Optional[str] = None,
        release_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get new statistics metrics for a specific tenant database.
        
        Args:
            tenant_db: MongoDB database instance for the tenant
            project_id: Optional project filter
            release_id: Optional release filter
            
        Returns:
            Dictionary with tenant stats (new metrics)
        """
        stats = {
            "totalProjects": 0,
            "totalUserStories": 0,
            "generatedTestCases": 0,
            "validatedTestCases": 0,
            "aiGenerationJobs": 0,
            "projectSummaries": 0,
            "approvedSummaries": 0
        }
        
        try:
            # Build filters
            project_filter = {}
            test_case_filter = {}
            job_filter = {}
            summary_filter = {}
            
            if project_id and project_id != "all":
                project_filter["_id"] = project_id
                test_case_filter["project_id"] = project_id
                summary_filter["project_id"] = project_id
            
            if release_id and release_id != "all":
                test_case_filter["release"] = release_id
            
            # Get projects count
            try:
                projects_col = tenant_db.get_collection("projects")
                stats["totalProjects"] = await projects_col.count_documents(project_filter)
            except Exception as e:
                self.logger.warning(f"Error counting projects: {e}")
            
            # Get user stories count (from raw_user_stories collection)
            try:
                stories_col = tenant_db.get_collection("raw_user_stories")
                user_story_filter = {}
                if project_id and project_id != "all":
                    user_story_filter["project_id"] = project_id
                stats["totalUserStories"] = await stories_col.count_documents(user_story_filter)
            except Exception as e:
                self.logger.warning(f"Error counting user stories: {e}")
            
            # Get test cases stats
            try:
                test_cases_col = tenant_db.get_collection("generated_testcases")
                stats["generatedTestCases"] = await test_cases_col.count_documents(test_case_filter)
                
                # Count validated test cases (status = "valid")
                validated_filter = {**test_case_filter, "status": "valid"}
                stats["validatedTestCases"] = await test_cases_col.count_documents(validated_filter)
            except Exception as e:
                self.logger.warning(f"Error counting test cases: {e}")
            
            # Get AI generation jobs count
            try:
                jobs_col = tenant_db.get_collection("generation_jobs")
                stats["aiGenerationJobs"] = await jobs_col.count_documents(job_filter)
            except Exception as e:
                self.logger.warning(f"Error counting generation jobs: {e}")
            
            # Get project summaries stats
            try:
                summaries_col = tenant_db.get_collection("project_summaries")
                stats["projectSummaries"] = await summaries_col.count_documents(summary_filter)
                
                # Count approved summaries
                approved_filter = {**summary_filter, "status": "approved"}
                stats["approvedSummaries"] = await summaries_col.count_documents(approved_filter)
            except Exception as e:
                self.logger.warning(f"Error counting project summaries: {e}")
            
            return stats
            
        except Exception as e:
            self.logger.error(f"Error getting new stats from tenant database: {e}")
            return stats

    async def get_aggregated_chart_data(
        self,
        chart_type: str,
        project_id: Optional[str] = None,
        release_id: Optional[str] = None,
        days: int = 14
    ) -> List[Dict[str, Any]]:
        """
        Get aggregated chart data across all tenant databases.
        
        Args:
            chart_type: Type of chart data to retrieve
            project_id: Optional project filter
            release_id: Optional release filter  
            days: Number of days for time series data
            
        Returns:
            List of chart data points
        """
        try:
            if chart_type == "testCaseStatus":
                return await self._get_aggregated_test_case_status(project_id, release_id)
            elif chart_type == "approvalRate":
                return await self._get_aggregated_approval_rate(project_id, release_id)
            elif chart_type == "timeSeries":
                return await self._get_aggregated_time_series(days, project_id, release_id)
            else:
                return []
                
        except Exception as e:
            self.logger.error(f"Error getting aggregated chart data for {chart_type}: {e}")
            return []

    async def get_tenant_chart_data(
        self,
        tenant_slug: str,
        chart_type: str,
        project_id: Optional[str] = None,
        release_id: Optional[str] = None,
        days: int = 14
    ) -> List[Dict[str, Any]]:
        """
        Get chart data for a specific tenant.
        
        Args:
            tenant_slug: Slug of the tenant
            chart_type: Type of chart data to retrieve
            project_id: Optional project filter
            release_id: Optional release filter
            days: Number of days for time series data
            
        Returns:
            List of chart data points
        """
        try:
            # Get tenant database
            master_db = await get_master_db()
            tenants_col = master_db["tenants"]
            
            tenant_doc = await tenants_col.find_one({"slug": tenant_slug})
            if not tenant_doc:
                return []
            
            tenant_db = tenant_router.get_tenant_db(tenant_doc["db_name"])
            if tenant_db is None:
                return []
            
            if chart_type == "testCaseStatus":
                return await self._get_tenant_test_case_status(tenant_db, project_id, release_id)
            elif chart_type == "approvalRate":
                return await self._get_tenant_approval_rate(tenant_db, project_id, release_id)
            elif chart_type == "timeSeries":
                return await self._get_tenant_time_series(tenant_db, days, project_id, release_id)
            else:
                return []
                
        except Exception as e:
            self.logger.error(f"Error getting tenant chart data for {tenant_slug}: {e}")
            return []

    async def _get_aggregated_test_case_status(
        self, project_id: Optional[str], release_id: Optional[str]
    ) -> List[Dict[str, Any]]:
        """Get aggregated test case status data across all tenants."""
        try:
            tenants = await self.get_all_tenants()
            
            total_valid = 0
            total_invalid = 0
            
            for tenant in tenants:
                if tenant["status"] != "active":
                    continue
                    
                try:
                    tenant_db = tenant_router.get_tenant_db(tenant["db_name"])
                    if tenant_db is None:
                        continue
                    
                    filter_criteria = {}
                    if project_id and project_id != "all":
                        filter_criteria["project_id"] = project_id
                    if release_id and release_id != "all":
                        filter_criteria["release_id"] = release_id
                    
                    test_cases_col = tenant_db.get_collection("generated_testcases")
                    
                    valid_count = await test_cases_col.count_documents({
                        **filter_criteria, "status": "valid"
                    })
                    invalid_count = await test_cases_col.count_documents({
                        **filter_criteria, "status": "invalid"
                    })
                    
                    total_valid += valid_count
                    total_invalid += invalid_count
                    
                except Exception as e:
                    self.logger.warning(f"Error processing tenant {tenant['slug']} for test case status: {e}")
                    continue
            
            return [
                {"name": "All Tenants", "valid": total_valid, "invalid": total_invalid}
            ]
            
        except Exception as e:
            self.logger.error(f"Error getting aggregated test case status: {e}")
            return []

    async def _get_aggregated_approval_rate(
        self, project_id: Optional[str], release_id: Optional[str]
    ) -> List[Dict[str, Any]]:
        """Get aggregated approval rate data across all tenants."""
        try:
            tenants = await self.get_all_tenants()
            
            total_approved = 0
            total_test_cases = 0
            
            for tenant in tenants:
                if tenant["status"] != "active":
                    continue
                    
                try:
                    tenant_db = tenant_router.get_tenant_db(tenant["db_name"])
                    if tenant_db is None:
                        continue
                    
                    filter_criteria = {}
                    if project_id and project_id != "all":
                        filter_criteria["project_id"] = project_id
                    if release_id and release_id != "all":
                        filter_criteria["release_id"] = release_id
                    
                    test_cases_col = tenant_db.get_collection("generated_testcases")
                    
                    approved_count = await test_cases_col.count_documents({
                        **filter_criteria, "approved": True
                    })
                    total_count = await test_cases_col.count_documents(filter_criteria)
                    
                    total_approved += approved_count
                    total_test_cases += total_count
                    
                except Exception as e:
                    self.logger.warning(f"Error processing tenant {tenant['slug']} for approval rate: {e}")
                    continue
            
            if total_test_cases == 0:
                return [
                    {"name": "Approved", "value": 0, "color": "#52c41a"},
                    {"name": "Unapproved", "value": 100, "color": "#ff4d4f"}
                ]
            
            approved_percentage = (total_approved / total_test_cases) * 100
            unapproved_percentage = 100 - approved_percentage
            
            return [
                {"name": "Approved", "value": round(approved_percentage, 1), "color": "#52c41a"},
                {"name": "Unapproved", "value": round(unapproved_percentage, 1), "color": "#ff4d4f"}
            ]
            
        except Exception as e:
            self.logger.error(f"Error getting aggregated approval rate: {e}")
            return []

    async def _get_aggregated_time_series(
        self, days: int, project_id: Optional[str], release_id: Optional[str]
    ) -> List[Dict[str, Any]]:
        """Get aggregated time series data across all tenants."""
        try:
            # Create date range
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days)
            
            tenants = await self.get_all_tenants()
            
            # Initialize daily counts
            daily_counts = {}
            current_date = start_date
            while current_date <= end_date:
                date_str = current_date.strftime("%Y-%m-%d")
                daily_counts[date_str] = 0
                current_date += timedelta(days=1)
            
            for tenant in tenants:
                if tenant["status"] != "active":
                    continue
                    
                try:
                    tenant_db = tenant_router.get_tenant_db(tenant["db_name"])
                    if tenant_db is None:
                        continue
                    
                    filter_criteria = {
                        "created_at": {"$gte": start_date, "$lte": end_date}
                    }
                    if project_id and project_id != "all":
                        filter_criteria["project_id"] = project_id
                    if release_id and release_id != "all":
                        filter_criteria["release_id"] = release_id
                    
                    test_cases_col = tenant_db.get_collection("generated_testcases")
                    
                    # Aggregate by date
                    pipeline = [
                        {"$match": filter_criteria},
                        {
                            "$group": {
                                "_id": {"$dateToString": {"format": "%Y-%m-%d", "date": "$created_at"}},
                                "count": {"$sum": 1}
                            }
                        }
                    ]
                    
                    async for result in test_cases_col.aggregate(pipeline):
                        date_str = result["_id"]
                        if date_str in daily_counts:
                            daily_counts[date_str] += result["count"]
                    
                except Exception as e:
                    self.logger.warning(f"Error processing tenant {tenant['slug']} for time series: {e}")
                    continue
            
            # Convert to chart format
            time_series_data = []
            for date_str in sorted(daily_counts.keys()):
                time_series_data.append({
                    "date": date_str,
                    "testCases": daily_counts[date_str]
                })
            
            return time_series_data
            
        except Exception as e:
            self.logger.error(f"Error getting aggregated time series: {e}")
            return []

    async def _get_tenant_test_case_status(
        self, tenant_db, project_id: Optional[str], release_id: Optional[str]
    ) -> List[Dict[str, Any]]:
        """Get test case status data for a specific tenant."""
        try:
            filter_criteria = {}
            if project_id and project_id != "all":
                filter_criteria["project_id"] = project_id
            if release_id and release_id != "all":
                filter_criteria["release_id"] = release_id
            
            test_cases_col = tenant_db.get_collection("test_cases")
            
            valid_count = await test_cases_col.count_documents({
                **filter_criteria, "is_valid": True
            })
            invalid_count = await test_cases_col.count_documents({
                **filter_criteria, "is_valid": False
            })
            
            return [
                {"name": "Tenant Data", "valid": valid_count, "invalid": invalid_count}
            ]
            
        except Exception as e:
            self.logger.error(f"Error getting tenant test case status: {e}")
            return []

    async def _get_tenant_approval_rate(
        self, tenant_db, project_id: Optional[str], release_id: Optional[str]
    ) -> List[Dict[str, Any]]:
        """Get approval rate data for a specific tenant."""
        try:
            filter_criteria = {}
            if project_id and project_id != "all":
                filter_criteria["project_id"] = project_id
            if release_id and release_id != "all":
                filter_criteria["release_id"] = release_id
            
            test_cases_col = tenant_db.get_collection("test_cases")
            
            approved_count = await test_cases_col.count_documents({
                **filter_criteria, "approved": True
            })
            total_count = await test_cases_col.count_documents(filter_criteria)
            
            if total_count == 0:
                return [
                    {"name": "Approved", "value": 0, "color": "#52c41a"},
                    {"name": "Unapproved", "value": 100, "color": "#ff4d4f"}
                ]
            
            approved_percentage = (approved_count / total_count) * 100
            unapproved_percentage = 100 - approved_percentage
            
            return [
                {"name": "Approved", "value": round(approved_percentage, 1), "color": "#52c41a"},
                {"name": "Unapproved", "value": round(unapproved_percentage, 1), "color": "#ff4d4f"}
            ]
            
        except Exception as e:
            self.logger.error(f"Error getting tenant approval rate: {e}")
            return []

    async def _get_tenant_time_series(
        self, tenant_db, days: int, project_id: Optional[str], release_id: Optional[str]
    ) -> List[Dict[str, Any]]:
        """Get time series data for a specific tenant."""
        try:
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days)
            
            filter_criteria = {
                "created_at": {"$gte": start_date, "$lte": end_date}
            }
            if project_id and project_id != "all":
                filter_criteria["project_id"] = project_id
            if release_id and release_id != "all":
                filter_criteria["release_id"] = release_id
            
            test_cases_col = tenant_db.get_collection("test_cases")
            
            # Aggregate by date
            pipeline = [
                {"$match": filter_criteria},
                {
                    "$group": {
                        "_id": {"$dateToString": {"format": "%Y-%m-%d", "date": "$created_at"}},
                        "count": {"$sum": 1}
                    }
                },
                {"$sort": {"_id": 1}}
            ]
            
            time_series_data = []
            async for result in test_cases_col.aggregate(pipeline):
                time_series_data.append({
                    "date": result["_id"],
                    "testCases": result["count"]
                })
            
            return time_series_data
            
        except Exception as e:
            self.logger.error(f"Error getting tenant time series: {e}")
            return []

    def _get_empty_stats(self) -> Dict[str, Any]:
        """Return empty stats structure."""
        return {
            "totalTenants": 0,
            "totalProjects": 0,
            "totalUserStories": 0,
            "generatedTestCases": 0,
            "testCaseValidationRate": 0.0,
            "aiGenerationJobs": 0,
            "projectSummaries": 0,
            "summaryApprovalRate": 0.0
        }

    async def get_ai_model_usage_chart(
        self,
        tenant_slug: Optional[str] = None,
        project_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get AI model usage statistics for chart display.
        
        Args:
            tenant_slug: Optional tenant filter
            project_id: Optional project filter
            
        Returns:
            List of model usage data with model name and job count
        """
        try:
            model_stats = {}
            
            if tenant_slug:
                # Get data from specific tenant
                master_db = await get_master_db()
                tenant_doc = await master_db["tenants"].find_one({"slug": tenant_slug})
                if not tenant_doc:
                    return []
                
                tenant_db = tenant_router.get_tenant_db(tenant_doc["db_name"])
                if not tenant_db:
                    return []
                
                jobs_col = tenant_db.get_collection("generation_jobs")
                filter_criteria = {}
                if project_id and project_id != "all":
                    filter_criteria["project_id"] = project_id
                
                async for job in jobs_col.find(filter_criteria):
                    model_name = job.get("model_name", "Unknown")
                    model_stats[model_name] = model_stats.get(model_name, 0) + 1
            else:
                # Aggregate from all tenants
                tenants = await self.get_all_tenants()
                for tenant in tenants:
                    if tenant["status"] != "active":
                        continue
                    
                    try:
                        tenant_db = tenant_router.get_tenant_db(tenant["db_name"])
                        if not tenant_db:
                            continue
                        
                        jobs_col = tenant_db.get_collection("generation_jobs")
                        filter_criteria = {}
                        if project_id and project_id != "all":
                            filter_criteria["project_id"] = project_id
                        
                        async for job in jobs_col.find(filter_criteria):
                            model_name = job.get("model_name", "Unknown")
                            model_stats[model_name] = model_stats.get(model_name, 0) + 1
                    except Exception as e:
                        self.logger.warning(f"Error getting model usage from tenant {tenant['slug']}: {e}")
                        continue
            
            # Convert to chart format
            chart_data = [
                {"name": model, "jobs": count}
                for model, count in sorted(model_stats.items(), key=lambda x: x[1], reverse=True)
            ]
            
            return chart_data
            
        except Exception as e:
            self.logger.error(f"Error getting AI model usage chart: {e}")
            return []

    async def get_tenant_activity_chart(
        self,
        project_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get tenant activity comparison data for chart display.
        
        Args:
            project_id: Optional project filter
            
        Returns:
            List of tenant activity data
        """
        try:
            tenants = await self.get_all_tenants()
            activity_data = []
            
            for tenant in tenants:
                if tenant["status"] != "active":
                    continue
                
                try:
                    tenant_db = tenant_router.get_tenant_db(tenant["db_name"])
                    if not tenant_db:
                        continue
                    
                    # Get stats for this tenant
                    tenant_stats = await self._get_tenant_stats_new(tenant_db, project_id, None)
                    
                    activity_data.append({
                        "tenant": tenant["name"],
                        "projects": tenant_stats.get("totalProjects", 0),
                        "stories": tenant_stats.get("totalUserStories", 0),
                        "testCases": tenant_stats.get("generatedTestCases", 0),
                        "jobs": tenant_stats.get("aiGenerationJobs", 0)
                    })
                except Exception as e:
                    self.logger.warning(f"Error getting activity for tenant {tenant['slug']}: {e}")
                    continue
            
            return activity_data
            
        except Exception as e:
            self.logger.error(f"Error getting tenant activity chart: {e}")
            return []

    async def get_ai_success_rate_chart(
        self,
        tenant_slug: Optional[str] = None,
        project_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get AI generation success rate for chart display.
        
        Args:
            tenant_slug: Optional tenant filter
            project_id: Optional project filter
            
        Returns:
            List with success/failed counts
        """
        try:
            completed = 0
            failed = 0
            
            if tenant_slug:
                # Get data from specific tenant
                master_db = await get_master_db()
                tenant_doc = await master_db["tenants"].find_one({"slug": tenant_slug})
                if not tenant_doc:
                    return []
                
                tenant_db = tenant_router.get_tenant_db(tenant_doc["db_name"])
                if not tenant_db:
                    return []
                
                jobs_col = tenant_db.get_collection("generation_jobs")
                filter_criteria = {}
                if project_id and project_id != "all":
                    filter_criteria["project_id"] = project_id
                
                completed = await jobs_col.count_documents({**filter_criteria, "status": "completed"})
                failed = await jobs_col.count_documents({**filter_criteria, "status": "failed"})
            else:
                # Aggregate from all tenants
                tenants = await self.get_all_tenants()
                for tenant in tenants:
                    if tenant["status"] != "active":
                        continue
                    
                    try:
                        tenant_db = tenant_router.get_tenant_db(tenant["db_name"])
                        if not tenant_db:
                            continue
                        
                        jobs_col = tenant_db.get_collection("generation_jobs")
                        filter_criteria = {}
                        if project_id and project_id != "all":
                            filter_criteria["project_id"] = project_id
                        
                        completed += await jobs_col.count_documents({**filter_criteria, "status": "completed"})
                        failed += await jobs_col.count_documents({**filter_criteria, "status": "failed"})
                    except Exception as e:
                        self.logger.warning(f"Error getting AI success rate from tenant {tenant['slug']}: {e}")
                        continue
            
            total = completed + failed
            if total == 0:
                return [
                    {"name": "Completed", "value": 0, "color": "#52c41a"},
                    {"name": "Failed", "value": 0, "color": "#ff4d4f"}
                ]
            
            return [
                {"name": "Completed", "value": round((completed / total) * 100, 1), "color": "#52c41a"},
                {"name": "Failed", "value": round((failed / total) * 100, 1), "color": "#ff4d4f"}
            ]
            
        except Exception as e:
            self.logger.error(f"Error getting AI success rate chart: {e}")
            return []

    async def get_project_summaries_status_chart(
        self,
        tenant_slug: Optional[str] = None,
        project_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get project summaries status breakdown for chart display.
        
        Args:
            tenant_slug: Optional tenant filter
            project_id: Optional project filter
            
        Returns:
            List with summary status counts
        """
        try:
            status_counts = {"approved": 0, "draft": 0, "rejected": 0, "pending_review": 0}
            
            if tenant_slug:
                # Get data from specific tenant
                master_db = await get_master_db()
                tenant_doc = await master_db["tenants"].find_one({"slug": tenant_slug})
                if not tenant_doc:
                    return []
                
                tenant_db = tenant_router.get_tenant_db(tenant_doc["db_name"])
                if not tenant_db:
                    return []
                
                summaries_col = tenant_db.get_collection("project_summaries")
                filter_criteria = {}
                if project_id and project_id != "all":
                    filter_criteria["project_id"] = project_id
                
                async for summary in summaries_col.find(filter_criteria):
                    status = summary.get("status", "draft")
                    status_counts[status] = status_counts.get(status, 0) + 1
            else:
                # Aggregate from all tenants
                tenants = await self.get_all_tenants()
                for tenant in tenants:
                    if tenant["status"] != "active":
                        continue
                    
                    try:
                        tenant_db = tenant_router.get_tenant_db(tenant["db_name"])
                        if not tenant_db:
                            continue
                        
                        summaries_col = tenant_db.get_collection("project_summaries")
                        filter_criteria = {}
                        if project_id and project_id != "all":
                            filter_criteria["project_id"] = project_id
                        
                        async for summary in summaries_col.find(filter_criteria):
                            status = summary.get("status", "draft")
                            status_counts[status] = status_counts.get(status, 0) + 1
                    except Exception as e:
                        self.logger.warning(f"Error getting summaries from tenant {tenant['slug']}: {e}")
                        continue
            
            # Convert to chart format
            return [
                {"status": "Approved", "count": status_counts.get("approved", 0), "color": "#52c41a"},
                {"status": "Draft", "count": status_counts.get("draft", 0), "color": "#faad14"},
                {"status": "Pending Review", "count": status_counts.get("pending_review", 0), "color": "#1890ff"},
                {"status": "Rejected", "count": status_counts.get("rejected", 0), "color": "#ff4d4f"}
            ]
            
        except Exception as e:
            self.logger.error(f"Error getting project summaries status chart: {e}")
            return []

    async def get_test_case_validation_chart(
        self,
        tenant_slug: Optional[str] = None,
        project_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get test case validation status for chart display.
        
        Args:
            tenant_slug: Optional tenant filter
            project_id: Optional project filter
            
        Returns:
            Pie chart data with validation status
        """
        try:
            valid = 0
            not_validated = 0
            invalid = 0
            
            if tenant_slug:
                # Get data from specific tenant
                master_db = await get_master_db()
                tenant_doc = await master_db["tenants"].find_one({"slug": tenant_slug})
                if not tenant_doc:
                    return []
                
                tenant_db = tenant_router.get_tenant_db(tenant_doc["db_name"])
                if not tenant_db:
                    return []
                
                test_cases_col = tenant_db.get_collection("generated_testcases")
                filter_criteria = {}
                if project_id and project_id != "all":
                    filter_criteria["project_id"] = project_id
                
                valid = await test_cases_col.count_documents({**filter_criteria, "status": "valid"})
                not_validated = await test_cases_col.count_documents({**filter_criteria, "status": "not_validated"})
                invalid = await test_cases_col.count_documents({**filter_criteria, "status": "invalid"})
            else:
                # Aggregate from all tenants
                tenants = await self.get_all_tenants()
                for tenant in tenants:
                    if tenant["status"] != "active":
                        continue
                    
                    try:
                        tenant_db = tenant_router.get_tenant_db(tenant["db_name"])
                        if not tenant_db:
                            continue
                        
                        test_cases_col = tenant_db.get_collection("generated_testcases")
                        filter_criteria = {}
                        if project_id and project_id != "all":
                            filter_criteria["project_id"] = project_id
                        
                        valid += await test_cases_col.count_documents({**filter_criteria, "status": "valid"})
                        not_validated += await test_cases_col.count_documents({**filter_criteria, "status": "not_validated"})
                        invalid += await test_cases_col.count_documents({**filter_criteria, "status": "invalid"})
                    except Exception as e:
                        self.logger.warning(f"Error getting test case validation from tenant {tenant['slug']}: {e}")
                        continue
            
            total = valid + not_validated + invalid
            if total == 0:
                return [
                    {"name": "Valid", "value": 0, "color": "#52c41a"},
                    {"name": "Not Validated", "value": 100, "color": "#faad14"},
                    {"name": "Invalid", "value": 0, "color": "#ff4d4f"}
                ]
            
            return [
                {"name": "Valid", "value": round((valid / total) * 100, 1), "color": "#52c41a"},
                {"name": "Not Validated", "value": round((not_validated / total) * 100, 1), "color": "#faad14"},
                {"name": "Invalid", "value": round((invalid / total) * 100, 1), "color": "#ff4d4f"}
            ]
            
        except Exception as e:
            self.logger.error(f"Error getting test case validation chart: {e}")
            return []

    async def get_projects_for_dropdown(self, tenant_slug: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get projects for admin dashboard dropdown filtering.
        
        Args:
            tenant_slug: Optional tenant slug for filtering. If None, gets projects from all tenants.
            
        Returns:
            List of project dictionaries with id and name
        """
        try:
            projects = [{"id": "all", "name": "All Projects"}]
            
            if tenant_slug:
                # Get projects from specific tenant
                master_db = await get_master_db()
                tenants_col = master_db["tenants"]
                
                tenant_doc = await tenants_col.find_one({"slug": tenant_slug})
                if not tenant_doc:
                    return projects
                
                tenant_db = tenant_router.get_tenant_db(tenant_doc["db_name"])
                if tenant_db is None:
                    return projects
                
                projects_col = tenant_db.get_collection("projects")
                tenant_projects = await projects_col.find(
                    {"status": {"$ne": "deleted"}}, 
                    {"_id": 1, "name": 1}
                ).to_list(length=None)
                
                for project in tenant_projects:
                    projects.append({
                        "id": str(project["_id"]),
                        "name": project["name"]
                    })
            else:
                # Get projects from all active tenants
                tenants = await self.get_all_tenants()
                
                for tenant in tenants:
                    if tenant["status"] != "active":
                        continue
                    
                    try:
                        tenant_db = tenant_router.get_tenant_db(tenant["db_name"])
                        if tenant_db is None:
                            continue
                        
                        projects_col = tenant_db.get_collection("projects")
                        tenant_projects = await projects_col.find(
                            {"status": {"$ne": "deleted"}}, 
                            {"_id": 1, "name": 1}
                        ).to_list(length=None)
                        
                        for project in tenant_projects:
                            projects.append({
                                "id": str(project["_id"]),
                                "name": f"{project['name']} ({tenant['slug']})"
                            })
                    except Exception as e:
                        self.logger.warning(f"Error fetching projects from tenant {tenant['slug']}: {e}")
                        continue
            
            return projects
            
        except Exception as e:
            self.logger.error(f"Error getting projects for dropdown: {e}")
            return [{"id": "all", "name": "All Projects"}]

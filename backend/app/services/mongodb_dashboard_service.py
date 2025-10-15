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
            
            # Get project statistics from all dev tool collections
            project_filter = base_filter.copy()
            if project_id and project_id != "all":
                project_filter["_id"] = project_id
            
            # Count projects from all sources
            jira_projects = await db.projects.count_documents(project_filter)
            asana_projects = await db.asana_projects.count_documents(project_filter) if db.asana_projects else 0
            gitlab_projects = await db.gitlab_projects.count_documents(project_filter) if db.gitlab_projects else 0
            azure_projects = await db.azure_devops_projects.count_documents(project_filter) if db.azure_devops_projects else 0
            
            stats["totalProjects"] = jira_projects + asana_projects + gitlab_projects + azure_projects
            
            # Get user stories statistics from all sources
            stories_filter = base_filter.copy()
            if project_id and project_id != "all":
                stories_filter["project_id"] = project_id
            if release_id and release_id != "all":
                stories_filter["$or"] = [
                    {"release": release_id},
                    {"jira_version_names": release_id},
                    {"version": release_id}
                ]
            
            # Count raw issues from all sources
            raw_count = 0
            
            # JIRA sources (raw_user_stories, tasks, bugs - exclude epics)
            if await db.raw_user_stories.find_one():
                raw_count += await db.raw_user_stories.count_documents(stories_filter)
            if await db.tasks.find_one():
                raw_count += await db.tasks.count_documents(stories_filter)
            if await db.bugs.find_one():
                raw_count += await db.bugs.count_documents(stories_filter)
            
            # Asana tasks
            if await db.asana_tasks.find_one():
                asana_filter = stories_filter.copy()
                if project_id and project_id != "all":
                    # Map project_id to asana project reference
                    asana_filter["project_id"] = project_id
                raw_count += await db.asana_tasks.count_documents(asana_filter)
            
            # GitLab issues  
            if await db.gitlab_issues.find_one():
                gitlab_filter = stories_filter.copy()
                raw_count += await db.gitlab_issues.count_documents(gitlab_filter)
            
            stats["rawUserStories"] = raw_count
            
            # Count cleaned stories (those with cleaned_story field or processed)
            cleaned_count = 0
            
            # Check for cleaned_story field in JIRA collections
            if await db.raw_user_stories.find_one():
                cleaned_filter = {**stories_filter, "cleaned_story": {"$exists": True, "$ne": ""}}
                cleaned_count += await db.raw_user_stories.count_documents(cleaned_filter)
            
            # Check processed tasks and bugs
            if await db.tasks.find_one():
                task_filter = {**stories_filter, "$or": [
                    {"cleaned_story": {"$exists": True, "$ne": ""}},
                    {"processed": True}
                ]}
                cleaned_count += await db.tasks.count_documents(task_filter)
            
            stats["cleanedUserStories"] = cleaned_count
            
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
        """Get available releases for filtering from all dev tool sources."""
        try:
            # Debug logging for request state
            has_db = hasattr(request.state, "db")
            has_tenant_info = hasattr(request.state, "tenant_info")
            logger.info(f"[AvailableReleases] request.state - has_db: {has_db}, has_tenant_info: {has_tenant_info}")
            
            if has_tenant_info:
                tenant_info = request.state.tenant_info
                logger.info(f"[AvailableReleases] tenant_info: {tenant_info}")
            
            db = await self._get_db_from_request(request)
            releases = set()
            
            # Build query filter - no tenant_id needed with DB-per-tenant
            base_filter = {}
            if project_id and project_id != "all":
                base_filter["project_id"] = project_id
            logger.info(f"[AvailableReleases] db={getattr(db, 'name', '?')} base_filter={base_filter}")
            
            # Get releases from JIRA collections
            jira_collections = ['raw_user_stories', 'tasks', 'bugs', 'versions']
            for collection_name in jira_collections:
                try:
                    collection = getattr(db, collection_name, None)
                    if collection:
                        cursor = collection.find(base_filter, {"release": 1, "jira_version_names": 1})
                        async for doc in cursor:
                            # Check release field
                            release = doc.get("release")
                            if release:
                                releases.add(release)
                            # Check JIRA version names
                            version_names = doc.get("jira_version_names", [])
                            for version in version_names:
                                if version:
                                    releases.add(version)
                except Exception as e:
                    logger.debug(f"Skipping {collection_name}: {e}")
            
            # Get releases from test cases
            try:
                testcases_cursor = db.generated_testcases.find(
                    base_filter,
                    {"release": 1}
                )
                
                async for testcase in testcases_cursor:
                    release = testcase.get("release")
                    if release:
                        releases.add(release)
            except Exception as e:
                logger.debug(f"Skipping generated_testcases: {e}")
            
            logger.info(f"[AvailableReleases] Found {len(releases)} releases: {sorted(list(releases))}")
            return sorted(list(releases))
            
        except Exception as e:
            logger.error(f"Failed to get available releases: {e}")
            # Return empty list instead of raising exception to prevent dashboard from breaking
            return []
    
    async def get_all_projects(self, request: Request) -> List[Dict[str, Any]]:
        """
        Get all projects from all dev tool sources.
        
        Returns:
            List of projects with source information
        """
        try:
            db = await self._get_db_from_request(request)
            all_projects = []
            
            # JIRA Projects
            jira_projects = await db.projects.find({}).to_list(None)
            for project in jira_projects:
                # Convert ObjectId to string for JSON serialization
                if "_id" in project:
                    project["_id"] = str(project["_id"])
                project["source"] = "jira"
                project["display_name"] = f"{project.get('name', '')} (JIRA)"
                all_projects.append(project)
            
            # Asana Projects
            try:
                asana_projects = await db.asana_projects.find({}).to_list(None)
                for project in asana_projects:
                    # Convert ObjectId to string for JSON serialization
                    if "_id" in project:
                        project["_id"] = str(project["_id"])
                    project["source"] = "asana"
                    project["display_name"] = f"{project.get('name', '')} (Asana)"
                    all_projects.append(project)
            except:
                pass
            
            # GitLab Projects
            try:
                gitlab_projects = await db.gitlab_projects.find({}).to_list(None)
                for project in gitlab_projects:
                    # Convert ObjectId to string for JSON serialization
                    if "_id" in project:
                        project["_id"] = str(project["_id"])
                    project["source"] = "gitlab"
                    project["display_name"] = f"{project.get('name', '')} (GitLab)"
                    all_projects.append(project)
            except:
                pass
            
            # Azure DevOps Projects
            try:
                azure_projects = await db.azure_devops_projects.find({}).to_list(None)
                for project in azure_projects:
                    # Convert ObjectId to string for JSON serialization
                    if "_id" in project:
                        project["_id"] = str(project["_id"])
                    project["source"] = "azure_devops"
                    project["display_name"] = f"{project.get('name', '')} (Azure DevOps)"
                    all_projects.append(project)
            except:
                pass
            
            return all_projects
            
        except Exception as e:
            logger.error(f"Failed to get all projects: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get all projects: {str(e)}"
            )
    
    async def get_cross_tool_analytics(self, request: Request, project_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get analytics across all dev tools.
        
        Returns:
            Dictionary with cross-tool analytics
        """
        try:
            db = await self._get_db_from_request(request)
            analytics = {
                "by_tool": {},
                "velocity_metrics": {},
                "quality_metrics": {},
                "productivity_trends": []
            }
            
            # JIRA Analytics
            jira_metrics = {
                "projects": await db.projects.count_documents({}),
                "stories": 0,
                "tasks": 0,
                "bugs": 0,
                "epics": 0
            }
            
            if await db.raw_user_stories.find_one():
                jira_metrics["stories"] = await db.raw_user_stories.count_documents({})
            if await db.tasks.find_one():
                jira_metrics["tasks"] = await db.tasks.count_documents({})
            if await db.bugs.find_one():
                jira_metrics["bugs"] = await db.bugs.count_documents({})
            if await db.epics.find_one():
                jira_metrics["epics"] = await db.epics.count_documents({})
            
            jira_metrics["total_items"] = jira_metrics["stories"] + jira_metrics["tasks"] + jira_metrics["bugs"]
            analytics["by_tool"]["jira"] = jira_metrics
            
            # Asana Analytics
            try:
                asana_metrics = {
                    "projects": await db.asana_projects.count_documents({}),
                    "tasks": await db.asana_tasks.count_documents({}),
                    "teams": await db.asana_teams.count_documents({}),
                    "workspaces": await db.asana_workspaces.count_documents({})
                }
                asana_metrics["total_items"] = asana_metrics["tasks"]
                analytics["by_tool"]["asana"] = asana_metrics
            except:
                analytics["by_tool"]["asana"] = {"projects": 0, "tasks": 0, "total_items": 0}
            
            # GitLab Analytics
            try:
                gitlab_metrics = {
                    "projects": await db.gitlab_projects.count_documents({}),
                    "issues": await db.gitlab_issues.count_documents({})
                }
                gitlab_metrics["total_items"] = gitlab_metrics["issues"]
                analytics["by_tool"]["gitlab"] = gitlab_metrics
            except:
                analytics["by_tool"]["gitlab"] = {"projects": 0, "issues": 0, "total_items": 0}
            
            # Azure DevOps Analytics
            try:
                azure_metrics = {
                    "projects": await db.azure_devops_projects.count_documents({})
                }
                azure_metrics["total_items"] = 0  # Add work items when available
                analytics["by_tool"]["azure_devops"] = azure_metrics
            except:
                analytics["by_tool"]["azure_devops"] = {"projects": 0, "total_items": 0}
            
            # GitHub Analytics
            try:
                github_metrics = {
                    "repositories": await db.github_repositories.count_documents({})
                }
                github_metrics["total_items"] = 0  # Add issues when available
                analytics["by_tool"]["github"] = github_metrics
            except:
                analytics["by_tool"]["github"] = {"repositories": 0, "total_items": 0}
            
            # Calculate velocity metrics
            total_items = sum(tool["total_items"] for tool in analytics["by_tool"].values())
            analytics["velocity_metrics"]["total_work_items"] = total_items
            
            # Calculate test coverage
            test_cases_count = await db.generated_testcases.count_documents({})
            analytics["velocity_metrics"]["test_coverage_ratio"] = round(
                (test_cases_count / total_items * 100) if total_items > 0 else 0, 2
            )
            
            # Quality metrics
            valid_test_cases = await db.generated_testcases.count_documents({"status": "valid"})
            analytics["quality_metrics"]["test_quality_score"] = round(
                (valid_test_cases / test_cases_count * 100) if test_cases_count > 0 else 0, 2
            )
            
            approved_test_cases = await db.generated_testcases.count_documents({"approved": True})
            analytics["quality_metrics"]["approval_score"] = round(
                (approved_test_cases / test_cases_count * 100) if test_cases_count > 0 else 0, 2
            )
            
            # Tool distribution
            analytics["tool_distribution"] = [
                {"name": tool_name.upper(), "value": metrics.get("total_items", 0)}
                for tool_name, metrics in analytics["by_tool"].items()
            ]
            
            return analytics
            
        except Exception as e:
            logger.error(f"Failed to get cross-tool analytics: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get cross-tool analytics: {str(e)}"
            )
    
    async def get_enhanced_dashboard_stats(
        self,
        request: Request,
        project_id: Optional[str] = None,
        release_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get enhanced dashboard statistics with new metrics."""
        try:
            db = await self._get_db_from_request(request)
            
            # Build filters
            base_filter = {}
            if project_id and project_id != "all":
                base_filter["project_id"] = project_id
            if release_id and release_id != "all":
                base_filter["release"] = release_id
            
            # Total Projects
            project_filter = {}
            if project_id and project_id != "all":
                project_filter["_id"] = project_id
            total_projects = await db.projects.count_documents(project_filter)
            
            # Active User Stories
            active_stories = await db.raw_user_stories.count_documents(base_filter)
            
            # Generated Test Cases
            test_cases = await db.generated_testcases.count_documents(base_filter)
            
            # Validation Progress
            valid_test_cases = await db.generated_testcases.count_documents({
                **base_filter, "status": "valid"
            })
            validation_progress = round((valid_test_cases / test_cases * 100) if test_cases > 0 else 0, 1)
            
            # High Priority Tests
            high_priority = await db.generated_testcases.count_documents({
                **base_filter, "priority": "high"
            })
            
            # AI Generation Success
            completed_jobs = await db.generation_jobs.count_documents({
                **base_filter, "status": "completed"
            })
            total_jobs = await db.generation_jobs.count_documents(base_filter)
            ai_success = round((completed_jobs / total_jobs * 100) if total_jobs > 0 else 0, 1)
            
            # Project Summaries
            summary_filter = {}
            if project_id and project_id != "all":
                summary_filter["project_id"] = project_id
            project_summaries = await db.project_summaries.count_documents(summary_filter)
            
            # Average AI Confidence
            pipeline = [
                {"$match": summary_filter},
                {"$group": {"_id": None, "avgConfidence": {"$avg": "$confidence_score"}}}
            ]
            confidence_result = await db.project_summaries.aggregate(pipeline).to_list(1)
            avg_confidence = round(confidence_result[0]["avgConfidence"] * 100 if confidence_result else 0, 1)
            
            return {
                "totalProjects": total_projects,
                "activeUserStories": active_stories,
                "generatedTestCases": test_cases,
                "validationProgress": validation_progress,
                "highPriorityTests": high_priority,
                "aiGenerationSuccess": ai_success,
                "projectSummaries": project_summaries,
                "avgAIConfidence": avg_confidence
            }
            
        except Exception as e:
            logger.error(f"Failed to get enhanced dashboard stats: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get enhanced stats: {str(e)}"
            )
    
    async def get_test_case_type_distribution(
        self,
        request: Request,
        project_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get test case distribution by type."""
        try:
            db = await self._get_db_from_request(request)
            
            base_filter = {}
            if project_id and project_id != "all":
                base_filter["project_id"] = project_id
            
            # Aggregate by type
            pipeline = [
                {"$match": base_filter},
                {"$group": {"_id": "$type", "count": {"$sum": 1}}},
                {"$sort": {"count": -1}}
            ]
            
            results = await db.generated_testcases.aggregate(pipeline).to_list(None)
            total = sum(r["count"] for r in results)
            
            # Categorize types
            type_map = {}
            for result in results:
                test_type = result["_id"] or "unknown"
                count = result["count"]
                
                # Categorize multi-type tests as "Mixed"
                if "|" in test_type or "," in test_type:
                    type_map["Mixed"] = type_map.get("Mixed", 0) + count
                elif "functional" in test_type.lower():
                    type_map["Functional"] = type_map.get("Functional", 0) + count
                elif "boundary" in test_type.lower():
                    type_map["Boundary"] = type_map.get("Boundary", 0) + count
                elif "error" in test_type.lower():
                    type_map["Error"] = type_map.get("Error", 0) + count
                else:
                    type_map["Other"] = type_map.get("Other", 0) + count
            
            # Format response
            distribution = [
                {
                    "name": name,
                    "value": count,
                    "percentage": round((count / total * 100) if total > 0 else 0, 1)
                }
                for name, count in sorted(type_map.items(), key=lambda x: x[1], reverse=True)
            ]
            
            return distribution
            
        except Exception as e:
            logger.error(f"Failed to get type distribution: {e}")
            return []
    
    async def get_test_case_priority_breakdown(
        self,
        request: Request,
        project_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get test case distribution by priority."""
        try:
            db = await self._get_db_from_request(request)
            
            base_filter = {}
            if project_id and project_id != "all":
                base_filter["project_id"] = project_id
            
            # Count by priority
            high = await db.generated_testcases.count_documents({**base_filter, "priority": "high"})
            medium = await db.generated_testcases.count_documents({**base_filter, "priority": "medium"})
            low = await db.generated_testcases.count_documents({**base_filter, "priority": "low"})
            
            return [
                {"priority": "High", "count": high, "color": "#ff4d4f"},
                {"priority": "Medium", "count": medium, "color": "#faad14"},
                {"priority": "Low", "count": low, "color": "#52c41a"}
            ]
            
        except Exception as e:
            logger.error(f"Failed to get priority breakdown: {e}")
            return []
    
    async def get_validation_status_chart(
        self,
        request: Request,
        project_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get validation status with pending count."""
        try:
            db = await self._get_db_from_request(request)
            
            base_filter = {}
            if project_id and project_id != "all":
                base_filter["project_id"] = project_id
            
            # Count by status
            valid = await db.generated_testcases.count_documents({**base_filter, "status": "valid"})
            not_validated = await db.generated_testcases.count_documents({**base_filter, "status": "not_validated"})
            invalid = await db.generated_testcases.count_documents({**base_filter, "status": "invalid"})
            
            total = valid + not_validated + invalid
            
            return {
                "data": [
                    {
                        "name": "Validated",
                        "value": round((valid / total * 100) if total > 0 else 0, 1),
                        "count": valid,
                        "color": "#52c41a"
                    },
                    {
                        "name": "Pending",
                        "value": round((not_validated / total * 100) if total > 0 else 0, 1),
                        "count": not_validated,
                        "color": "#faad14"
                    },
                    {
                        "name": "Invalid",
                        "value": round((invalid / total * 100) if total > 0 else 0, 1),
                        "count": invalid,
                        "color": "#ff4d4f"
                    }
                ],
                "centerText": f"{not_validated} Pending"
            }
            
        except Exception as e:
            logger.error(f"Failed to get validation status: {e}")
            return {"data": [], "centerText": "0 Pending"}
    
    async def get_generation_timeline(
        self,
        request: Request,
        days: int = 30,
        project_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get test case generation timeline."""
        try:
            db = await self._get_db_from_request(request)
            
            # Calculate date range
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days)
            
            base_filter = {"created_at": {"$gte": start_date, "$lte": end_date}}
            if project_id and project_id != "all":
                base_filter["project_id"] = project_id
            
            # Aggregate by date
            pipeline = [
                {"$match": base_filter},
                {
                    "$group": {
                        "_id": {"$dateToString": {"format": "%Y-%m-%d", "date": "$created_at"}},
                        "count": {"$sum": 1}
                    }
                },
                {"$sort": {"_id": 1}}
            ]
            
            results = await db.generated_testcases.aggregate(pipeline).to_list(None)
            
            # Fill in missing dates with 0
            timeline = {}
            current_date = start_date
            while current_date <= end_date:
                date_str = current_date.strftime("%Y-%m-%d")
                timeline[date_str] = 0
                current_date += timedelta(days=1)
            
            # Update with actual counts
            for result in results:
                timeline[result["_id"]] = result["count"]
            
            return [
                {"date": date, "count": count}
                for date, count in sorted(timeline.items())
            ]
            
        except Exception as e:
            logger.error(f"Failed to get generation timeline: {e}")
            return []
    
    async def get_ai_model_performance(
        self,
        request: Request,
        project_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get AI model performance metrics."""
        try:
            db = await self._get_db_from_request(request)
            
            base_filter = {}
            if project_id and project_id != "all":
                base_filter["project_id"] = project_id
            
            # Aggregate by model
            pipeline = [
                {"$match": base_filter},
                {
                    "$group": {
                        "_id": "$model_name",
                        "jobs": {"$sum": 1},
                        "avgTime": {
                            "$avg": {
                                "$subtract": [
                                    {"$toDate": "$completed_at"},
                                    {"$toDate": "$started_at"}
                                ]
                            }
                        },
                        "completed": {
                            "$sum": {"$cond": [{"$eq": ["$status", "completed"]}, 1, 0]}
                        }
                    }
                },
                {"$sort": {"jobs": -1}}
            ]
            
            results = await db.generation_jobs.aggregate(pipeline).to_list(None)
            
            return [
                {
                    "model": result["_id"] or "Unknown",
                    "jobs": result["jobs"],
                    "avgTime": round(result.get("avgTime", 0) / 1000, 1),  # Convert to seconds
                    "successRate": round((result["completed"] / result["jobs"] * 100) if result["jobs"] > 0 else 0, 1)
                }
                for result in results
            ]
            
        except Exception as e:
            logger.error(f"Failed to get model performance: {e}")
            return []
    
    async def get_health_score(
        self,
        request: Request,
        project_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Calculate overall project health score."""
        try:
            db = await self._get_db_from_request(request)
            
            base_filter = {}
            if project_id and project_id != "all":
                base_filter["project_id"] = project_id
            
            # Test Coverage (stories with tests / total stories)
            total_stories = await db.raw_user_stories.count_documents(base_filter)
            test_cases = await db.generated_testcases.count_documents(base_filter)
            test_coverage = min(100, round((test_cases / total_stories) if total_stories > 0 else 0, 0))
            
            # Validation Rate (validated / total tests)
            valid_tests = await db.generated_testcases.count_documents({**base_filter, "status": "valid"})
            validation_rate = round((valid_tests / test_cases * 100) if test_cases > 0 else 0, 0)
            
            # AI Confidence (average confidence score)
            summary_filter = {}
            if project_id and project_id != "all":
                summary_filter["project_id"] = project_id
            pipeline = [
                {"$match": summary_filter},
                {"$group": {"_id": None, "avgConfidence": {"$avg": "$confidence_score"}}}
            ]
            confidence_result = await db.project_summaries.aggregate(pipeline).to_list(1)
            ai_confidence = round(confidence_result[0]["avgConfidence"] * 100 if confidence_result else 0, 0)
            
            # Test Quality (non-invalid tests / total tests)
            invalid_tests = await db.generated_testcases.count_documents({**base_filter, "status": "invalid"})
            test_quality = round(((test_cases - invalid_tests) / test_cases * 100) if test_cases > 0 else 0, 0)
            
            # Overall Score (weighted average)
            overall = round((test_coverage * 0.3 + validation_rate * 0.3 + ai_confidence * 0.2 + test_quality * 0.2), 0)
            
            return {
                "overall": int(overall),
                "breakdown": {
                    "testCoverage": int(test_coverage),
                    "validationRate": int(validation_rate),
                    "aiConfidence": int(ai_confidence),
                    "testQuality": int(test_quality)
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to calculate health score: {e}")
            return {"overall": 0, "breakdown": {}}
    
    async def get_recent_activity(
        self,
        request: Request,
        limit: int = 10,
        project_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get recent activity feed."""
        try:
            db = await self._get_db_from_request(request)
            
            base_filter = {}
            if project_id and project_id != "all":
                base_filter["project_id"] = project_id
            
            activities = []
            
            # Recent test case generations
            recent_jobs = await db.generation_jobs.find(base_filter).sort("created_at", -1).limit(5).to_list(5)
            for job in recent_jobs:
                success_count = job.get("success_count", 0)
                story_ids = job.get("story_ids", [])
                story_id = story_ids[0] if story_ids else "unknown"
                activities.append({
                    "type": "test_generation",
                    "message": f"{success_count} test cases generated for {story_id}",
                    "timestamp": job.get("created_at", datetime.utcnow()).isoformat(),
                    "icon": "check-circle",
                    "color": "success"
                })
            
            # Recent project summary approvals
            summary_filter = {}
            if project_id and project_id != "all":
                summary_filter["project_id"] = project_id
            recent_summaries = await db.project_summaries.find(
                {"$and": [summary_filter, {"status": {"$in": ["approved", "rejected"]}}]}
            ).sort("last_updated", -1).limit(3).to_list(3)
            for summary in recent_summaries:
                status = summary.get("status")
                activities.append({
                    "type": "summary_status",
                    "message": f"Project summary {status}",
                    "timestamp": summary.get("last_updated", datetime.utcnow()).isoformat(),
                    "icon": "file-protect" if status == "approved" else "close-circle",
                    "color": "success" if status == "approved" else "error"
                })
            
            # Sort all activities by timestamp and limit
            activities.sort(key=lambda x: x["timestamp"], reverse=True)
            return activities[:limit]
            
        except Exception as e:
            logger.error(f"Failed to get recent activity: {e}")
            return []
    
    async def get_smart_alerts(
        self,
        request: Request,
        project_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get smart alerts and recommendations."""
        try:
            db = await self._get_db_from_request(request)
            
            base_filter = {}
            if project_id and project_id != "all":
                base_filter["project_id"] = project_id
            
            alerts = []
            
            # Alert: Pending validation
            not_validated = await db.generated_testcases.count_documents({
                **base_filter, "status": "not_validated"
            })
            if not_validated > 0:
                alerts.append({
                    "type": "warning",
                    "message": f"{not_validated} test cases need validation",
                    "action": "Validate Now",
                    "actionLink": "/test-cases?status=not_validated",
                    "priority": "high" if not_validated > 20 else "medium"
                })
            
            # Alert: Stories without tests
            stories_with_tests = await db.generated_testcases.distinct("story_id", base_filter)
            total_stories = await db.raw_user_stories.count_documents(base_filter)
            stories_without_tests = total_stories - len(stories_with_tests)
            if stories_without_tests > 0:
                alerts.append({
                    "type": "info",
                    "message": f"Consider generating tests for {stories_without_tests} uncovered stories",
                    "action": "Generate Tests",
                    "actionLink": "/user-stories",
                    "priority": "medium"
                })
            
            # Alert: AI success
            failed_jobs = await db.generation_jobs.count_documents({
                **base_filter, "status": "failed"
            })
            if failed_jobs == 0:
                alerts.append({
                    "type": "success",
                    "message": "All AI generation jobs completed successfully",
                    "action": None,
                    "actionLink": None,
                    "priority": "low"
                })
            else:
                alerts.append({
                    "type": "error",
                    "message": f"{failed_jobs} AI generation jobs failed",
                    "action": "View Logs",
                    "actionLink": "/generation-jobs?status=failed",
                    "priority": "high"
                })
            
            return alerts
            
        except Exception as e:
            logger.error(f"Failed to get smart alerts: {e}")
            return []
"""
GitLab Sync Service for Qualix
Handles synchronization of GitLab data to MongoDB
"""
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorDatabase

from .gitlab_service import GitLabService, GitLabConnectionError

logger = logging.getLogger(__name__)


class GitLabSyncService:
    """Service for syncing GitLab data to database"""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        """
        Initialize GitLab sync service
        
        Args:
            db: MongoDB database instance
        """
        self.db = db
    
    async def save_gitlab_config(self, base_url: str, api_token: str, enabled: bool = True) -> bool:
        """
        Save GitLab configuration to database
        
        Args:
            base_url: GitLab base URL
            api_token: GitLab API token
            enabled: Whether integration is enabled
            
        Returns:
            True if saved successfully, False otherwise
        """
        try:
            settings_collection = self.db["tenant_settings"]
            
            config = {
                "type": "gitlab_integration",
                "base_url": base_url,
                "api_token": api_token,
                "enabled": enabled,
                "updated_at": datetime.utcnow()
            }
            
            # Upsert configuration
            result = await settings_collection.replace_one(
                {"type": "gitlab_integration"},
                config,
                upsert=True
            )
            
            logger.info(f"GitLab config saved: {result.upserted_id or result.modified_count}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving GitLab config: {e}")
            return False
    
    async def get_gitlab_config(self) -> Optional[Dict[str, Any]]:
        """
        Get GitLab configuration from database
        
        Returns:
            Configuration dict or None if not found
        """
        try:
            settings_collection = self.db["tenant_settings"]
            config = await settings_collection.find_one({"type": "gitlab_integration"})
            return config
        except Exception as e:
            logger.error(f"Error getting GitLab config: {e}")
            return None
    
    async def sync_projects(self, gitlab_service: GitLabService) -> Dict[str, int]:
        """
        Sync GitLab projects to database
        
        Args:
            gitlab_service: GitLab service instance
            
        Returns:
            Dict with sync results
        """
        try:
            projects_collection = self.db["gitlab_projects"]
            
            # Fetch projects from GitLab
            gitlab_projects = await gitlab_service.get_projects()
            
            new_projects = 0
            updated_projects = 0
            
            for project in gitlab_projects:
                project_id = project.get("id")
                if not project_id:
                    continue
                
                # Prepare project document
                project_doc = {
                    "gitlab_id": project_id,
                    "name": project.get("name"),
                    "path": project.get("path"),
                    "path_with_namespace": project.get("path_with_namespace"),
                    "description": project.get("description"),
                    "web_url": project.get("web_url"),
                    "ssh_url_to_repo": project.get("ssh_url_to_repo"),
                    "http_url_to_repo": project.get("http_url_to_repo"),
                    "visibility": project.get("visibility"),
                    "default_branch": project.get("default_branch"),
                    "created_at": project.get("created_at"),
                    "last_activity_at": project.get("last_activity_at"),
                    "namespace": project.get("namespace"),
                    "owner": project.get("owner"),
                    "synced_at": datetime.utcnow(),
                    "raw_data": project
                }
                
                # Upsert project
                result = await projects_collection.replace_one(
                    {"gitlab_id": project_id},
                    project_doc,
                    upsert=True
                )
                
                if result.upserted_id:
                    new_projects += 1
                elif result.modified_count > 0:
                    updated_projects += 1
            
            logger.info(f"Projects sync completed: {new_projects} new, {updated_projects} updated")
            return {"new_projects": new_projects, "updated_projects": updated_projects}
            
        except Exception as e:
            logger.error(f"Error syncing projects: {e}")
            raise
    
    async def sync_issues(self, gitlab_service: GitLabService) -> Dict[str, int]:
        """
        Sync GitLab issues to database
        
        Args:
            gitlab_service: GitLab service instance
            
        Returns:
            Dict with sync results
        """
        try:
            issues_collection = self.db["gitlab_issues"]
            
            # Fetch all issues from GitLab
            gitlab_issues = await gitlab_service.get_all_issues()
            
            new_issues = 0
            updated_issues = 0
            
            for issue in gitlab_issues:
                issue_id = issue.get("id")
                if not issue_id:
                    continue
                
                # Prepare issue document
                issue_doc = {
                    "gitlab_id": issue_id,
                    "iid": issue.get("iid"),  # Internal ID
                    "project_id": issue.get("project_id"),
                    "title": issue.get("title"),
                    "description": issue.get("description"),
                    "state": issue.get("state"),
                    "created_at": issue.get("created_at"),
                    "updated_at": issue.get("updated_at"),
                    "closed_at": issue.get("closed_at"),
                    "author": issue.get("author"),
                    "assignees": issue.get("assignees"),
                    "labels": issue.get("labels"),
                    "milestone": issue.get("milestone"),
                    "web_url": issue.get("web_url"),
                    "issue_type": issue.get("issue_type", "issue"),
                    "weight": issue.get("weight"),
                    "project_info": issue.get("project_info"),
                    "synced_at": datetime.utcnow(),
                    "raw_data": issue
                }
                
                # Upsert issue
                result = await issues_collection.replace_one(
                    {"gitlab_id": issue_id},
                    issue_doc,
                    upsert=True
                )
                
                if result.upserted_id:
                    new_issues += 1
                elif result.modified_count > 0:
                    updated_issues += 1
            
            logger.info(f"Issues sync completed: {new_issues} new, {updated_issues} updated")
            return {"new_issues": new_issues, "updated_issues": updated_issues}
            
        except Exception as e:
            logger.error(f"Error syncing issues: {e}")
            raise
    
    async def sync_merge_requests(self, gitlab_service: GitLabService) -> Dict[str, int]:
        """
        Sync GitLab merge requests to database
        
        Args:
            gitlab_service: GitLab service instance
            
        Returns:
            Dict with sync results
        """
        try:
            mrs_collection = self.db["gitlab_merge_requests"]
            
            # Get all projects first
            projects = await gitlab_service.get_projects()
            
            new_mrs = 0
            updated_mrs = 0
            
            for project in projects:
                project_id = project.get("id")
                if not project_id:
                    continue
                
                try:
                    # Get merge requests for this project
                    merge_requests = await gitlab_service.get_project_merge_requests(str(project_id))
                    
                    for mr in merge_requests:
                        mr_id = mr.get("id")
                        if not mr_id:
                            continue
                        
                        # Prepare merge request document
                        mr_doc = {
                            "gitlab_id": mr_id,
                            "iid": mr.get("iid"),
                            "project_id": project_id,
                            "title": mr.get("title"),
                            "description": mr.get("description"),
                            "state": mr.get("state"),
                            "created_at": mr.get("created_at"),
                            "updated_at": mr.get("updated_at"),
                            "merged_at": mr.get("merged_at"),
                            "closed_at": mr.get("closed_at"),
                            "author": mr.get("author"),
                            "assignees": mr.get("assignees"),
                            "reviewers": mr.get("reviewers"),
                            "labels": mr.get("labels"),
                            "milestone": mr.get("milestone"),
                            "source_branch": mr.get("source_branch"),
                            "target_branch": mr.get("target_branch"),
                            "web_url": mr.get("web_url"),
                            "project_info": {
                                "id": project.get("id"),
                                "name": project.get("name"),
                                "path": project.get("path_with_namespace")
                            },
                            "synced_at": datetime.utcnow(),
                            "raw_data": mr
                        }
                        
                        # Upsert merge request
                        result = await mrs_collection.replace_one(
                            {"gitlab_id": mr_id},
                            mr_doc,
                            upsert=True
                        )
                        
                        if result.upserted_id:
                            new_mrs += 1
                        elif result.modified_count > 0:
                            updated_mrs += 1
                            
                except GitLabConnectionError as e:
                    logger.warning(f"Failed to fetch merge requests for project {project_id}: {e}")
                    continue
            
            logger.info(f"Merge requests sync completed: {new_mrs} new, {updated_mrs} updated")
            return {"new_merge_requests": new_mrs, "updated_merge_requests": updated_mrs}
            
        except Exception as e:
            logger.error(f"Error syncing merge requests: {e}")
            raise
    
    async def sync_all_information(self, gitlab_service: GitLabService) -> Dict[str, Any]:
        """
        Comprehensive sync of all GitLab information
        
        Args:
            gitlab_service: GitLab service instance
            
        Returns:
            Dict with comprehensive sync results
        """
        sync_started = datetime.utcnow().isoformat()
        phases_completed = []
        phases_failed = []
        results = {}
        
        # Phase 1: Sync Projects
        try:
            logger.info("Starting GitLab projects sync")
            project_results = await self.sync_projects(gitlab_service)
            results["projects"] = project_results
            phases_completed.append("projects")
            logger.info("GitLab projects sync completed successfully")
        except Exception as e:
            logger.error(f"GitLab projects sync failed: {e}")
            phases_failed.append("projects")
            results["projects"] = {"error": str(e)}
        
        # Phase 2: Sync Issues
        try:
            logger.info("Starting GitLab issues sync")
            issues_results = await self.sync_issues(gitlab_service)
            results["issues"] = issues_results
            phases_completed.append("issues")
            logger.info("GitLab issues sync completed successfully")
        except Exception as e:
            logger.error(f"GitLab issues sync failed: {e}")
            phases_failed.append("issues")
            results["issues"] = {"error": str(e)}
        
        # Phase 3: Sync Merge Requests
        try:
            logger.info("Starting GitLab merge requests sync")
            mrs_results = await self.sync_merge_requests(gitlab_service)
            results["merge_requests"] = mrs_results
            phases_completed.append("merge_requests")
            logger.info("GitLab merge requests sync completed successfully")
        except Exception as e:
            logger.error(f"GitLab merge requests sync failed: {e}")
            phases_failed.append("merge_requests")
            results["merge_requests"] = {"error": str(e)}
        
        # Determine overall status
        total_phases = 3
        if len(phases_completed) == total_phases:
            overall_status = "completed"
        elif len(phases_completed) > 0:
            overall_status = "partial_success"
        else:
            overall_status = "failed"
        
        sync_completed = datetime.utcnow().isoformat()
        
        return {
            "sync_started": sync_started,
            "sync_completed": sync_completed,
            "phases_completed": phases_completed,
            "phases_failed": phases_failed,
            "overall_status": overall_status,
            "results": results
        }

"""
Asana Sync Service for Qualix
Handles synchronization of Asana data to MongoDB
"""
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorDatabase

from .asana_service import AsanaService, AsanaConnectionError

logger = logging.getLogger(__name__)


class AsanaSyncService:
    """Service for syncing Asana data to database"""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        """
        Initialize Asana sync service
        
        Args:
            db: MongoDB database instance
        """
        self.db = db
    
    async def save_asana_config(self, base_url: str, api_token: str, enabled: bool = True) -> bool:
        """
        Save Asana configuration to database
        
        Args:
            base_url: Asana base URL
            api_token: Asana API token
            enabled: Whether integration is enabled
            
        Returns:
            True if saved successfully, False otherwise
        """
        try:
            settings_collection = self.db["tenant_settings"]
            
            config = {
                "type": "asana_integration",
                "base_url": base_url,
                "api_token": api_token,
                "enabled": enabled,
                "updated_at": datetime.utcnow()
            }
            
            # Upsert configuration
            result = await settings_collection.replace_one(
                {"type": "asana_integration"},
                config,
                upsert=True
            )
            
            logger.info(f"Asana config saved: {result.upserted_id or result.modified_count}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving Asana config: {e}")
            return False
    
    async def get_asana_config(self) -> Optional[Dict[str, Any]]:
        """
        Get Asana configuration from database
        
        Returns:
            Configuration dict or None if not found
        """
        try:
            settings_collection = self.db["tenant_settings"]
            config = await settings_collection.find_one({"type": "asana_integration"})
            return config
        except Exception as e:
            logger.error(f"Error getting Asana config: {e}")
            return None
    
    async def sync_workspaces(self, asana_service: AsanaService) -> Dict[str, int]:
        """
        Sync Asana workspaces to database
        
        Args:
            asana_service: Asana service instance
            
        Returns:
            Dict with sync results
        """
        try:
            workspaces_collection = self.db["asana_workspaces"]
            
            # Fetch workspaces from Asana
            asana_workspaces = await asana_service.get_workspaces()
            
            new_workspaces = 0
            updated_workspaces = 0
            
            for workspace in asana_workspaces:
                workspace_gid = workspace.get("gid")
                if not workspace_gid:
                    continue
                
                # Prepare workspace document
                workspace_doc = {
                    "asana_gid": workspace_gid,
                    "name": workspace.get("name"),
                    "email_domains": workspace.get("email_domains"),
                    "is_organization": workspace.get("is_organization"),
                    "resource_type": workspace.get("resource_type"),
                    "synced_at": datetime.utcnow(),
                    "raw_data": workspace
                }
                
                # Upsert workspace
                result = await workspaces_collection.replace_one(
                    {"asana_gid": workspace_gid},
                    workspace_doc,
                    upsert=True
                )
                
                if result.upserted_id:
                    new_workspaces += 1
                elif result.modified_count > 0:
                    updated_workspaces += 1
            
            logger.info(f"Workspaces sync completed: {new_workspaces} new, {updated_workspaces} updated")
            return {"new_workspaces": new_workspaces, "updated_workspaces": updated_workspaces}
            
        except Exception as e:
            logger.error(f"Error syncing workspaces: {e}")
            raise
    
    async def sync_projects(self, asana_service: AsanaService) -> Dict[str, int]:
        """
        Sync Asana projects to database
        
        Args:
            asana_service: Asana service instance
            
        Returns:
            Dict with sync results
        """
        try:
            projects_collection = self.db["asana_projects"]
            
            # First get all workspaces
            workspaces = await asana_service.get_workspaces()
            
            new_projects = 0
            updated_projects = 0
            
            for workspace in workspaces:
                workspace_gid = workspace.get("gid")
                if not workspace_gid:
                    continue
                
                try:
                    # Fetch projects from Asana for this workspace
                    asana_projects = await asana_service.get_projects(workspace_gid)
                    
                    for project in asana_projects:
                        project_gid = project.get("gid")
                        if not project_gid:
                            continue
                        
                        # Prepare project document
                        project_doc = {
                            "asana_gid": project_gid,
                            "name": project.get("name"),
                            "color": project.get("color"),
                            "notes": project.get("notes"),
                            "created_at": project.get("created_at"),
                            "modified_at": project.get("modified_at"),
                            "owner": project.get("owner"),
                            "public": project.get("public"),
                            "archived": project.get("archived"),
                            "workspace": {
                                "gid": workspace_gid,
                                "name": workspace.get("name")
                            },
                            "synced_at": datetime.utcnow(),
                            "raw_data": project
                        }
                        
                        # Upsert project
                        result = await projects_collection.replace_one(
                            {"asana_gid": project_gid},
                            project_doc,
                            upsert=True
                        )
                        
                        if result.upserted_id:
                            new_projects += 1
                        elif result.modified_count > 0:
                            updated_projects += 1
                            
                except AsanaConnectionError as e:
                    logger.warning(f"Failed to fetch projects for workspace {workspace_gid}: {e}")
                    continue
            
            logger.info(f"Projects sync completed: {new_projects} new, {updated_projects} updated")
            return {"new_projects": new_projects, "updated_projects": updated_projects}
            
        except Exception as e:
            logger.error(f"Error syncing projects: {e}")
            raise
    
    async def sync_tasks(self, asana_service: AsanaService) -> Dict[str, int]:
        """
        Sync Asana tasks to database
        
        Args:
            asana_service: Asana service instance
            
        Returns:
            Dict with sync results
        """
        try:
            tasks_collection = self.db["asana_tasks"]
            
            # Fetch all tasks from Asana
            asana_tasks = await asana_service.get_all_tasks()
            
            new_tasks = 0
            updated_tasks = 0
            
            for task in asana_tasks:
                task_gid = task.get("gid")
                if not task_gid:
                    continue
                
                # Prepare task document
                task_doc = {
                    "asana_gid": task_gid,
                    "name": task.get("name"),
                    "notes": task.get("notes"),
                    "completed": task.get("completed"),
                    "completed_at": task.get("completed_at"),
                    "created_at": task.get("created_at"),
                    "modified_at": task.get("modified_at"),
                    "due_on": task.get("due_on"),
                    "assignee": task.get("assignee"),
                    "tags": task.get("tags"),
                    "custom_fields": task.get("custom_fields"),
                    "parent": task.get("parent"),
                    "project_info": task.get("project_info"),
                    "workspace_info": task.get("workspace_info"),
                    "synced_at": datetime.utcnow(),
                    "raw_data": task
                }
                
                # Upsert task
                result = await tasks_collection.replace_one(
                    {"asana_gid": task_gid},
                    task_doc,
                    upsert=True
                )
                
                if result.upserted_id:
                    new_tasks += 1
                elif result.modified_count > 0:
                    updated_tasks += 1
            
            logger.info(f"Tasks sync completed: {new_tasks} new, {updated_tasks} updated")
            return {"new_tasks": new_tasks, "updated_tasks": updated_tasks}
            
        except Exception as e:
            logger.error(f"Error syncing tasks: {e}")
            raise
    
    async def sync_teams(self, asana_service: AsanaService) -> Dict[str, int]:
        """
        Sync Asana teams to database
        
        Args:
            asana_service: Asana service instance
            
        Returns:
            Dict with sync results
        """
        try:
            teams_collection = self.db["asana_teams"]
            
            # Get all workspaces first
            workspaces = await asana_service.get_workspaces()
            
            new_teams = 0
            updated_teams = 0
            
            for workspace in workspaces:
                workspace_gid = workspace.get("gid")
                if not workspace_gid:
                    continue
                
                try:
                    # Get teams for this workspace
                    teams = await asana_service.get_teams(workspace_gid)
                    
                    for team in teams:
                        team_gid = team.get("gid")
                        if not team_gid:
                            continue
                        
                        # Prepare team document
                        team_doc = {
                            "asana_gid": team_gid,
                            "name": team.get("name"),
                            "description": team.get("description"),
                            "organization": team.get("organization"),
                            "workspace": {
                                "gid": workspace_gid,
                                "name": workspace.get("name")
                            },
                            "synced_at": datetime.utcnow(),
                            "raw_data": team
                        }
                        
                        # Upsert team
                        result = await teams_collection.replace_one(
                            {"asana_gid": team_gid},
                            team_doc,
                            upsert=True
                        )
                        
                        if result.upserted_id:
                            new_teams += 1
                        elif result.modified_count > 0:
                            updated_teams += 1
                            
                except AsanaConnectionError as e:
                    logger.warning(f"Failed to fetch teams for workspace {workspace_gid}: {e}")
                    continue
            
            logger.info(f"Teams sync completed: {new_teams} new, {updated_teams} updated")
            return {"new_teams": new_teams, "updated_teams": updated_teams}
            
        except Exception as e:
            logger.error(f"Error syncing teams: {e}")
            raise
    
    async def sync_all_information(self, asana_service: AsanaService) -> Dict[str, Any]:
        """
        Comprehensive sync of all Asana information
        
        Args:
            asana_service: Asana service instance
            
        Returns:
            Dict with comprehensive sync results
        """
        sync_started = datetime.utcnow().isoformat()
        phases_completed = []
        phases_failed = []
        results = {}
        
        # Phase 1: Sync Workspaces
        try:
            logger.info("Starting Asana workspaces sync")
            workspace_results = await self.sync_workspaces(asana_service)
            results["workspaces"] = workspace_results
            phases_completed.append("workspaces")
            logger.info("Asana workspaces sync completed successfully")
        except Exception as e:
            logger.error(f"Asana workspaces sync failed: {e}")
            phases_failed.append("workspaces")
            results["workspaces"] = {"error": str(e)}
        
        # Phase 2: Sync Projects
        try:
            logger.info("Starting Asana projects sync")
            project_results = await self.sync_projects(asana_service)
            results["projects"] = project_results
            phases_completed.append("projects")
            logger.info("Asana projects sync completed successfully")
        except Exception as e:
            logger.error(f"Asana projects sync failed: {e}")
            phases_failed.append("projects")
            results["projects"] = {"error": str(e)}
        
        # Phase 3: Sync Tasks
        try:
            logger.info("Starting Asana tasks sync")
            tasks_results = await self.sync_tasks(asana_service)
            results["tasks"] = tasks_results
            phases_completed.append("tasks")
            logger.info("Asana tasks sync completed successfully")
        except Exception as e:
            logger.error(f"Asana tasks sync failed: {e}")
            phases_failed.append("tasks")
            results["tasks"] = {"error": str(e)}
        
        # Phase 4: Sync Teams
        try:
            logger.info("Starting Asana teams sync")
            teams_results = await self.sync_teams(asana_service)
            results["teams"] = teams_results
            phases_completed.append("teams")
            logger.info("Asana teams sync completed successfully")
        except Exception as e:
            logger.error(f"Asana teams sync failed: {e}")
            phases_failed.append("teams")
            results["teams"] = {"error": str(e)}
        
        # Determine overall status
        total_phases = 4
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

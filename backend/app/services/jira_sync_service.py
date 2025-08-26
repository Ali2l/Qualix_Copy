"""
JIRA synchronization service for Qualix
Handles syncing JIRA data to tenant databases
"""
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from pymongo.database import Database

from .jira_service import JIRAService, JIRAConnectionError, JIRAAuthenticationError

logger = logging.getLogger(__name__)


class JIRASyncService:
    """Service for synchronizing JIRA data to tenant databases"""
    
    def __init__(self, db: Database):
        """
        Initialize JIRA sync service
        
        Args:
            db: Tenant database instance
        """
        self.db = db
    
    async def sync_projects(self, jira_service: JIRAService) -> Dict[str, Any]:
        """
        Sync JIRA projects to projects collection
        
        Args:
            jira_service: Configured JIRA service instance
            
        Returns:
            Dictionary with sync results
        """
        try:
            logger.info("Starting JIRA projects sync")
            
            # Fetch projects from JIRA
            jira_projects = await jira_service.get_projects()
            
            projects_collection = self.db.projects
            sync_results = {
                "total_fetched": len(jira_projects),
                "new_projects": 0,
                "updated_projects": 0,
                "errors": []
            }
            
            for jira_project in jira_projects:
                try:
                    project_doc = self._map_jira_project_to_doc(jira_project)
                    
                    # Check if project already exists
                    existing = await projects_collection.find_one({"jira_id": jira_project["id"]})
                    
                    if existing:
                        # Update existing project
                        await projects_collection.update_one(
                            {"jira_id": jira_project["id"]},
                            {"$set": project_doc}
                        )
                        sync_results["updated_projects"] += 1
                        logger.debug(f"Updated project: {jira_project['key']}")
                    else:
                        # Insert new project
                        await projects_collection.insert_one(project_doc)
                        sync_results["new_projects"] += 1
                        logger.debug(f"Added new project: {jira_project['key']}")
                        
                except Exception as e:
                    error_msg = f"Error syncing project {jira_project.get('key', 'unknown')}: {str(e)}"
                    logger.error(error_msg)
                    sync_results["errors"].append(error_msg)
            
            logger.info(f"Projects sync completed: {sync_results}")
            return sync_results
            
        except Exception as e:
            logger.error(f"JIRA projects sync failed: {e}")
            return {
                "total_fetched": 0,
                "new_projects": 0,
                "updated_projects": 0,
                "errors": [str(e)]
            }
    
    async def sync_issues(self, jira_service: JIRAService) -> Dict[str, Any]:
        """
        Sync JIRA issues to appropriate collections (epics, tasks, raw_all_issues)
        
        Args:
            jira_service: Configured JIRA service instance
            
        Returns:
            Dictionary with sync results
        """
        try:
            logger.info("Starting JIRA issues sync")
            
            # Fetch all issues from JIRA
            jira_issues = await jira_service.get_all_issues()
            
            sync_results = {
                "total_fetched": len(jira_issues),
                "epics": {"new": 0, "updated": 0},
                "tasks": {"new": 0, "updated": 0},
                "raw_all_issues": {"new": 0, "updated": 0},
                "errors": []
            }
            
            for jira_issue in jira_issues:
                try:
                    issue_doc = self._map_jira_issue_to_doc(jira_issue)
                    issue_type = jira_issue["fields"]["issuetype"]["name"].lower()
                    
                    # Determine target collection based on issue type
                    if issue_type == "epic":
                        collection = self.db.epics
                        result_key = "epics"
                    elif issue_type == "task":
                        collection = self.db.tasks
                        result_key = "tasks"
                    else:
                        # All other issue types go to raw_all_issues
                        collection = self.db.raw_all_issues
                        result_key = "raw_all_issues"
                    
                    # Check if issue already exists
                    existing = await collection.find_one({"jira_id": jira_issue["id"]})
                    
                    if existing:
                        # Update existing issue
                        await collection.update_one(
                            {"jira_id": jira_issue["id"]},
                            {"$set": issue_doc}
                        )
                        sync_results[result_key]["updated"] += 1
                        logger.debug(f"Updated {issue_type}: {jira_issue['key']}")
                    else:
                        # Insert new issue
                        await collection.insert_one(issue_doc)
                        sync_results[result_key]["new"] += 1
                        logger.debug(f"Added new {issue_type}: {jira_issue['key']}")
                        
                except Exception as e:
                    error_msg = f"Error syncing issue {jira_issue.get('key', 'unknown')}: {str(e)}"
                    logger.error(error_msg)
                    sync_results["errors"].append(error_msg)
            
            logger.info(f"Issues sync completed: {sync_results}")
            return sync_results
            
        except Exception as e:
            logger.error(f"JIRA issues sync failed: {e}")
            return {
                "total_fetched": 0,
                "epics": {"new": 0, "updated": 0},
                "tasks": {"new": 0, "updated": 0},
                "raw_all_issues": {"new": 0, "updated": 0},
                "errors": [str(e)]
            }
    
    async def sync_project_issues(self, jira_service: JIRAService, project_key: str) -> Dict[str, Any]:
        """
        Sync issues for a specific project
        
        Args:
            jira_service: Configured JIRA service instance
            project_key: JIRA project key
            
        Returns:
            Dictionary with sync results
        """
        try:
            logger.info(f"Starting JIRA issues sync for project: {project_key}")
            
            # Fetch issues for specific project
            jira_issues = await jira_service.get_all_issues_for_project(project_key)
            
            sync_results = {
                "project_key": project_key,
                "total_fetched": len(jira_issues),
                "epics": {"new": 0, "updated": 0},
                "tasks": {"new": 0, "updated": 0},
                "raw_all_issues": {"new": 0, "updated": 0},
                "errors": []
            }
            
            for jira_issue in jira_issues:
                try:
                    issue_doc = self._map_jira_issue_to_doc(jira_issue)
                    issue_type = jira_issue["fields"]["issuetype"]["name"].lower()
                    
                    # Determine target collection based on issue type
                    if issue_type == "epic":
                        collection = self.db.epics
                        result_key = "epics"
                    elif issue_type == "task":
                        collection = self.db.tasks
                        result_key = "tasks"
                    else:
                        # All other issue types go to raw_all_issues
                        collection = self.db.raw_all_issues
                        result_key = "raw_all_issues"
                    
                    # Check if issue already exists
                    existing = await collection.find_one({"jira_id": jira_issue["id"]})
                    
                    if existing:
                        # Update existing issue
                        await collection.update_one(
                            {"jira_id": jira_issue["id"]},
                            {"$set": issue_doc}
                        )
                        sync_results[result_key]["updated"] += 1
                    else:
                        # Insert new issue
                        await collection.insert_one(issue_doc)
                        sync_results[result_key]["new"] += 1
                        
                except Exception as e:
                    error_msg = f"Error syncing issue {jira_issue.get('key', 'unknown')}: {str(e)}"
                    logger.error(error_msg)
                    sync_results["errors"].append(error_msg)
            
            logger.info(f"Project {project_key} issues sync completed: {sync_results}")
            return sync_results
            
        except Exception as e:
            logger.error(f"JIRA project {project_key} issues sync failed: {e}")
            return {
                "project_key": project_key,
                "total_fetched": 0,
                "epics": {"new": 0, "updated": 0},
                "tasks": {"new": 0, "updated": 0},
                "raw_all_issues": {"new": 0, "updated": 0},
                "errors": [str(e)]
            }
    
    def _map_jira_project_to_doc(self, jira_project: Dict[str, Any]) -> Dict[str, Any]:
        """
        Map JIRA project to database document
        
        Args:
            jira_project: JIRA project data
            
        Returns:
            Database document for project
        """
        return {
            "jira_id": jira_project["id"],
            "jira_key": jira_project["key"],
            "name": jira_project["name"],
            "description": jira_project.get("description", ""),
            "project_type": jira_project.get("projectTypeKey", ""),
            "lead": jira_project.get("lead", {}).get("displayName", ""),
            "sync_source": "jira",
            "last_synced": datetime.utcnow(),
            "created_at": datetime.utcnow()
        }
    
    def _map_jira_issue_to_doc(self, jira_issue: Dict[str, Any]) -> Dict[str, Any]:
        """
        Map JIRA issue to database document
        
        Args:
            jira_issue: JIRA issue data
            
        Returns:
            Database document for issue
        """
        fields = jira_issue["fields"]
        
        # Extract plain text description from complex JIRA ADF structure
        description_text = self._extract_text_from_jira_description(fields.get("description", ""))
        
        return {
            "jira_id": jira_issue["id"],
            "jira_key": jira_issue["key"],
            "project_jira_id": fields["project"]["id"],
            "project_key": fields["project"]["key"],
            "title": fields["summary"],
            "description": description_text,
            "jira_issue_type": fields["issuetype"]["name"],
            "status": fields["status"]["name"],
            "priority": fields.get("priority", {}).get("name", ""),
            "assignee": fields.get("assignee", {}).get("displayName", "") if fields.get("assignee") else "",
            "reporter": fields.get("reporter", {}).get("displayName", "") if fields.get("reporter") else "",
            "created": fields.get("created"),
            "updated": fields.get("updated"),
            "sync_source": "jira",
            "last_synced": datetime.utcnow(),
            "synced_at": datetime.utcnow(),
            "created_at": fields.get("created"),  # Add created_at for sorting compatibility
            "updated_at": fields.get("updated")   # Add updated_at for sorting compatibility
        }
    
    def _extract_text_from_jira_description(self, description_data) -> str:
        """
        Extract plain text from JIRA's Atlassian Document Format (ADF) description.
        
        Args:
            description_data: JIRA description in ADF format or string
            
        Returns:
            Plain text string
        """
        if not description_data:
            return ""
            
        # If it's already a string, return as-is
        if isinstance(description_data, str):
            return description_data
            
        # If it's a dict with ADF structure, extract text
        if isinstance(description_data, dict):
            return self._extract_text_from_adf_node(description_data)
            
        return str(description_data)
    
    def _extract_text_from_adf_node(self, node) -> str:
        """
        Recursively extract text from ADF node structure.
        
        Args:
            node: ADF node (dict)
            
        Returns:
            Extracted text
        """
        if not isinstance(node, dict):
            return ""
            
        text_parts = []
        
        # If node has direct text content
        if "text" in node:
            text_parts.append(node["text"])
            
        # If node has content array, process each child
        if "content" in node and isinstance(node["content"], list):
            for child in node["content"]:
                child_text = self._extract_text_from_adf_node(child)
                if child_text:
                    text_parts.append(child_text)
        
        # Join text parts with appropriate spacing
        result = " ".join(text_parts).strip()
        
        # Add line breaks for certain node types
        node_type = node.get("type", "")
        if node_type in ["paragraph", "heading"] and result:
            result += "\n"
            
        return result
    
    async def get_jira_config(self) -> Optional[Dict[str, Any]]:
        """
        Get JIRA configuration from tenant settings
        
        Returns:
            JIRA configuration dictionary or None if not configured
        """
        try:
            settings_collection = self.db.tenant_settings
            db_name = self.db.name
            
            logger.info(f"LOAD_SERVICE: Loading JIRA config from database {db_name}")
            
            # Try both field names for backward compatibility
            jira_config = await settings_collection.find_one({"type": "jira_integration"})
            if not jira_config:
                jira_config = await settings_collection.find_one({"setting_type": "jira_integration"})
                logger.info(f"LOAD_SERVICE: Tried fallback field, found: {jira_config is not None}")
            
            logger.info(f"LOAD_SERVICE: Found config: {jira_config}")
            
            if jira_config and jira_config.get("enabled", False):
                config = {
                    "base_url": jira_config.get("base_url"),
                    "email": jira_config.get("email"),
                    "api_token": jira_config.get("api_token"),
                    "enabled": jira_config.get("enabled", False)
                }
                logger.info(f"LOAD_SERVICE: Returning enabled config: {config}")
                return config
            
            logger.info("LOAD_SERVICE: No enabled config found")
            return None
            
        except Exception as e:
            logger.error(f"Error getting JIRA config: {e}")
            return None
    
    async def save_jira_config(self, base_url: str, email: str, api_token: str, enabled: bool = True) -> bool:
        """
        Save JIRA configuration to tenant settings
        
        Args:
            base_url: JIRA base URL
            email: User email
            api_token: JIRA API token
            enabled: Whether integration is enabled
            
        Returns:
            True if saved successfully
        """
        try:
            settings_collection = self.db.tenant_settings
            db_name = self.db.name
            
            logger.info(f"SAVE_SERVICE: Saving JIRA config to database {db_name}")
            
            config_doc = {
                "type": "jira_integration",
                "base_url": base_url,
                "email": email,
                "api_token": api_token,
                "enabled": enabled,
                "updated_at": datetime.utcnow(),
                "created_at": datetime.utcnow()
            }
            
            logger.info(f"SAVE_SERVICE: Config document: {config_doc}")
            
            # Upsert the configuration using "type" field for consistency
            result = await settings_collection.update_one(
                {"type": "jira_integration"},
                {"$set": config_doc},
                upsert=True
            )
            
            logger.info(f"SAVE_SERVICE: Database operation result - matched: {result.matched_count}, modified: {result.modified_count}, upserted_id: {result.upserted_id}")
            
            # Verify the save by reading it back
            saved_config = await settings_collection.find_one({"type": "jira_integration"})
            logger.info(f"SAVE_SERVICE: Verification read: {saved_config}")
            
            logger.info("JIRA configuration saved successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error saving JIRA config: {e}")
            return False

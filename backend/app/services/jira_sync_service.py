"""
JIRA synchronization service for Qualix
Handles syncing JIRA data to tenant databases
"""
import logging
import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime
from pymongo.database import Database

from .jira_service import JIRAService, JIRAConnectionError, JIRAAuthenticationError

class JIRASyncService:
    """Service for synchronizing JIRA data to tenant databases"""
    
    def __init__(self, db: Database):
        """
        Initialize JIRA sync service
        
        Args:
            db: Tenant database instance
        """
        self.db = db
        self.logger = logging.getLogger(__name__)
        
        # Sprint custom field ID - replace with your actual Sprint field id
        self.SPRINT_FIELD = "customfield_10020"
        
        # Map issue types to collections
        self.ISSUE_TYPE_COLLECTIONS = {
            "Epic": "epics",
            "Story": "raw_user_stories",
            "User Story": "raw_user_stories",
            "Task": "tasks",
            "Sub-task": "tasks",
            "Subtask": "tasks",
            "Bug": "bugs",
            "Improvement": "improvements",
            "New Feature": "features"
        }
        
        # Default collection for unmapped issue types
        self.DEFAULT_COLLECTION = "other_issues"
        
        # JQL search fields to retrieve
        self.JQL_FIELDS = [
            "project", "summary", "description", "status", "issuetype", 
            "priority", "assignee", "reporter", "created", "updated",
            "resolution", "resolutiondate", "components", "labels",
            self.SPRINT_FIELD, "fixVersions", "parent", "issuelinks"
        ]

    def _escape_jql_string(self, s: str) -> str:
        """Escape special characters in JQL string values."""
        return s.replace('"', r'\"')
    
    def _get_collection_for_issue_type(self, issue_type: str) -> str:
        """Get the appropriate collection name for an issue type."""
        return self.ISSUE_TYPE_COLLECTIONS.get(issue_type, self.DEFAULT_COLLECTION)
    
    def _extract_base_issue_data(self, issue: Dict[str, Any]) -> Dict[str, Any]:
        """Extract base fields from JIRA issue for storage."""
        fields = issue.get("fields", {})
        
        return {
            "jira_key": issue.get("key"),
            "jira_id": issue.get("id"),
            "title": fields.get("summary", ""),
            "description": self._parse_description(fields.get("description")),
            "status": (fields.get("status") or {}).get("name"),
            "jira_issue_type": (fields.get("issuetype") or {}).get("name"),
            "priority": (fields.get("priority") or {}).get("name"),
            "project_key": (fields.get("project") or {}).get("key"),
            "project_jira_id": (fields.get("project") or {}).get("id"),
            "project_name": (fields.get("project") or {}).get("name"),
            "assignee": self._extract_user_info(fields.get("assignee")),
            "reporter": self._extract_user_info(fields.get("reporter")),
            "created_at": fields.get("created"),
            "updated_at": fields.get("updated"),
            "resolution": (fields.get("resolution") or {}).get("name"),
            "resolution_date": fields.get("resolutiondate"),
            "components": [{"id": c.get("id"), "name": c.get("name")} for c in fields.get("components", [])],
            "labels": fields.get("labels", []),
            "parent_key": (fields.get("parent") or {}).get("key"),
            "issue_links": self._extract_issue_links(fields.get("issuelinks", [])),
            "jira_sprints": [],  # Will be populated by sprint-specific searches
            "jira_versions": [], # Will be populated by version-specific searches
            "sync_source": "jira",
            "last_synced": datetime.utcnow().isoformat(),
        }
    
    def _extract_user_info(self, user_data: Optional[Dict]) -> Optional[Dict]:
        """Extract user information from JIRA user object."""
        if not user_data:
            return None
        return {
            "account_id": user_data.get("accountId"),
            "display_name": user_data.get("displayName"),
            "email": user_data.get("emailAddress")
        }
    
    def _extract_issue_links(self, links: List[Dict]) -> List[Dict]:
        """Extract issue link information."""
        extracted_links = []
        for link in links:
            link_type = link.get("type", {}).get("name", "")
            if "inwardIssue" in link:
                extracted_links.append({
                    "key": link["inwardIssue"].get("key"),
                    "relationship": f"is {link_type} of",
                    "direction": "inward"
                })
            if "outwardIssue" in link:
                extracted_links.append({
                    "key": link["outwardIssue"].get("key"), 
                    "relationship": f"{link_type}",
                    "direction": "outward"
                })
        return extracted_links

    async def _upsert_issue_in_datastore(
        self, 
        issue_key: str, 
        base_fields: Dict[str, Any],
        add_sprint: Optional[Dict[str, str]] = None,
        add_version: Optional[Dict[str, str]] = None
    ) -> None:
        """
        Upsert issue with sprint/version merging and deduplication.
        
        Args:
            issue_key: JIRA issue key (e.g., "PROJ-123")
            base_fields: Base issue data
            add_sprint: Sprint to add {"id": "123", "name": "Sprint X"}
            add_version: Version to add {"id": "10001", "name": "v1.0"}
        """
        try:
            # Determine collection based on issue type
            issue_type = base_fields.get("jira_issue_type", "")
            collection_name = self._get_collection_for_issue_type(issue_type)
            collection = self.db[collection_name]
            
            # Find existing issue by JIRA key
            existing = await collection.find_one({"jira_key": issue_key})
            
            if existing:
                # Update existing issue - merge base fields and add sprint/version
                update_fields = {**base_fields}
                
                # Merge sprints array with deduplication
                existing_sprints = existing.get("jira_sprints", [])
                if add_sprint:
                    sprint_ids = {s.get("id") for s in existing_sprints}
                    if add_sprint["id"] not in sprint_ids:
                        existing_sprints.append(add_sprint)
                update_fields["jira_sprints"] = existing_sprints
                
                # Merge versions array with deduplication  
                existing_versions = existing.get("jira_versions", [])
                if add_version:
                    version_ids = {v.get("id") for v in existing_versions}
                    if add_version["id"] not in version_ids:
                        existing_versions.append(add_version)
                update_fields["jira_versions"] = existing_versions
                
                await collection.update_one(
                    {"jira_key": issue_key},
                    {"$set": update_fields}
                )
                self.logger.debug(f"Updated existing issue {issue_key} in {collection_name}")
                
            else:
                # Insert new issue
                new_issue = {**base_fields}
                
                if add_sprint:
                    new_issue["jira_sprints"] = [add_sprint]
                if add_version:
                    new_issue["jira_versions"] = [add_version]
                    
                await collection.insert_one(new_issue)
                self.logger.debug(f"Inserted new issue {issue_key} in {collection_name}")
                
        except Exception as e:
            self.logger.error(f"Error upserting issue {issue_key}: {e}")
            raise

    async def _jql_search_all(self, jira_service: JIRAService, jql: str, fields: List[str]) -> List[Dict[str, Any]]:
        """
        Execute JQL search with pagination and retry logic.
        
        Args:
            jira_service: JIRA service instance
            jql: JQL query string
            fields: Fields to retrieve
            
        Returns:
            List of all matching issues
        """
        all_issues = []
        start_at = 0
        max_results = 100
        max_retries = 3
        
        while True:
            retry_count = 0
            while retry_count < max_retries:
                try:
                    # Execute JQL search with pagination
                    response = await jira_service.search_issues_jql(
                        jql=jql,
                        fields=fields,
                        start_at=start_at,
                        max_results=max_results
                    )
                    
                    issues = response.get("issues", [])
                    all_issues.extend(issues)
                    
                    # Check if we have more results
                    total = response.get("total", 0)
                    if start_at + len(issues) >= total:
                        return all_issues
                        
                    start_at += len(issues)
                    break
                    
                except Exception as e:
                    retry_count += 1
                    self.logger.warning(f"JQL search failed (attempt {retry_count}/{max_retries}): {e}")
                    if retry_count >= max_retries:
                        raise
                    # Simple exponential backoff
                    await asyncio.sleep(2 ** retry_count)
        
        return all_issues

    async def _get_projects_sprints_mapping(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get mapping of projects to their sprints from database.
        
        Returns:
            Dict with project keys as keys and list of sprints as values
            Format: {"PROJ": [{"id": "123", "name": "Sprint 1"}, ...], ...}
        """
        projects_sprints = {}
        try:
            # Get all projects
            projects_cursor = self.db.projects.find({}, {"jira_key": 1, "_id": 1})
            async for project in projects_cursor:
                project_key = project.get("jira_key")
                if not project_key:
                    continue
                    
                # Get sprints for this project
                sprints_cursor = self.db.sprints.find(
                    {"project_key": project_key},
                    {"jira_id": 1, "name": 1}
                )
                sprints = []
                async for sprint in sprints_cursor:
                    sprint_data = {
                        "id": sprint.get("jira_id"),
                        "name": sprint.get("name", "")
                    }
                    if sprint_data["id"]:
                        sprints.append(sprint_data)
                
                if sprints:
                    projects_sprints[project_key] = sprints
                    
        except Exception as e:
            self.logger.error(f"Error getting projects-sprints mapping: {e}")
            
        return projects_sprints

    async def _get_projects_versions_mapping(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get mapping of projects to their versions from database.
        
        Returns:
            Dict with project keys as keys and list of versions as values
            Format: {"PROJ": [{"id": "10001", "name": "v1.0"}, ...], ...}
        """
        projects_versions = {}
        try:
            # Get all projects
            projects_cursor = self.db.projects.find({}, {"jira_key": 1, "_id": 1})
            async for project in projects_cursor:
                project_key = project.get("jira_key")
                if not project_key:
                    continue
                    
                # Get versions for this project
                versions_cursor = self.db.versions.find(
                    {"project_key": project_key},
                    {"jira_id": 1, "name": 1}
                )
                versions = []
                async for version in versions_cursor:
                    version_data = {
                        "id": version.get("jira_id"),
                        "name": version.get("name", "")
                    }
                    if version_data["id"]:
                        versions.append(version_data)
                
                if versions:
                    projects_versions[project_key] = versions
                    
        except Exception as e:
            self.logger.error(f"Error getting projects-versions mapping: {e}")
            
        return projects_versions
    
    async def sync_projects(self, jira_service: JIRAService) -> Dict[str, Any]:
        """
        Sync JIRA projects to projects collection
        
        Args:
            jira_service: Configured JIRA service instance
            
        Returns:
            Dictionary with sync results
        """
        try:
            self.logger.info("Starting JIRA projects sync")
            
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
                    
                    # Check if project already exists by JIRA ID or key
                    existing = await projects_collection.find_one({
                        "$or": [
                            {"jira_id": jira_project["id"]},
                            {"jira_key": jira_project["key"]}
                        ]
                    })
                    
                    if existing:
                        # Update existing project, preserve created_at
                        project_doc["created_at"] = existing.get("created_at", project_doc["created_at"])
                        await projects_collection.update_one(
                            {"_id": existing["_id"]},
                            {"$set": project_doc}
                        )
                        sync_results["updated_projects"] += 1
                        self.logger.debug(f"Updated project: {jira_project['key']}")
                    else:
                        # Insert new project
                        await projects_collection.insert_one(project_doc)
                        sync_results["new_projects"] += 1
                        self.logger.debug(f"Added new project: {jira_project['key']}")
                        
                except Exception as e:
                    error_msg = f"Error syncing project {jira_project.get('key', 'unknown')}: {str(e)}"
                    self.logger.error(error_msg)
                    sync_results["errors"].append(error_msg)
            
            self.logger.info(f"Projects sync completed: {sync_results}")
            return sync_results
            
        except Exception as e:
            self.logger.error(f"JIRA projects sync failed: {e}")
            return {
                "total_fetched": 0,
                "new_projects": 0,
                "updated_projects": 0,
                "errors": [str(e)]
            }
    
    async def sync_issues(self, jira_service: JIRAService) -> Dict[str, Any]:
        """
        Enhanced JIRA issues sync with project×sprint and project×version loops.
        Issues are separated by type into appropriate collections with sprint/version mapping.
        
        Args:
            jira_service: Configured JIRA service instance
            
        Returns:
            Dictionary with sync results
        """
        try:
            self.logger.info("Starting enhanced JIRA issues sync with project×sprint/version loops")
            
            sync_results = {
                "total_issues_processed": 0,
                "new_issues": 0,
                "updated_issues": 0,
                "collections_used": set(),
                "projects_processed": 0,
                "sprints_processed": 0, 
                "versions_processed": 0,
                "errors": []
            }
            
            # Get projects, sprints, and versions from database
            projects_sprints = await self._get_projects_sprints_mapping()
            projects_versions = await self._get_projects_versions_mapping()
            
            self.logger.info(f"Processing {len(projects_sprints)} projects with sprints, {len(projects_versions)} projects with versions")
            
            # Loop: projects × sprints
            for proj_key, sprints in projects_sprints.items():
                sync_results["projects_processed"] += 1
                for sprint in sprints:
                    sync_results["sprints_processed"] += 1
                    try:
                        jql = f'project = "{proj_key}" AND sprint = {sprint["id"]}'
                        self.logger.debug(f"Searching with JQL: {jql}")
                        
                        issues = await self._jql_search_all(jira_service, jql, self.JQL_FIELDS)
                        
                        for issue in issues:
                            base_fields = self._extract_base_issue_data(issue)
                            await self._upsert_issue_in_datastore(
                                issue_key=issue["key"],
                                base_fields=base_fields,
                                add_sprint={"id": str(sprint["id"]), "name": sprint["name"]},
                                add_version=None
                            )
                            sync_results["total_issues_processed"] += 1
                            
                            # Track collection used
                            issue_type = base_fields.get("jira_issue_type", "")
                            collection_name = self._get_collection_for_issue_type(issue_type)
                            sync_results["collections_used"].add(collection_name)
                            
                    except Exception as e:
                        error_msg = f"Error processing project {proj_key}, sprint {sprint['name']}: {str(e)}"
                        self.logger.error(error_msg)
                        sync_results["errors"].append(error_msg)

            # Loop: projects × versions  
            for proj_key, versions in projects_versions.items():
                if proj_key not in [p for p in projects_sprints.keys()]:
                    sync_results["projects_processed"] += 1
                    
                for version in versions:
                    sync_results["versions_processed"] += 1
                    try:
                        version_name_escaped = self._escape_jql_string(version["name"])
                        jql = f'project = "{proj_key}" AND fixVersion = "{version_name_escaped}"'
                        self.logger.debug(f"Searching with JQL: {jql}")
                        
                        issues = await self._jql_search_all(jira_service, jql, self.JQL_FIELDS)
                        
                        for issue in issues:
                            base_fields = self._extract_base_issue_data(issue)
                            await self._upsert_issue_in_datastore(
                                issue_key=issue["key"],
                                base_fields=base_fields,
                                add_sprint=None,
                                add_version={"id": str(version["id"]), "name": version["name"]}
                            )
                            sync_results["total_issues_processed"] += 1
                            
                            # Track collection used
                            issue_type = base_fields.get("jira_issue_type", "")
                            collection_name = self._get_collection_for_issue_type(issue_type)
                            sync_results["collections_used"].add(collection_name)
                            
                    except Exception as e:
                        error_msg = f"Error processing project {proj_key}, version {version['name']}: {str(e)}"
                        self.logger.error(error_msg)
                        sync_results["errors"].append(error_msg)
            
            # Convert set to list for JSON serialization
            sync_results["collections_used"] = list(sync_results["collections_used"])
            
            self.logger.info(f"Enhanced issues sync completed: {sync_results}")
            return sync_results
            
        except Exception as e:
            self.logger.error(f"Enhanced JIRA issues sync failed: {e}")
            return {
                "total_issues_processed": 0,
                "new_issues": 0,
                "updated_issues": 0,
                "collections_used": [],
                "projects_processed": 0,
                "sprints_processed": 0,
                "versions_processed": 0,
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
            self.logger.info(f"Starting JIRA issues sync for project: {project_key}")
            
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
                    self.logger.error(error_msg)
                    sync_results["errors"].append(error_msg)
            
            self.logger.info(f"Project {project_key} issues sync completed: {sync_results}")
            return sync_results
            
        except Exception as e:
            self.logger.error(f"JIRA project {project_key} issues sync failed: {e}")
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
    
    def _map_jira_board_to_doc(self, jira_board: Dict[str, Any]) -> Dict[str, Any]:
        """
        Map JIRA board to database document
        
        Args:
            jira_board: JIRA board data
            
        Returns:
            Database document for board
        """
        location = jira_board.get("location", {})
        return {
            "jira_id": str(jira_board["id"]),
            "name": jira_board["name"],
            "type": jira_board.get("type", ""),
            "jira_project_id": location.get("projectId", "") if location else "",
            "project_key": location.get("projectKey", "") if location else "",
            "location_type": location.get("locationType", "") if location else "",
            "sync_source": "jira",
            "last_synced": datetime.utcnow(),
            "created_at": datetime.utcnow()
        }
    
    def _map_jira_sprint_to_doc(self, jira_sprint: Dict[str, Any], board: Dict[str, Any]) -> Dict[str, Any]:
        """
        Map JIRA sprint to database document
        
        Args:
            jira_sprint: JIRA sprint data
            board: Associated board document
            
        Returns:
            Database document for sprint
        """
        return {
            "jira_id": str(jira_sprint["id"]),
            "jira_board_id": board["jira_id"],
            "jira_project_id": board.get("jira_project_id", ""),
            "project_key": board.get("project_key", ""),
            "name": jira_sprint["name"],
            "state": jira_sprint.get("state", "").lower(),
            "start_date": jira_sprint.get("startDate"),
            "end_date": jira_sprint.get("endDate"),
            "complete_date": jira_sprint.get("completeDate"),
            "goal": jira_sprint.get("goal", ""),
            "sync_source": "jira",
            "last_synced": datetime.utcnow(),
            "created_at": datetime.utcnow()
        }
    
    def _map_jira_version_to_doc(self, jira_version: Dict[str, Any], project: Dict[str, Any]) -> Dict[str, Any]:
        """
        Map JIRA version to database document
        
        Args:
            jira_version: JIRA version data
            project: Associated project document
            
        Returns:
            Database document for version
        """
        return {
            "jira_id": str(jira_version["id"]),
            "jira_project_id": project["jira_id"],
            "project_key": project["jira_key"],
            "name": jira_version["name"],
            "description": jira_version.get("description", ""),
            "archived": jira_version.get("archived", False),
            "released": jira_version.get("released", False),
            "release_date": jira_version.get("releaseDate"),
            "start_date": jira_version.get("startDate"),
            "sync_source": "jira",
            "last_synced": datetime.utcnow(),
            "created_at": datetime.utcnow()
        }
    
    def _map_jira_issue_to_comprehensive_doc(self, jira_issue: Dict[str, Any]) -> Dict[str, Any]:
        """
        Map JIRA issue to comprehensive database document for raw_all_issues collection
        
        Args:
            jira_issue: JIRA issue data
            
        Returns:
            Comprehensive database document for issue
        """
        fields = jira_issue["fields"]
        
        # Extract plain text description from complex JIRA ADF structure
        description_text = self._extract_text_from_jira_description(fields.get("description", ""))
        
        # Extract sprint information
        sprint_info = self._extract_sprint_info(fields)
        
        # Extract version information
        version_info = self._extract_version_info(fields)
        
        return {
            "jira_id": jira_issue["id"],
            "jira_key": jira_issue["key"],
            "project_jira_id": fields["project"]["id"],
            "project_key": fields["project"]["key"],
            "title": fields["summary"],
            "description": description_text,
            "jira_issue_type": fields["issuetype"]["name"],
            "status": fields["status"]["name"],
            "priority": fields.get("priority", {}).get("name", "") if fields.get("priority") else "",
            "assignee": fields.get("assignee", {}).get("displayName", "") if fields.get("assignee") else "",
            "reporter": fields.get("reporter", {}).get("displayName", "") if fields.get("reporter") else "",
            "labels": fields.get("labels", []),
            "components": [comp["name"] for comp in fields.get("components", [])],
            "created": fields.get("created"),
            "updated": fields.get("updated"),
            
            # Sprint and version relationships
            "jira_sprint_ids": sprint_info["sprint_ids"],
            "jira_sprint_names": sprint_info["sprint_names"],
            "jira_version_ids": version_info["version_ids"],
            "jira_version_names": version_info["version_names"],
            
            "sync_source": "jira",
            "last_synced": datetime.utcnow(),
            "synced_at": datetime.utcnow(),
            "created_at": fields.get("created"),
            "updated_at": fields.get("updated")
        }
    
    def _extract_sprint_info(self, fields: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        Extract sprint information from JIRA issue fields
        
        Args:
            fields: JIRA issue fields
            
        Returns:
            Dictionary with sprint_ids and sprint_names lists
        """
        sprint_ids = []
        sprint_names = []
        
        # Check multiple possible sprint field locations
        sprint_sources = [
            fields.get("sprint"),
            fields.get("customfield_10016"),  # Common Atlassian Cloud sprint field
            fields.get("customfield_10020"),  # Another common sprint field
            fields.get("sprints")
        ]
        
        for sprint_data in sprint_sources:
            if not sprint_data:
                continue
                
            if isinstance(sprint_data, list):
                for sprint in sprint_data:
                    if isinstance(sprint, dict):
                        if sprint.get("id"):
                            sprint_ids.append(str(sprint["id"]))
                        if sprint.get("name"):
                            sprint_names.append(sprint["name"])
                    elif isinstance(sprint, str):
                        # Sometimes sprint data is in string format like "com.atlassian.greenhopper.service.sprint.Sprint@..."
                        # Try to extract ID and name from string
                        if "id=" in sprint and "name=" in sprint:
                            import re
                            id_match = re.search(r'id=(\d+)', sprint)
                            name_match = re.search(r'name=([^,\]]+)', sprint)
                            if id_match:
                                sprint_ids.append(id_match.group(1))
                            if name_match:
                                sprint_names.append(name_match.group(1))
            elif isinstance(sprint_data, dict):
                if sprint_data.get("id"):
                    sprint_ids.append(str(sprint_data["id"]))
                if sprint_data.get("name"):
                    sprint_names.append(sprint_data["name"])
        
        # Remove duplicates while preserving order
        sprint_ids = list(dict.fromkeys(sprint_ids))
        sprint_names = list(dict.fromkeys(sprint_names))
        
        return {
            "sprint_ids": sprint_ids,
            "sprint_names": sprint_names
        }
    
    def _extract_version_info(self, fields: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        Extract version information from JIRA issue fields
        
        Args:
            fields: JIRA issue fields
            
        Returns:
            Dictionary with version_ids and version_names lists
        """
        version_ids = []
        version_names = []
        
        # Check fixVersions field
        fix_versions = fields.get("fixVersions", [])
        
        if fix_versions and isinstance(fix_versions, list):
            for version in fix_versions:
                if isinstance(version, dict):
                    if version.get("id"):
                        version_ids.append(str(version["id"]))
                    if version.get("name"):
                        version_names.append(version["name"])
        
        return {
            "version_ids": version_ids,
            "version_names": version_names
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
            "created_at": fields.get("created"),
            "updated_at": fields.get("updated")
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
            
            self.logger.info(f"LOAD_SERVICE: Loading JIRA config from database {db_name}")
            
            # Debug: Check all documents in tenant_settings
            all_settings = await settings_collection.find({}).to_list(length=None)
            self.logger.info(f"LOAD_SERVICE: All settings in tenant_settings: {all_settings}")
            
            # Try both field names for backward compatibility
            jira_config = await settings_collection.find_one({"type": "jira_integration"})
            if not jira_config:
                jira_config = await settings_collection.find_one({"setting_type": "jira_integration"})
                self.logger.info(f"LOAD_SERVICE: Tried fallback field, found: {jira_config is not None}")
            
            self.logger.info(f"LOAD_SERVICE: Found config: {jira_config}")
            
            if jira_config and jira_config.get("enabled", False):
                config = {
                    "base_url": jira_config.get("base_url"),
                    "email": jira_config.get("email"),
                    "api_token": jira_config.get("api_token"),
                    "enabled": jira_config.get("enabled", False)
                }
                self.logger.info(f"LOAD_SERVICE: Returning enabled config: {config}")
                return config
            
            self.logger.info("LOAD_SERVICE: No enabled config found")
            return None
            
        except Exception as e:
            self.logger.error(f"Error getting JIRA config: {e}")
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
            
            self.logger.info(f"SAVE_SERVICE: Saving JIRA config to database {db_name}")
            
            config_doc = {
                "type": "jira_integration",
                "base_url": base_url,
                "email": email,
                "api_token": api_token,
                "enabled": enabled,
                "updated_at": datetime.utcnow(),
                "created_at": datetime.utcnow()
            }
            
            self.logger.info(f"SAVE_SERVICE: Config document: {config_doc}")
            
            # Upsert the configuration using "type" field for consistency
            result = await settings_collection.update_one(
                {"type": "jira_integration"},
                {"$set": config_doc},
                upsert=True
            )
            
            self.logger.info(f"SAVE_SERVICE: Database operation result - matched: {result.matched_count}, modified: {result.modified_count}, upserted_id: {result.upserted_id}")
            
            # Verify the save by reading it back
            saved_config = await settings_collection.find_one({"type": "jira_integration"})
            self.logger.info(f"SAVE_SERVICE: Verification read: {saved_config}")
            
            self.logger.info("JIRA configuration saved successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving JIRA config: {e}")
            return False
    
    async def sync_boards(self, jira_service: JIRAService) -> Dict[str, Any]:
        """
        Sync JIRA boards to boards collection
        
        Args:
            jira_service: Configured JIRA service instance
            
        Returns:
            Dictionary with sync results
        """
        try:
            self.logger.info("Starting JIRA boards sync")
            
            # Fetch boards from JIRA
            jira_boards = await jira_service.get_boards()
            
            boards_collection = self.db.boards
            sync_results = {
                "total_fetched": len(jira_boards),
                "new_boards": 0,
                "updated_boards": 0,
                "errors": []
            }
            
            for jira_board in jira_boards:
                try:
                    board_doc = self._map_jira_board_to_doc(jira_board)
                    
                    # Check if board already exists by JIRA ID or name
                    existing = await boards_collection.find_one({
                        "$or": [
                            {"jira_id": str(jira_board["id"])},
                            {"name": jira_board["name"], "sync_source": "jira"}
                        ]
                    })
                    
                    if existing:
                        # Update existing board, preserve created_at
                        board_doc["created_at"] = existing.get("created_at", board_doc["created_at"])
                        await boards_collection.update_one(
                            {"_id": existing["_id"]},
                            {"$set": board_doc}
                        )
                        sync_results["updated_boards"] += 1
                        self.logger.debug(f"Updated board: {jira_board['name']}")
                    else:
                        # Insert new board
                        await boards_collection.insert_one(board_doc)
                        sync_results["new_boards"] += 1
                        self.logger.debug(f"Added new board: {jira_board['name']}")
                        
                except Exception as e:
                    error_msg = f"Error syncing board {jira_board.get('name', 'unknown')}: {str(e)}"
                    self.logger.error(error_msg)
                    sync_results["errors"].append(error_msg)
            
            self.logger.info(f"Boards sync completed: {sync_results}")
            return sync_results
            
        except Exception as e:
            self.logger.error(f"JIRA boards sync failed: {e}")
            return {
                "total_fetched": 0,
                "new_boards": 0,
                "updated_boards": 0,
                "errors": [str(e)]
            }
    
    async def sync_sprints(self, jira_service: JIRAService) -> Dict[str, Any]:
        """
        Sync JIRA sprints to sprints collection
        
        Args:
            jira_service: Configured JIRA service instance
            
        Returns:
            Dictionary with sync results
        """
        try:
            self.logger.info("Starting JIRA sprints sync")
            
            # First get all boards to fetch sprints for each
            boards_collection = self.db.boards
            boards = await boards_collection.find({"sync_source": "jira"}).to_list(None)
            
            sprints_collection = self.db.sprints
            sync_results = {
                "boards_processed": 0,
                "total_fetched": 0,
                "new_sprints": 0,
                "updated_sprints": 0,
                "duplicates_skipped": 0,
                "errors": []
            }
            
            # Track processed sprints to avoid duplicates across boards
            processed_sprints = set()
            
            for board in boards:
                try:
                    board_id = board["jira_id"]
                    jira_sprints = await jira_service.get_board_sprints(board_id)
                    
                    sync_results["boards_processed"] += 1
                    sync_results["total_fetched"] += len(jira_sprints)
                    
                    for jira_sprint in jira_sprints:
                        try:
                            sprint_id = jira_sprint["id"]
                            
                            # Skip if already processed in this sync (deduplication)
                            if sprint_id in processed_sprints:
                                sync_results["duplicates_skipped"] += 1
                                self.logger.debug(f"Skipping duplicate sprint: {jira_sprint['name']}")
                                continue
                                
                            processed_sprints.add(sprint_id)
                            sprint_doc = self._map_jira_sprint_to_doc(jira_sprint, board)
                            
                            # Check if sprint already exists in database by ID or name
                            existing = await sprints_collection.find_one({
                                "$or": [
                                    {"jira_id": sprint_id},
                                    {"name": jira_sprint["name"], "sync_source": "jira"}
                                ]
                            })
                            
                            if existing:
                                # Update existing sprint, preserve created_at
                                sprint_doc["created_at"] = existing.get("created_at", sprint_doc["created_at"])
                                await sprints_collection.update_one(
                                    {"_id": existing["_id"]},
                                    {"$set": sprint_doc}
                                )
                                sync_results["updated_sprints"] += 1
                                self.logger.debug(f"Updated sprint: {jira_sprint['name']}")
                            else:
                                # Insert new sprint
                                await sprints_collection.insert_one(sprint_doc)
                                sync_results["new_sprints"] += 1
                                self.logger.debug(f"Added new sprint: {jira_sprint['name']}")
                                
                        except Exception as e:
                            error_msg = f"Error syncing sprint {jira_sprint.get('name', 'unknown')}: {str(e)}"
                            self.logger.error(error_msg)
                            sync_results["errors"].append(error_msg)
                            
                except Exception as e:
                    error_msg = f"Error fetching sprints for board {board.get('name', board.get('jira_id', 'unknown'))}: {str(e)}"
                    self.logger.error(error_msg)
                    sync_results["errors"].append(error_msg)
            
            self.logger.info(f"Sprints sync completed: {sync_results}")
            return sync_results
            
        except Exception as e:
            self.logger.error(f"JIRA sprints sync failed: {e}")
            return {
                "boards_processed": 0,
                "total_fetched": 0,
                "new_sprints": 0,
                "updated_sprints": 0,
                "errors": [str(e)]
            }
    
    async def sync_versions(self, jira_service: JIRAService) -> Dict[str, Any]:
        """
        Sync JIRA versions to versions collection
        
        Args:
            jira_service: Configured JIRA service instance
            
        Returns:
            Dictionary with sync results
        """
        try:
            self.logger.info("Starting JIRA versions sync")
            
            # First get all projects to fetch versions for each
            projects_collection = self.db.projects
            projects = await projects_collection.find({"sync_source": "jira"}).to_list(None)
            
            versions_collection = self.db.versions
            sync_results = {
                "projects_processed": 0,
                "total_fetched": 0,
                "new_versions": 0,
                "updated_versions": 0,
                "errors": []
            }
            
            for project in projects:
                try:
                    project_key = project["jira_key"]
                    jira_versions = await jira_service.get_project_versions(project_key)
                    
                    sync_results["projects_processed"] += 1
                    sync_results["total_fetched"] += len(jira_versions)
                    
                    for jira_version in jira_versions:
                        try:
                            version_doc = self._map_jira_version_to_doc(jira_version, project)
                            
                            # Check if version already exists by ID or name
                            existing = await versions_collection.find_one({
                                "$or": [
                                    {"jira_id": str(jira_version["id"])},
                                    {"name": jira_version["name"], "project_key": project["jira_key"], "sync_source": "jira"}
                                ]
                            })
                            
                            if existing:
                                # Update existing version, preserve created_at
                                version_doc["created_at"] = existing.get("created_at", version_doc["created_at"])
                                await versions_collection.update_one(
                                    {"_id": existing["_id"]},
                                    {"$set": version_doc}
                                )
                                sync_results["updated_versions"] += 1
                                self.logger.debug(f"Updated version: {jira_version['name']}")
                            else:
                                # Insert new version
                                await versions_collection.insert_one(version_doc)
                                sync_results["new_versions"] += 1
                                self.logger.debug(f"Added new version: {jira_version['name']}")
                                
                        except Exception as e:
                            error_msg = f"Error syncing version {jira_version.get('name', 'unknown')}: {str(e)}"
                            self.logger.error(error_msg)
                            sync_results["errors"].append(error_msg)
                            
                except Exception as e:
                    error_msg = f"Error fetching versions for project {project.get('jira_key', project.get('jira_id', 'unknown'))}: {str(e)}"
                    self.logger.error(error_msg)
                    sync_results["errors"].append(error_msg)
            
            self.logger.info(f"Versions sync completed: {sync_results}")
            return sync_results
            
        except Exception as e:
            self.logger.error(f"JIRA versions sync failed: {e}")
            return {
                "projects_processed": 0,
                "total_fetched": 0,
                "new_versions": 0,
                "updated_versions": 0,
                "errors": [str(e)]
            }
    
    async def sync_comprehensive_issues(self, jira_service: JIRAService) -> Dict[str, Any]:
        """
        Sync JIRA issues with comprehensive field mapping to appropriate collections by issue type
        
        Args:
            jira_service: Configured JIRA service instance
            
        Returns:
            Dictionary with sync results
        """
        try:
            self.logger.info("Starting comprehensive JIRA issues sync")
            
            # Get all projects for dynamic JQL building
            projects_collection = self.db.projects
            projects = await projects_collection.find({"sync_source": "jira"}).to_list(None)
            
            sync_results = {
                "projects_processed": 0,
                "total_fetched": 0,
                "new_issues": 0,
                "updated_issues": 0,
                "collections_used": {},
                "errors": []
            }
            
            # Enhanced fields for comprehensive sync
            fields_needed = [
                "summary", "description", "issuetype", "status", 
                "fixVersions", "sprint", "sprints", "project", "created", 
                "updated", "assignee", "reporter", "priority",
                "customfield_10016",  # Common sprint field
                "customfield_10020",  # Another common sprint field
                "labels", "components", "parent"
            ]
            
            for project in projects:
                try:
                    project_key = project["jira_key"]
                    
                    # Build comprehensive JQL for all historical issues
                    jql = f'project = "{project_key}" ORDER BY created DESC'
                    
                    self.logger.info(f"Syncing all issues for project {project_key}")
                    jira_issues = await jira_service.search_all_issues_advanced(jql, fields_needed)
                    
                    sync_results["projects_processed"] += 1
                    sync_results["total_fetched"] += len(jira_issues)
                    
                    for jira_issue in jira_issues:
                        try:
                            issue_doc = self._map_jira_issue_to_comprehensive_doc(jira_issue)
                            
                            # Determine target collection based on issue type
                            issue_type = jira_issue.get("fields", {}).get("issuetype", {}).get("name", "")
                            collection_name = self._get_collection_for_issue_type(issue_type)
                            collection = getattr(self.db, collection_name)
                            
                            # Track collection usage
                            if collection_name not in sync_results["collections_used"]:
                                sync_results["collections_used"][collection_name] = {"new": 0, "updated": 0}
                            
                            # Check if issue already exists in target collection by ID or key
                            existing = await collection.find_one({
                                "$or": [
                                    {"jira_id": jira_issue["id"]},
                                    {"jira_key": jira_issue["key"]}
                                ]
                            })
                            
                            if existing:
                                # Update existing issue, preserve created_at from original creation time
                                if "created_at" in existing:
                                    issue_doc["created_at"] = existing["created_at"]
                                await collection.update_one(
                                    {"_id": existing["_id"]},
                                    {"$set": issue_doc}
                                )
                                sync_results["updated_issues"] += 1
                                sync_results["collections_used"][collection_name]["updated"] += 1
                                self.logger.debug(f"Updated {issue_type} issue {jira_issue.get('key')} in {collection_name}")
                            else:
                                # Insert new issue
                                await collection.insert_one(issue_doc)
                                sync_results["new_issues"] += 1
                                sync_results["collections_used"][collection_name]["new"] += 1
                                self.logger.debug(f"Added {issue_type} issue {jira_issue.get('key')} to {collection_name}")
                                
                        except Exception as e:
                            error_msg = f"Error syncing issue {jira_issue.get('key', 'unknown')}: {str(e)}"
                            self.logger.error(error_msg)
                            sync_results["errors"].append(error_msg)
                            
                except Exception as e:
                    error_msg = f"Error syncing issues for project {project.get('jira_key', 'unknown')}: {str(e)}"
                    self.logger.error(error_msg)
                    sync_results["errors"].append(error_msg)
            
            self.logger.info(f"Comprehensive issues sync completed: {sync_results}")
            return sync_results
            
        except Exception as e:
            self.logger.error(f"JIRA comprehensive issues sync failed: {e}")
            return {
                "projects_processed": 0,
                "total_fetched": 0,
                "new_issues": 0,
                "updated_issues": 0,
                "errors": [str(e)]
            }
    
    async def sync_all_information(self, jira_service: JIRAService) -> Dict[str, Any]:
        """
        Master orchestrator method for comprehensive JIRA sync
        Follows the 5-phase sync process: Projects → Boards → Sprints → Versions → Issues
        
        Args:
            jira_service: Configured JIRA service instance
            
        Returns:
            Dictionary with comprehensive sync results
        """
        try:
            self.logger.info("Starting comprehensive JIRA sync (all information)")
            
            master_results = {
                "sync_started": datetime.utcnow().isoformat(),
                "phases_completed": [],
                "phases_failed": [],
                "overall_status": "in_progress",
                "results": {}
            }
            
            # Phase 1: Projects
            try:
                self.logger.info("Phase 1/5: Syncing Projects")
                projects_result = await self.sync_projects(jira_service)
                master_results["results"]["projects"] = projects_result
                master_results["phases_completed"].append("projects")
                self.logger.info(f"Phase 1 completed: {projects_result}")
            except Exception as e:
                error_msg = f"Phase 1 (Projects) failed: {str(e)}"
                self.logger.error(error_msg)
                master_results["phases_failed"].append("projects")
                master_results["results"]["projects"] = {"errors": [error_msg]}
            
            # Phase 2: Boards
            try:
                self.logger.info("Phase 2/5: Syncing Boards")
                boards_result = await self.sync_boards(jira_service)
                master_results["results"]["boards"] = boards_result
                master_results["phases_completed"].append("boards")
                self.logger.info(f"Phase 2 completed: {boards_result}")
            except Exception as e:
                error_msg = f"Phase 2 (Boards) failed: {str(e)}"
                self.logger.error(error_msg)
                master_results["phases_failed"].append("boards")
                master_results["results"]["boards"] = {"errors": [error_msg]}
            
            # Phase 3: Sprints
            try:
                self.logger.info("Phase 3/5: Syncing Sprints")
                sprints_result = await self.sync_sprints(jira_service)
                master_results["results"]["sprints"] = sprints_result
                master_results["phases_completed"].append("sprints")
                self.logger.info(f"Phase 3 completed: {sprints_result}")
            except Exception as e:
                error_msg = f"Phase 3 (Sprints) failed: {str(e)}"
                self.logger.error(error_msg)
                master_results["phases_failed"].append("sprints")
                master_results["results"]["sprints"] = {"errors": [error_msg]}
            
            # Phase 4: Versions
            try:
                self.logger.info("Phase 4/5: Syncing Versions")
                versions_result = await self.sync_versions(jira_service)
                master_results["results"]["versions"] = versions_result
                master_results["phases_completed"].append("versions")
                self.logger.info(f"Phase 4 completed: {versions_result}")
            except Exception as e:
                error_msg = f"Phase 4 (Versions) failed: {str(e)}"
                self.logger.error(error_msg)
                master_results["phases_failed"].append("versions")
                master_results["results"]["versions"] = {"errors": [error_msg]}
            
            # Phase 5: Comprehensive Issues
            try:
                self.logger.info("Phase 5/5: Syncing Issues (Enhanced)")
                issues_result = await self.sync_comprehensive_issues(jira_service)
                master_results["results"]["issues"] = issues_result
                master_results["phases_completed"].append("issues")
                self.logger.info(f"Phase 5 completed: {issues_result}")
            except Exception as e:
                error_msg = f"Phase 5 (Issues) failed: {str(e)}"
                self.logger.error(error_msg)
                master_results["phases_failed"].append("issues")
                master_results["results"]["issues"] = {"errors": [error_msg]}
            
            # Determine overall status
            total_phases = 5
            completed_phases = len(master_results["phases_completed"])
            failed_phases = len(master_results["phases_failed"])
            
            if completed_phases == total_phases:
                master_results["overall_status"] = "completed"
            elif failed_phases == total_phases:
                master_results["overall_status"] = "failed"
            else:
                master_results["overall_status"] = "partial_success"
            
            master_results["sync_completed"] = datetime.utcnow().isoformat()
            
            self.logger.info(f"Comprehensive JIRA sync completed with status: {master_results['overall_status']}")
            self.logger.info(f"Phases completed: {completed_phases}/{total_phases}")
            
            return master_results
            
        except Exception as e:
            self.logger.error(f"Master JIRA sync failed: {e}")
            return {
                "sync_started": datetime.utcnow().isoformat(),
                "phases_completed": [],
                "phases_failed": ["master_sync"],
                "overall_status": "failed",
                "results": {"master_error": str(e)}
            }

"""MongoDB data service for basic data operations."""

from typing import List, Dict, Any, Optional
from fastapi import HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorDatabase
import logging
from ..db.tenant_router import tenant_router

logger = logging.getLogger(__name__)

class MongoDBDataService:
    """Service for basic data operations using MongoDB."""
    
    def __init__(self):
        """Initialize the service."""
        pass
    
    async def _get_db_from_request(self, request: Request) -> AsyncIOMotorDatabase:
        """Get tenant database instance from request."""
        # Use centralized tenant router for consistent behavior and better error messages
        return await tenant_router.get_tenant_db_from_request(request)
    
    async def get_projects(self, request: Request, limit: int = 50) -> List[Dict[str, Any]]:
        """Get projects for the current tenant (supports both legacy and JIRA-synced projects)."""
        try:
            db = await self._get_db_from_request(request)
            tenant_slug = getattr(getattr(request.state, "tenant_info", {}), "get", lambda *_: None)("slug") if hasattr(request.state, "tenant_info") else None
            logger.info(f"[Projects] tenant={tenant_slug} db={getattr(db, 'name', '?')} limit={limit}")
            
            # No need for tenant_id filter as we're using the tenant-specific database
            query_filter = {}
            
            # Execute query with limit
            cursor = db.projects.find(query_filter).limit(limit).sort("created_at", -1)
            projects = await cursor.to_list(length=limit)
            
            # Normalize project data to handle both legacy and JIRA schemas
            normalized_projects = []
            for project in projects:
                normalized_project = {
                    "id": str(project.pop("_id", "")),
                    "name": project.get("name", project.get("title", "Unnamed Project")),
                    "description": project.get("description", ""),
                    "created_at": project.get("created_at"),
                    "updated_at": project.get("updated_at"),
                    # JIRA-specific fields (if available)
                    "jira_id": project.get("jira_id"),
                    "jira_key": project.get("jira_key"),
                    "project_type": project.get("project_type"),
                    "lead": project.get("lead"),
                    "sync_source": project.get("sync_source", "manual"),
                    "last_synced": project.get("last_synced"),
                    # Legacy fields (if available)
                    "tenant_id": project.get("tenant_id"),
                    "status": project.get("status", "active")
                }
                normalized_projects.append(normalized_project)
            
            return normalized_projects
            
        except Exception as e:
            logger.error(f"Failed to get projects: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get projects: {str(e)}"
            )
    
    async def get_user_stories(
        self, 
        request: Request,
        project_id: Optional[str] = None,
        status: Optional[str] = None,
        sprint: Optional[str] = None,
        release: Optional[str] = None,
        search: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get user stories for the current tenant (only from raw_all_issues collection, excluding epics)."""
        try:
            db = await self._get_db_from_request(request)
            tenant_slug = getattr(getattr(request.state, "tenant_info", {}), "get", lambda *_: None)("slug") if hasattr(request.state, "tenant_info") else None
            logger.info(
                f"[UserStories] tenant={tenant_slug} db={getattr(db, 'name', '?')} project_id={project_id} status={status} sprint={sprint} release={release} limit={limit}"
            )
            
            # Build base query filter (no tenant_id needed with DB-per-tenant)
            base_filter = {}
            
            # Query multiple collections for different issue types (excluding epics)
            collections_to_search = ["raw_user_stories", "tasks", "bugs", "improvements", "features", "other_issues"]
            
            # Add status filter if provided
            if status:
                base_filter["status"] = status
                
            if sprint:
                base_filter["sprint"] = sprint
                
            if release:
                base_filter["release"] = release
            
            # Handle search filter
            search_conditions = []
            if search:
                search_conditions = [
                    {"title": {"$regex": search, "$options": "i"}},
                    {"description": {"$regex": search, "$options": "i"}},
                    {"jira_key": {"$regex": search, "$options": "i"}}
                ]
            
            # Resolve project identifiers if project_id is provided
            jira_project_id = None
            jira_project_key = None
            if project_id:
                try:
                    # Try to find the project by MongoDB ObjectId to get JIRA identifiers
                    from bson import ObjectId
                    project_doc = await db.projects.find_one({"_id": ObjectId(project_id)})
                    if project_doc:
                        jira_project_id = project_doc.get("jira_id")
                        jira_project_key = project_doc.get("jira_key")
                        logger.info(f"Mapped project_id {project_id} to jira_id={jira_project_id}, jira_key={jira_project_key}")
                    else:
                        # If not found as ObjectId, assume it's already a JIRA identifier
                        jira_project_id = project_id
                        jira_project_key = project_id
                        logger.info(f"Using project_id {project_id} as direct JIRA identifier")
                except Exception as e:
                    # If ObjectId conversion fails, treat as direct identifier
                    jira_project_id = project_id
                    jira_project_key = project_id
                    logger.info(f"Failed to parse ObjectId, using {project_id} as direct identifier: {e}")
            
            # Search across multiple collections for different issue types
            all_issues = []
            
            for collection_name in collections_to_search:
                try:
                    collection = db[collection_name]
                    
                    # Build collection-specific filter
                    collection_filter = base_filter.copy()
                    if project_id and (jira_project_id or jira_project_key):
                        # Use resolved JIRA identifiers for matching
                        project_or_conditions = []
                        if jira_project_id:
                            project_or_conditions.append({"project_jira_id": str(jira_project_id)})
                        if jira_project_key:
                            project_or_conditions.append({"project_key": jira_project_key})
                        if project_or_conditions:
                            collection_filter["$or"] = project_or_conditions
                    
                    if search_conditions:
                        if "$or" in collection_filter:
                            collection_filter["$and"] = [{"$or": collection_filter["$or"]}, {"$or": search_conditions}]
                            del collection_filter["$or"]
                        else:
                            collection_filter["$or"] = search_conditions
                    
                    # Query this collection
                    cursor = collection.find(collection_filter).sort("created_at", -1)
                    collection_issues = await cursor.to_list(length=None)
                    
                    # Process and normalize issues from this collection
                    for issue in collection_issues:
                        # Use jira_key as the primary ID for display
                        issue["id"] = issue.get("jira_key", str(issue.get("_id", "")))
                        issue["mongo_id"] = str(issue.pop("_id", ""))  # Keep MongoDB ID for internal operations
                        issue["source"] = "jira"
                        issue["issue_type"] = issue.get("jira_issue_type", "story").lower()
                        issue["collection"] = collection_name  # Track which collection this came from
                        # Normalize fields for consistency
                        issue["project_id"] = issue.get("project_key", issue.get("project_jira_id"))

                        # Extract sprint and release information from JIRA fields
                        jira_sprint_names = issue.get("jira_sprint_names", [])
                        jira_version_names = issue.get("jira_version_names", [])
                        
                        # Set sprint information - use the first sprint if multiple exist
                        if jira_sprint_names and len(jira_sprint_names) > 0:
                            issue["sprint"] = jira_sprint_names[0] if isinstance(jira_sprint_names, list) else jira_sprint_names
                        else:
                            # Fallback to existing sprint field
                            issue["sprint"] = issue.get("sprint")
                        
                        # Set release/version information - use the first version if multiple exist  
                        if jira_version_names and len(jira_version_names) > 0:
                            issue["release"] = jira_version_names[0] if isinstance(jira_version_names, list) else jira_version_names
                        else:
                            # Fallback to existing release field
                            issue["release"] = issue.get("release")
                        
                        # Keep the original JIRA arrays for reference
                        issue["sprint_list"] = jira_sprint_names if isinstance(jira_sprint_names, list) else [jira_sprint_names] if jira_sprint_names else []
                        issue["release_list"] = jira_version_names if isinstance(jira_version_names, list) else [jira_version_names] if jira_version_names else []

                    all_issues.extend(collection_issues)
                    logger.debug(f"Found {len(collection_issues)} issues from {collection_name} collection")
                    
                except Exception as e:
                    logger.warning(f"Error querying {collection_name} collection: {e}")
                    continue
            
            # Sort all issues by created_at and apply limit
            all_issues.sort(key=lambda x: x.get("created_at", ""), reverse=True)
            limited_issues = all_issues[:limit]
            
            logger.info(f"Found {len(limited_issues)} total user stories from {len(collections_to_search)} collections")
            return limited_issues
            
        except Exception as e:
            logger.error(f"Failed to get user stories: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get user stories: {str(e)}"
            )
    
    async def get_requests(self, request: Request, limit: int = 50) -> List[Dict[str, Any]]:
        """Get requests for the current tenant."""
        try:
            db = await self._get_db_from_request(request)
            tenant_slug = getattr(getattr(request.state, "tenant_info", {}), "get", lambda *_: None)("slug") if hasattr(request.state, "tenant_info") else None
            logger.info(f"[Requests] tenant={tenant_slug} db={getattr(db, 'name', '?')} limit={limit}")
            
            # No need for tenant_id filter with DB-per-tenant
            query_filter = {}
            
            # Execute query with limit
            cursor = db.requests.find(query_filter).limit(limit).sort("created_at", -1)
            requests = await cursor.to_list(length=limit)
            
            # Convert MongoDB _id to id for compatibility
            for req in requests:
                req["id"] = str(req.pop("_id", ""))
            
            return requests
            
        except Exception as e:
            logger.error(f"Failed to get requests: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get requests: {str(e)}"
            )
    
    async def get_dashboard_stats(self, request: Request) -> Dict[str, Any]:
        """Get dashboard statistics for the current tenant."""
        try:
            db = await self._get_db_from_request(request)
            tenant_slug = getattr(getattr(request.state, "tenant_info", {}), "get", lambda *_: None)("slug") if hasattr(request.state, "tenant_info") else None
            logger.info(f"[DataStats] tenant={tenant_slug} db={getattr(db, 'name', '?')}")
            
            # No need for tenant_id filter with DB-per-tenant
            query_filter = {}
            
            # Get counts for different collections (support both legacy and JIRA-synced data)
            projects_count = await db.projects.count_documents(query_filter)
            
            # Count stories from all sources
            legacy_stories_count = 0
            epics_count = 0
            raw_issues_count = 0
            
            try:
                legacy_stories_count = await db.user_stories.count_documents(query_filter)
            except Exception as e:
                logger.warning(f"Error counting legacy user stories: {e}")
                
            try:
                epics_count = await db.epics.count_documents(query_filter)
            except Exception as e:
                logger.warning(f"Error counting epics: {e}")
                
            try:
                raw_issues_count = await db.raw_all_issues.count_documents(query_filter)
            except Exception as e:
                logger.warning(f"Error counting raw issues: {e}")
            
            stories_count = legacy_stories_count + epics_count + raw_issues_count
            testcases_count = await db.generated_testcases.count_documents(query_filter)
            sprints_count = await db.sprint_mappings.count_documents(query_filter)
            
            # Get cleaned stories count (legacy only)
            cleaned_filter = {**query_filter, "cleaned": True}
            cleaned_count = 0
            try:
                cleaned_count = await db.user_stories.count_documents(cleaned_filter)
            except Exception:
                pass
            
            # Get valid test cases count
            valid_filter = {**query_filter, "status": "valid"}
            valid_count = await db.generated_testcases.count_documents(valid_filter)
            
            # Get approved test cases count
            approved_filter = {**query_filter, "approved": True}
            approved_count = await db.generated_testcases.count_documents(approved_filter)
            
            # Calculate approval rate
            approval_rate = 0.0
            if testcases_count > 0:
                approval_rate = (approved_count / testcases_count) * 100
            logger.info(
                f"[DataStats] totals projects={projects_count} stories={stories_count} testcases={testcases_count} valid={valid_count} approved={approved_count} sprints={sprints_count}"
            )
            
            return {
                "totalProjects": projects_count,
                "rawUserStories": stories_count,
                "cleanedUserStories": cleaned_count,
                "generatedTestCases": testcases_count,
                "validTestCases": valid_count,
                "invalidTestCases": testcases_count - valid_count,
                "sprintMappings": sprints_count,
                "approvalRate": round(approval_rate, 2),
                # Additional JIRA-specific stats
                "legacyStories": legacy_stories_count,
                "jiraEpics": epics_count,
                "jiraIssues": raw_issues_count
            }
            
        except Exception as e:
            logger.error(f"Failed to get dashboard stats: {e}")
            # Return default values if there's an error
            return {
                "totalProjects": 0,
                "rawUserStories": 0,
                "cleanedUserStories": 0,
                "generatedTestCases": 0,
                "validTestCases": 0,
                "invalidTestCases": 0,
                "sprintMappings": 0,
                "approvalRate": 0.0
            }
"""Project management service."""

from typing import List, Optional, Dict, Any
from datetime import datetime
from firebase_admin import firestore
from fastapi import HTTPException, status
from ..models.project import ProjectCreate, ProjectResponse, ProjectUpdate, ProjectArchiveResponse
from ..models.common import ProjectStatus
from ..models.errors import ErrorCode, ErrorSeverity
from ..utils.logging import get_structured_logger, audit_logger, performance_logger, log_function_call

logger = get_structured_logger(__name__)


class ProjectService:
    """Service for project management operations."""
    
    def __init__(self):
        """Initialize the project service."""
        self.db = firestore.client()
        self.collection_name = "projects"
    
    @log_function_call(operation="create", resource_type="project")
    async def create_project(
        self, 
        project_data: ProjectCreate, 
        tenant_id: str,
        user_id: str
    ) -> ProjectResponse:
        """
        Create a new project with metadata and tenant isolation.
        
        Args:
            project_data: Validated project creation data
            tenant_id: Tenant ID for multi-tenant isolation
            user_id: ID of user creating the project
            
        Returns:
            Created project data with ID and metadata
            
        Raises:
            HTTPException: If project creation fails
        """
        # Set logging context
        audit_logger.set_request_context(tenant_id=tenant_id, user_id=user_id)
        performance_logger.set_request_context(tenant_id=tenant_id, user_id=user_id)
        
        try:
            logger.info(
                message="Starting project creation",
                operation="create",
                resource_type="project",
                extra_data={
                    "project_name": project_data.name,
                    "project_status": project_data.status,
                    "project_priority": project_data.priority
                }
            )
            
            # Convert Pydantic model to dict and add metadata
            now = datetime.utcnow()
            project_dict = project_data.dict()
            project_dict.update({
                "tenant_id": tenant_id,
                "created_by": user_id,
                "created_at": now,
                "updated_at": now,
                "user_story_count": 0,
                "test_case_count": 0
            })
            
            # Create document in Firestore with performance logging
            with performance_logger.log_database_operation(
                operation="create",
                collection=self.collection_name,
                query_params={"tenant_id": tenant_id}
            ):
                doc_ref = self.db.collection(self.collection_name).document()
                doc_ref.set(project_dict)
            
            # Add the generated ID to the project data
            project_dict["id"] = doc_ref.id
            
            # Log successful audit trail
            audit_logger.log_operation(
                operation="create",
                resource_type="project",
                resource_id=doc_ref.id,
                success=True,
                changes=project_dict,
                reason="User requested project creation"
            )
            
            logger.info(
                message="Successfully created project",
                operation="create",
                resource_type="project",
                resource_id=doc_ref.id,
                extra_data={
                    "project_name": project_data.name,
                    "project_status": project_data.status
                }
            )
            
            # Return as ProjectResponse model
            return ProjectResponse(**project_dict)
            
        except Exception as e:
            # Log failed audit trail
            audit_logger.log_operation(
                operation="create",
                resource_type="project",
                success=False,
                error_code=ErrorCode.DATABASE_ERROR,
                reason=f"Project creation failed: {str(e)}"
            )
            
            logger.error(
                message="Failed to create project",
                operation="create",
                resource_type="project",
                error_code=ErrorCode.DATABASE_ERROR,
                error_severity=ErrorSeverity.HIGH,
                exception=e,
                extra_data={
                    "project_name": project_data.name if project_data else None,
                    "tenant_id": tenant_id
                }
            )
            
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create project: {str(e)}"
            )
        finally:
            # Clear logging context
            audit_logger.clear_request_context()
            performance_logger.clear_request_context()
    
    @log_function_call(operation="read", resource_type="project")
    async def get_project(self, project_id: str, tenant_id: str) -> Optional[ProjectResponse]:
        """
        Get a project by ID with tenant validation and isolation.
        
        Args:
            project_id: Project ID to retrieve
            tenant_id: Tenant ID for isolation check
            
        Returns:
            Project data if found and belongs to tenant, None otherwise
            
        Raises:
            HTTPException: If there's an error retrieving the project
        """
        # Set logging context
        audit_logger.set_request_context(tenant_id=tenant_id)
        performance_logger.set_request_context(tenant_id=tenant_id)
        
        try:
            logger.info(
                message="Starting project retrieval",
                operation="read",
                resource_type="project",
                resource_id=project_id
            )
            
            # Validate project_id format (basic validation)
            if not project_id or not project_id.strip():
                logger.warning(
                    message="Invalid project ID provided",
                    operation="read",
                    resource_type="project",
                    resource_id=project_id,
                    error_code=ErrorCode.INVALID_FIELD_FORMAT,
                    error_severity=ErrorSeverity.LOW,
                    extra_data={"validation_error": "Empty or whitespace-only project ID"}
                )
                
                audit_logger.log_operation(
                    operation="read",
                    resource_type="project",
                    resource_id=project_id,
                    success=False,
                    error_code=ErrorCode.INVALID_FIELD_FORMAT,
                    reason="Invalid project ID format"
                )
                
                return None
            
            # Get document from Firestore with performance logging
            with performance_logger.log_database_operation(
                operation="read",
                collection=self.collection_name,
                document_id=project_id
            ):
                doc_ref = self.db.collection(self.collection_name).document(project_id)
                doc = doc_ref.get()
            
            # Check if document exists
            if not doc.exists:
                logger.info(
                    message="Project not found",
                    operation="read",
                    resource_type="project",
                    resource_id=project_id,
                    extra_data={"reason": "Document does not exist in Firestore"}
                )
                
                audit_logger.log_operation(
                    operation="read",
                    resource_type="project",
                    resource_id=project_id,
                    success=False,
                    error_code=ErrorCode.PROJECT_NOT_FOUND,
                    reason="Project document not found"
                )
                
                return None
            
            # Convert document to dict and add ID
            project_data = doc.to_dict()
            project_data["id"] = doc.id
            
            # Enforce tenant isolation - return None if project belongs to different tenant
            # This prevents information disclosure about cross-tenant projects
            if project_data.get("tenant_id") != tenant_id:
                logger.warning(
                    message="Cross-tenant access attempt blocked",
                    operation="read",
                    resource_type="project",
                    resource_id=project_id,
                    error_code=ErrorCode.TENANT_ACCESS_DENIED,
                    error_severity=ErrorSeverity.HIGH,
                    extra_data={
                        "requested_tenant": tenant_id,
                        "actual_tenant": project_data.get("tenant_id"),
                        "security_violation": True
                    }
                )
                
                audit_logger.log_operation(
                    operation="read",
                    resource_type="project",
                    resource_id=project_id,
                    success=False,
                    error_code=ErrorCode.TENANT_ACCESS_DENIED,
                    reason="Cross-tenant access attempt"
                )
                
                return None
            
            # Log successful retrieval
            audit_logger.log_operation(
                operation="read",
                resource_type="project",
                resource_id=project_id,
                success=True,
                reason="Project successfully retrieved"
            )
            
            logger.info(
                message="Successfully retrieved project",
                operation="read",
                resource_type="project",
                resource_id=project_id,
                extra_data={
                    "project_name": project_data.get("name"),
                    "project_status": project_data.get("status")
                }
            )
            
            # Return as ProjectResponse model
            return ProjectResponse(**project_data)
            
        except Exception as e:
            # Log failed audit trail
            audit_logger.log_operation(
                operation="read",
                resource_type="project",
                resource_id=project_id,
                success=False,
                error_code=ErrorCode.DATABASE_ERROR,
                reason=f"Project retrieval failed: {str(e)}"
            )
            
            logger.error(
                message="Failed to retrieve project",
                operation="read",
                resource_type="project",
                resource_id=project_id,
                error_code=ErrorCode.DATABASE_ERROR,
                error_severity=ErrorSeverity.HIGH,
                exception=e,
                extra_data={"tenant_id": tenant_id}
            )
            
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to retrieve project: {str(e)}"
            )
        finally:
            # Clear logging context
            audit_logger.clear_request_context()
            performance_logger.clear_request_context()
    
    @log_function_call(operation="list", resource_type="project")
    async def list_projects(
        self, 
        tenant_id: str, 
        limit: int = 50,
        offset: int = 0,
        status_filter: Optional[str] = None,
        search_query: Optional[str] = None,
        sort_by: Optional[str] = None,
        sort_order: Optional[str] = None
    ) -> List[ProjectResponse]:
        """
        List projects for a tenant with filtering, sorting, and pagination.
        
        Args:
            tenant_id: Tenant ID for filtering
            limit: Maximum number of projects to return (1-100)
            offset: Number of projects to skip for pagination
            status_filter: Optional status filter (active, draft, archived)
            search_query: Optional search query for project name/description
            sort_by: Optional sort field (name, created_at, updated_at, priority)
            sort_order: Optional sort order (asc, desc)
            
        Returns:
            List of project data matching the criteria
            
        Raises:
            HTTPException: If there's an error retrieving projects
        """
        # Set logging context
        audit_logger.set_request_context(tenant_id=tenant_id)
        performance_logger.set_request_context(tenant_id=tenant_id)
        
        try:
            logger.info(
                message="Starting project listing",
                operation="list",
                resource_type="project",
                extra_data={
                    "limit": limit,
                    "offset": offset,
                    "status_filter": status_filter,
                    "search_query": search_query[:50] if search_query else None,  # Truncate for logging
                    "has_search": bool(search_query),
                    "sort_by": sort_by,
                    "sort_order": sort_order
                }
            )
            
            # Validate pagination parameters
            original_limit = limit
            if limit < 1 or limit > 100:
                limit = 50  # Default to safe limit
                logger.warning(
                    message="Invalid limit parameter adjusted",
                    operation="list",
                    resource_type="project",
                    extra_data={
                        "original_limit": original_limit,
                        "adjusted_limit": limit
                    }
                )
            
            if offset < 0:
                offset = 0
                logger.warning(
                    message="Invalid offset parameter adjusted",
                    operation="list",
                    resource_type="project",
                    extra_data={"adjusted_offset": offset}
                )
            
            # Validate and set default sorting parameters
            valid_sort_fields = ["name", "created_at", "updated_at", "priority"]
            if not sort_by or sort_by not in valid_sort_fields:
                sort_by = "created_at"
                
            valid_sort_orders = ["asc", "desc"]
            if not sort_order or sort_order not in valid_sort_orders:
                sort_order = "desc"
            
            # Build query parameters for logging
            query_params = {
                "tenant_id": tenant_id,
                "limit": limit,
                "offset": offset,
                "sort_by": sort_by,
                "sort_order": sort_order
            }
            
            if status_filter:
                query_params["status_filter"] = status_filter
            if search_query:
                query_params["has_search"] = True
            
            # Execute query with performance logging
            with performance_logger.log_database_operation(
                operation="query",
                collection=self.collection_name,
                query_params=query_params
            ):
                # Start building the query with tenant isolation
                query = self.db.collection(self.collection_name).where("tenant_id", "==", tenant_id)
                
                # Add status filter if provided
                if status_filter and status_filter.strip():
                    # Validate status filter against allowed values
                    valid_statuses = ["active", "draft", "archived"]
                    if status_filter.lower() in valid_statuses:
                        query = query.where("status", "==", status_filter.lower())
                    else:
                        logger.warning(
                            message="Invalid status filter ignored",
                            operation="list",
                            resource_type="project",
                            error_code=ErrorCode.INVALID_ENUM_VALUE,
                            error_severity=ErrorSeverity.LOW,
                            extra_data={
                                "provided_status": status_filter,
                                "valid_statuses": valid_statuses
                            }
                        )
                
                # Apply sorting
                sort_direction = firestore.Query.ASCENDING if sort_order == "asc" else firestore.Query.DESCENDING
                
                # Handle priority sorting with custom order
                if sort_by == "priority":
                    # For priority, we need to sort by a numeric representation
                    # Since Firestore doesn't support custom sort orders, we'll sort client-side for priority
                    # For now, just use alphabetical sorting and handle priority client-side
                    query = query.order_by(sort_by, direction=sort_direction)
                else:
                    query = query.order_by(sort_by, direction=sort_direction)
                
                # Apply pagination
                if offset > 0:
                    query = query.offset(offset)
                query = query.limit(limit)
                
                # Execute the query
                docs = query.stream()
                projects = []
                skipped_count = 0
                conversion_errors = 0
                
                for doc in docs:
                    project_data = doc.to_dict()
                    project_data["id"] = doc.id
                    
                    # Apply search filter if provided (client-side filtering for now)
                    # Note: For better performance, this should be done with Firestore full-text search
                    if search_query and search_query.strip():
                        search_term = search_query.lower().strip()
                        project_name = project_data.get("name", "").lower()
                        project_desc = project_data.get("description", "").lower()
                        
                        # Skip projects that don't match the search query
                        if search_term not in project_name and search_term not in project_desc:
                            skipped_count += 1
                            continue
                    
                    # Convert to ProjectResponse model
                    try:
                        project_response = ProjectResponse(**project_data)
                        projects.append(project_response)
                    except Exception as e:
                        conversion_errors += 1
                        logger.warning(
                            message="Failed to convert project to response model",
                            operation="list",
                            resource_type="project",
                            resource_id=doc.id,
                            error_code=ErrorCode.VALIDATION_ERROR,
                            error_severity=ErrorSeverity.LOW,
                            exception=e,
                            extra_data={"project_data_keys": list(project_data.keys())}
                        )
                        continue
                
                # Handle priority sorting client-side since Firestore doesn't support custom sort orders
                if sort_by == "priority":
                    priority_order = {"critical": 4, "high": 3, "medium": 2, "low": 1}
                    projects.sort(
                        key=lambda p: priority_order.get(p.priority, 0),
                        reverse=(sort_order == "desc")
                    )
            
            # Log successful audit trail
            audit_logger.log_operation(
                operation="list",
                resource_type="project",
                success=True,
                reason="Project listing completed successfully"
            )
            
            logger.info(
                message="Successfully retrieved projects",
                operation="list",
                resource_type="project",
                extra_data={
                    "projects_returned": len(projects),
                    "projects_skipped": skipped_count,
                    "conversion_errors": conversion_errors,
                    "has_filters": bool(status_filter or search_query)
                }
            )
            
            return projects
            
        except Exception as e:
            # Log failed audit trail
            audit_logger.log_operation(
                operation="list",
                resource_type="project",
                success=False,
                error_code=ErrorCode.DATABASE_ERROR,
                reason=f"Project listing failed: {str(e)}"
            )
            
            logger.error(
                message="Failed to list projects",
                operation="list",
                resource_type="project",
                error_code=ErrorCode.DATABASE_ERROR,
                error_severity=ErrorSeverity.HIGH,
                exception=e,
                extra_data={
                    "tenant_id": tenant_id,
                    "query_params": {
                        "limit": limit,
                        "offset": offset,
                        "status_filter": status_filter,
                        "has_search": bool(search_query)
                    }
                }
            )
            
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to list projects: {str(e)}"
            )
        finally:
            # Clear logging context
            audit_logger.clear_request_context()
            performance_logger.clear_request_context()
    
    @log_function_call(operation="update", resource_type="project")
    async def update_project(
        self, 
        project_id: str, 
        update_data: ProjectUpdate,
        tenant_id: str,
        user_id: str
    ) -> Optional[ProjectResponse]:
        """
        Update a project with ownership validation and field restrictions.
        
        Args:
            project_id: Project ID to update
            update_data: Validated project update data
            tenant_id: Tenant ID for isolation
            user_id: ID of user updating the project
            
        Returns:
            Updated project data or None if not found/unauthorized
            
        Raises:
            HTTPException: If update operation fails
        """
        # Set logging context
        audit_logger.set_request_context(tenant_id=tenant_id, user_id=user_id)
        performance_logger.set_request_context(tenant_id=tenant_id, user_id=user_id)
        
        try:
            logger.info(
                message="Starting project update",
                operation="update",
                resource_type="project",
                resource_id=project_id,
                extra_data={
                    "update_fields": list(update_data.dict(exclude_none=True).keys())
                }
            )
            
            # First verify project exists and belongs to tenant (ownership validation)
            existing_project = await self.get_project(project_id, tenant_id)
            if not existing_project:
                logger.warning(
                    message="Project not found or access denied for update",
                    operation="update",
                    resource_type="project",
                    resource_id=project_id,
                    error_code=ErrorCode.PROJECT_NOT_FOUND,
                    error_severity=ErrorSeverity.MEDIUM
                )
                
                audit_logger.log_operation(
                    operation="update",
                    resource_type="project",
                    resource_id=project_id,
                    success=False,
                    error_code=ErrorCode.PROJECT_NOT_FOUND,
                    reason="Project not found or cross-tenant access"
                )
                
                return None
            
            # Convert Pydantic model to dict, excluding None values for partial updates
            update_dict = update_data.dict(exclude_none=True)
            
            # Only allow updates to specific fields (name, description, status, priority)
            allowed_fields = {"name", "description", "status", "priority"}
            filtered_update = {k: v for k, v in update_dict.items() if k in allowed_fields}
            
            # If no valid fields to update, return existing project
            if not filtered_update:
                logger.info(
                    message="No valid fields to update",
                    operation="update",
                    resource_type="project",
                    resource_id=project_id,
                    extra_data={
                        "provided_fields": list(update_dict.keys()),
                        "allowed_fields": list(allowed_fields)
                    }
                )
                
                audit_logger.log_operation(
                    operation="update",
                    resource_type="project",
                    resource_id=project_id,
                    success=True,
                    reason="No changes required - no valid update fields provided"
                )
                
                return existing_project
            
            # Track changes for audit logging
            changes = {}
            for field, new_value in filtered_update.items():
                old_value = getattr(existing_project, field, None)
                if old_value != new_value:
                    changes[field] = {"old": old_value, "new": new_value}
            
            # Add update metadata
            filtered_update.update({
                "updated_at": datetime.utcnow(),
                "updated_by": user_id
            })
            
            # Update document in Firestore with performance logging
            with performance_logger.log_database_operation(
                operation="update",
                collection=self.collection_name,
                document_id=project_id,
                query_params={"fields_updated": list(filtered_update.keys())}
            ):
                doc_ref = self.db.collection(self.collection_name).document(project_id)
                doc_ref.update(filtered_update)
            
            # Log successful audit trail
            audit_logger.log_operation(
                operation="update",
                resource_type="project",
                resource_id=project_id,
                success=True,
                changes=changes,
                reason="User requested project update"
            )
            
            logger.info(
                message="Successfully updated project",
                operation="update",
                resource_type="project",
                resource_id=project_id,
                extra_data={
                    "fields_changed": list(changes.keys()),
                    "change_count": len(changes)
                }
            )
            
            # Return updated project
            updated_project = await self.get_project(project_id, tenant_id)
            return updated_project
            
        except Exception as e:
            # Log failed audit trail
            audit_logger.log_operation(
                operation="update",
                resource_type="project",
                resource_id=project_id,
                success=False,
                error_code=ErrorCode.DATABASE_ERROR,
                reason=f"Project update failed: {str(e)}"
            )
            
            logger.error(
                message="Failed to update project",
                operation="update",
                resource_type="project",
                resource_id=project_id,
                error_code=ErrorCode.DATABASE_ERROR,
                error_severity=ErrorSeverity.HIGH,
                exception=e,
                extra_data={
                    "tenant_id": tenant_id,
                    "update_fields": list(update_data.dict(exclude_none=True).keys()) if update_data else []
                }
            )
            
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to update project: {str(e)}"
            )
        finally:
            # Clear logging context
            audit_logger.clear_request_context()
            performance_logger.clear_request_context()
    
    @log_function_call(operation="archive", resource_type="project")
    async def archive_project(
        self, 
        project_id: str, 
        tenant_id: str,
        user_id: str
    ) -> Optional[ProjectArchiveResponse]:
        """
        Archive a project (soft deletion) with ownership validation.
        
        Args:
            project_id: Project ID to archive
            tenant_id: Tenant ID for isolation
            user_id: ID of user archiving the project
            
        Returns:
            Archive response with confirmation or None if not found
            
        Raises:
            HTTPException: If archive operation fails
        """
        # Set logging context
        audit_logger.set_request_context(tenant_id=tenant_id, user_id=user_id)
        performance_logger.set_request_context(tenant_id=tenant_id, user_id=user_id)
        
        try:
            logger.info(
                message="Starting project archival",
                operation="archive",
                resource_type="project",
                resource_id=project_id
            )
            
            # Verify project exists and belongs to tenant (ownership validation)
            existing_project = await self.get_project(project_id, tenant_id)
            if not existing_project:
                logger.warning(
                    message="Project not found or access denied for archival",
                    operation="archive",
                    resource_type="project",
                    resource_id=project_id,
                    error_code=ErrorCode.PROJECT_NOT_FOUND,
                    error_severity=ErrorSeverity.MEDIUM
                )
                
                audit_logger.log_operation(
                    operation="archive",
                    resource_type="project",
                    resource_id=project_id,
                    success=False,
                    error_code=ErrorCode.PROJECT_NOT_FOUND,
                    reason="Project not found or cross-tenant access"
                )
                
                return None
            
            # Check if project is already archived
            if existing_project.status == ProjectStatus.ARCHIVED:
                logger.info(
                    message="Project already archived",
                    operation="archive",
                    resource_type="project",
                    resource_id=project_id,
                    extra_data={
                        "project_name": existing_project.name,
                        "already_archived_at": existing_project.archived_at.isoformat() if existing_project.archived_at else None,
                        "already_archived_by": existing_project.archived_by
                    }
                )
                
                audit_logger.log_operation(
                    operation="archive",
                    resource_type="project",
                    resource_id=project_id,
                    success=True,
                    reason="Project was already archived - no action needed"
                )
                
                # Return archive response for already archived project
                return ProjectArchiveResponse(
                    id=project_id,
                    name=existing_project.name,
                    archived_at=existing_project.archived_at or datetime.utcnow(),
                    archived_by=existing_project.archived_by or user_id,
                    message="Project was already archived"
                )
            
            # Perform soft deletion by updating status and adding archive metadata
            now = datetime.utcnow()
            archive_data = {
                "status": ProjectStatus.ARCHIVED,
                "archived_at": now,
                "archived_by": user_id,
                "updated_at": now,
                "updated_by": user_id
            }
            
            # Track changes for audit logging
            changes = {
                "status": {"old": existing_project.status, "new": ProjectStatus.ARCHIVED},
                "archived_at": {"old": None, "new": now},
                "archived_by": {"old": None, "new": user_id}
            }
            
            # Update document in Firestore with performance logging
            with performance_logger.log_database_operation(
                operation="update",
                collection=self.collection_name,
                document_id=project_id,
                query_params={"operation_type": "archive"}
            ):
                doc_ref = self.db.collection(self.collection_name).document(project_id)
                doc_ref.update(archive_data)
            
            # Log successful audit trail
            audit_logger.log_operation(
                operation="archive",
                resource_type="project",
                resource_id=project_id,
                success=True,
                changes=changes,
                reason="User requested project archival"
            )
            
            logger.info(
                message="Successfully archived project",
                operation="archive",
                resource_type="project",
                resource_id=project_id,
                extra_data={
                    "project_name": existing_project.name,
                    "previous_status": existing_project.status,
                    "archived_at": now.isoformat()
                }
            )
            
            # Return archive confirmation
            return ProjectArchiveResponse(
                id=project_id,
                name=existing_project.name,
                archived_at=now,
                archived_by=user_id,
                message="Project has been successfully archived"
            )
            
        except Exception as e:
            # Log failed audit trail
            audit_logger.log_operation(
                operation="archive",
                resource_type="project",
                resource_id=project_id,
                success=False,
                error_code=ErrorCode.DATABASE_ERROR,
                reason=f"Project archival failed: {str(e)}"
            )
            
            logger.error(
                message="Failed to archive project",
                operation="archive",
                resource_type="project",
                resource_id=project_id,
                error_code=ErrorCode.DATABASE_ERROR,
                error_severity=ErrorSeverity.HIGH,
                exception=e,
                extra_data={"tenant_id": tenant_id}
            )
            
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to archive project: {str(e)}"
            )
        finally:
            # Clear logging context
            audit_logger.clear_request_context()
            performance_logger.clear_request_context()
    
    async def get_project_stats(self, project_id: str, tenant_id: str) -> Dict[str, Any]:
        """
        Get project statistics (user stories, test cases, etc.).
        
        Args:
            project_id: Project ID
            tenant_id: Tenant ID for isolation
            
        Returns:
            Project statistics
        """
        # Verify project exists and belongs to tenant
        project = await self.get_project(project_id, tenant_id)
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # Count user stories
        user_stories_query = (self.db.collection("user-stories")
                             .where("project_id", "==", project_id)
                             .where("tenant_id", "==", tenant_id))
        user_stories_count = len(list(user_stories_query.stream()))
        
        # Count test cases
        test_cases_query = (self.db.collection("test-cases")
                           .where("project_id", "==", project_id)
                           .where("tenant_id", "==", tenant_id))
        test_cases_count = len(list(test_cases_query.stream()))
        
        return {
            "project_id": project_id,
            "user_stories_count": user_stories_count,
            "test_cases_count": test_cases_count,
            "status": project.get("status", "active"),
            "created_at": project.get("created_at"),
            "updated_at": project.get("updated_at")
        }
    
    async def validate_project_access(
        self, 
        project_id: str, 
        tenant_id: str,
        user_role: str
    ) -> bool:
        """
        Validate if user has access to project based on role.
        
        Args:
            project_id: Project ID
            tenant_id: Tenant ID
            user_role: User's role
            
        Returns:
            True if user has access, False otherwise
        """
        # Check if project exists and belongs to tenant
        project = await self.get_project(project_id, tenant_id)
        if not project:
            return False
        
        # Role-based access control
        read_roles = ["viewer", "qa_engineer", "project_manager", "tenant_admin", "super_admin"]
        write_roles = ["project_manager", "tenant_admin", "super_admin"]
        
        # For now, just check read access
        return user_role in read_roles
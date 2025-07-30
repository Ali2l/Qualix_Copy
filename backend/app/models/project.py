"""
Project-related Pydantic models for the Qualix application.

This module defines the data models for project management functionality,
including project creation, updates, and responses.
"""

from datetime import datetime
from typing import List, Optional
from pydantic import Field, validator

from .common import BaseModel, ProjectStatus, Priority
from pydantic import BaseModel as PydanticBaseModel


class ProjectBase(PydanticBaseModel):
    """
    Base project model with common fields.
    
    This model defines the core fields that are shared across project operations
    and includes validation rules for data integrity.
    """
    name: str = Field(
        ..., 
        min_length=1, 
        max_length=255, 
        description="Project name (1-255 characters, automatically trimmed)"
    )
    description: Optional[str] = Field(
        None, 
        max_length=2000, 
        description="Optional project description (max 2000 characters)"
    )
    status: ProjectStatus = Field(
        ProjectStatus.ACTIVE, 
        description="Current project status (active, draft, archived)"
    )
    priority: Priority = Field(
        Priority.MEDIUM, 
        description="Project priority level (low, medium, high, critical)"
    )

    @validator('name')
    def validate_name(cls, v):
        """
        Validate and normalize project name.
        
        Ensures the name is not empty after trimming whitespace and returns
        the trimmed version for consistent storage.
        
        Args:
            v: The project name value to validate
            
        Returns:
            str: The trimmed project name
            
        Raises:
            ValueError: If the name is empty after trimming
        """
        if not v or not v.strip():
            raise ValueError('Project name cannot be empty or contain only whitespace')
        trimmed = v.strip()
        if len(trimmed) < 1:
            raise ValueError('Project name must be at least 1 character long')
        return trimmed

    @validator('description')
    def validate_description(cls, v):
        """
        Validate and normalize project description.
        
        Trims whitespace from description if provided.
        
        Args:
            v: The project description value to validate
            
        Returns:
            Optional[str]: The trimmed description or None
        """
        if v is not None:
            return v.strip() if v.strip() else None
        return v


class ProjectCreate(ProjectBase):
    """
    Model for creating a new project.
    
    This model is used for project creation requests and inherits all validation
    rules from ProjectBase. The tenant_id, created_by, and timestamps will be
    automatically set by the backend service based on the authenticated user context.
    """
    # Override to make description required for creation
    description: str = Field(
        ..., 
        min_length=1,
        max_length=2000, 
        description="Project description (required for creation, 1-2000 characters)"
    )

    @validator('description')
    def validate_description_required(cls, v):
        """
        Validate that description is provided and not empty for project creation.
        
        Args:
            v: The project description value to validate
            
        Returns:
            str: The trimmed description
            
        Raises:
            ValueError: If the description is empty after trimming
        """
        if not v or not v.strip():
            raise ValueError('Project description is required and cannot be empty')
        return v.strip()


class ProjectUpdate(PydanticBaseModel):
    """
    Model for updating an existing project.
    
    This model allows partial updates to project fields. Only the fields that are
    provided will be updated. All fields are optional to support partial updates.
    The updated_at and updated_by fields will be automatically set by the service.
    """
    name: Optional[str] = Field(
        None, 
        min_length=1, 
        max_length=255, 
        description="Updated project name (1-255 characters, automatically trimmed)"
    )
    description: Optional[str] = Field(
        None, 
        max_length=2000, 
        description="Updated project description (max 2000 characters)"
    )
    status: Optional[ProjectStatus] = Field(
        None, 
        description="Updated project status (active, draft, archived)"
    )
    priority: Optional[Priority] = Field(
        None, 
        description="Updated project priority level (low, medium, high, critical)"
    )

    @validator('name')
    def validate_name(cls, v):
        """
        Validate and normalize project name for updates.
        
        Ensures the name is not empty after trimming whitespace if provided.
        
        Args:
            v: The project name value to validate
            
        Returns:
            Optional[str]: The trimmed project name or None
            
        Raises:
            ValueError: If the name is empty after trimming
        """
        if v is not None:
            if not v.strip():
                raise ValueError('Project name cannot be empty or contain only whitespace')
            trimmed = v.strip()
            if len(trimmed) < 1:
                raise ValueError('Project name must be at least 1 character long')
            return trimmed
        return v

    @validator('description')
    def validate_description(cls, v):
        """
        Validate and normalize project description for updates.
        
        Trims whitespace from description if provided.
        
        Args:
            v: The project description value to validate
            
        Returns:
            Optional[str]: The trimmed description or None
        """
        if v is not None:
            return v.strip() if v.strip() else None
        return v


class ProjectResponse(ProjectBase):
    """
    Model for project API responses.
    
    This model represents the complete project data returned by API endpoints,
    including metadata fields and computed statistics.
    """
    id: str = Field(..., description="Unique project identifier (UUID)")
    user_story_count: int = Field(0, description="Number of user stories in the project")
    test_case_count: int = Field(0, description="Number of test cases in the project")
    created_by: str = Field(..., description="ID of the user who created the project")
    created_at: datetime = Field(..., description="Timestamp when the project was created")
    updated_at: Optional[datetime] = Field(None, description="Timestamp when the project was last updated")
    updated_by: Optional[str] = Field(None, description="ID of the user who last updated the project")
    archived_at: Optional[datetime] = Field(None, description="Timestamp when the project was archived")
    archived_by: Optional[str] = Field(None, description="ID of the user who archived the project")
    
    class Config:
        """Pydantic configuration for project response."""
        # Allow extra fields for future extensibility
        extra = "ignore"
        # Use ISO format for datetime serialization
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }


class ProjectListResponse(BaseModel):
    """
    Model for paginated project list responses.
    
    This model provides a structured response for project listing endpoints
    with pagination metadata and filtering information.
    """
    projects: List[ProjectResponse] = Field(..., description="List of projects for the current page")
    total: int = Field(..., ge=0, description="Total number of projects matching the filter criteria")
    page: int = Field(..., ge=1, description="Current page number (1-based)")
    page_size: int = Field(..., ge=1, le=100, description="Number of items per page (1-100)")
    has_next: bool = Field(..., description="Whether there are more pages available")
    has_previous: bool = Field(..., description="Whether there are previous pages available")
    total_pages: int = Field(..., ge=0, description="Total number of pages available")


class ProjectArchiveResponse(PydanticBaseModel):
    """
    Model for project archive operation responses.
    
    This model is returned when a project is successfully archived (soft deleted).
    It provides confirmation of the operation and relevant metadata.
    """
    id: str = Field(..., description="ID of the archived project")
    name: str = Field(..., description="Name of the archived project")
    archived_at: datetime = Field(..., description="Timestamp when the project was archived")
    archived_by: str = Field(..., description="ID of the user who archived the project")
    message: str = Field(
        "Project has been successfully archived", 
        description="Confirmation message for the archive operation"
    )
    
    class Config:
        """Pydantic configuration for project archive response."""
        # Use ISO format for datetime serialization
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }


class ProjectStats(BaseModel):
    """
    Model for project statistics and analytics.
    
    This model provides aggregated statistics about projects within a tenant,
    useful for dashboard and reporting functionality.
    """
    total_projects: int = Field(..., ge=0, description="Total number of projects in the tenant")
    active_projects: int = Field(..., ge=0, description="Number of active projects")
    draft_projects: int = Field(..., ge=0, description="Number of draft projects")
    archived_projects: int = Field(..., ge=0, description="Number of archived projects")
    total_user_stories: int = Field(..., ge=0, description="Total user stories across all projects")
    total_test_cases: int = Field(..., ge=0, description="Total test cases across all projects")
    last_updated: datetime = Field(..., description="Timestamp when statistics were last calculated")
    
    class Config:
        """Pydantic configuration for project stats."""
        # Use ISO format for datetime serialization
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }
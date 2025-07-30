"""
User story-related Pydantic models for the Qualix application.

This module defines the data models for user story management functionality,
including user story creation, updates, and responses.
"""

from typing import List, Optional
from pydantic import Field, validator

from .common import BaseModel, UserStoryStatus, Priority


class UserStoryBase(BaseModel):
    """Base user story model with common fields."""
    title: str = Field(..., min_length=1, max_length=255, description="User story title")
    description: str = Field(..., min_length=1, max_length=5000, description="User story description")
    acceptance_criteria: List[str] = Field(..., min_items=1, description="List of acceptance criteria")
    project_id: str = Field(..., description="ID of the project this user story belongs to")
    status: UserStoryStatus = Field(UserStoryStatus.DRAFT, description="Current user story status")
    priority: Priority = Field(Priority.MEDIUM, description="User story priority level")
    story_points: Optional[int] = Field(None, ge=1, le=100, description="Story points for estimation")

    @validator('title')
    def validate_title(cls, v):
        """Validate user story title is not empty after stripping whitespace."""
        if not v.strip():
            raise ValueError('User story title cannot be empty')
        return v.strip()

    @validator('description')
    def validate_description(cls, v):
        """Validate user story description is not empty after stripping whitespace."""
        if not v.strip():
            raise ValueError('User story description cannot be empty')
        return v.strip()

    @validator('acceptance_criteria')
    def validate_acceptance_criteria(cls, v):
        """Validate acceptance criteria list is not empty and contains valid items."""
        if not v:
            raise ValueError('At least one acceptance criterion is required')
        
        # Remove empty criteria and strip whitespace
        cleaned_criteria = [criterion.strip() for criterion in v if criterion.strip()]
        
        if not cleaned_criteria:
            raise ValueError('At least one non-empty acceptance criterion is required')
        
        return cleaned_criteria


class UserStoryCreate(UserStoryBase):
    """Model for creating a new user story."""
    # Inherits all fields from UserStoryBase
    # tenant_id will be set by the backend based on authenticated user
    pass


class UserStoryUpdate(BaseModel):
    """Model for updating an existing user story."""
    title: Optional[str] = Field(None, min_length=1, max_length=255, description="User story title")
    description: Optional[str] = Field(None, min_length=1, max_length=5000, description="User story description")
    acceptance_criteria: Optional[List[str]] = Field(None, min_items=1, description="List of acceptance criteria")
    status: Optional[UserStoryStatus] = Field(None, description="Current user story status")
    priority: Optional[Priority] = Field(None, description="User story priority level")
    story_points: Optional[int] = Field(None, ge=1, le=100, description="Story points for estimation")

    @validator('title')
    def validate_title(cls, v):
        """Validate user story title is not empty after stripping whitespace."""
        if v is not None and not v.strip():
            raise ValueError('User story title cannot be empty')
        return v.strip() if v else v

    @validator('description')
    def validate_description(cls, v):
        """Validate user story description is not empty after stripping whitespace."""
        if v is not None and not v.strip():
            raise ValueError('User story description cannot be empty')
        return v.strip() if v else v

    @validator('acceptance_criteria')
    def validate_acceptance_criteria(cls, v):
        """Validate acceptance criteria list contains valid items."""
        if v is not None:
            # Remove empty criteria and strip whitespace
            cleaned_criteria = [criterion.strip() for criterion in v if criterion.strip()]
            
            if not cleaned_criteria:
                raise ValueError('At least one non-empty acceptance criterion is required')
            
            return cleaned_criteria
        return v


class UserStoryResponse(UserStoryBase):
    """Model for user story API responses."""
    id: str = Field(..., description="Unique user story identifier")
    project_name: Optional[str] = Field(None, description="Name of the project this user story belongs to")
    test_case_count: Optional[int] = Field(0, description="Number of test cases generated from this user story")
    created_by: Optional[str] = Field(None, description="ID of the user who created the user story")
    
    class Config:
        """Pydantic configuration for user story response."""
        # Allow extra fields for future extensibility
        extra = "ignore"


class UserStoryListResponse(BaseModel):
    """Model for paginated user story list responses."""
    user_stories: List[UserStoryResponse] = Field(..., description="List of user stories")
    total: int = Field(..., description="Total number of user stories")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Number of items per page")
    has_next: bool = Field(..., description="Whether there are more pages")
    has_previous: bool = Field(..., description="Whether there are previous pages")


class UserStoryStats(BaseModel):
    """Model for user story statistics."""
    total_user_stories: int = Field(..., description="Total number of user stories")
    draft_stories: int = Field(..., description="Number of draft user stories")
    ready_stories: int = Field(..., description="Number of ready user stories")
    in_progress_stories: int = Field(..., description="Number of in-progress user stories")
    completed_stories: int = Field(..., description="Number of completed user stories")
    average_story_points: Optional[float] = Field(None, description="Average story points per user story")
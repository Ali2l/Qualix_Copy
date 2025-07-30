"""
Common Pydantic models and shared types for the Qualix application.

This module provides base model classes and shared enums/types that are used
across different domain models in the application.
"""

from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel as PydanticBaseModel, Field


class BaseModel(PydanticBaseModel):
    """
    Base model class that provides common fields for all domain models.
    
    All models in the application should inherit from this base class to ensure
    consistent structure and tenant isolation.
    """
    id: Optional[str] = Field(None, description="Unique identifier for the record")
    created_at: Optional[datetime] = Field(None, description="Timestamp when the record was created")
    updated_at: Optional[datetime] = Field(None, description="Timestamp when the record was last updated")
    tenant_id: str = Field(..., description="Tenant ID for multi-tenant isolation")

    class Config:
        """Pydantic configuration for the base model."""
        # Allow population by field name or alias (renamed in V2)
        validate_by_name = True
        # Use enum values instead of enum names in JSON
        use_enum_values = True
        # Validate assignment to ensure data integrity
        validate_assignment = True


class ProjectStatus(str, Enum):
    """Enumeration of possible project statuses."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"
    DRAFT = "draft"


class UserStoryStatus(str, Enum):
    """Enumeration of possible user story statuses."""
    DRAFT = "draft"
    READY = "ready"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class TestCaseStatus(str, Enum):
    """Enumeration of possible test case statuses."""
    DRAFT = "draft"
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    ARCHIVED = "archived"


class Priority(str, Enum):
    """Enumeration of priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class UserRole(str, Enum):
    """Enumeration of user roles in the system."""
    SUPER_ADMIN = "super_admin"
    TENANT_ADMIN = "tenant_admin"
    PROJECT_MANAGER = "project_manager"
    QA_ENGINEER = "qa_engineer"
    VIEWER = "viewer"
"""
Pydantic models for the Qualix application.

This package contains all the data models used for API request/response validation,
database schema definition, and data transfer between application layers.
"""

# Import common types and base models
from .common import (
    BaseModel,
    ProjectStatus,
    UserStoryStatus,
    TestCaseStatus,
    Priority,
    UserRole
)

# Import project models
from .project import (
    ProjectBase,
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectListResponse,
    ProjectStats
)

# Import user story models
from .user_story import (
    UserStoryBase,
    UserStoryCreate,
    UserStoryUpdate,
    UserStoryResponse,
    UserStoryListResponse,
    UserStoryStats
)

# Import test case models
from .test_case import (
    TestStep,
    TestCaseBase,
    TestCaseCreate,
    TestCaseUpdate,
    TestCaseResponse,
    TestCaseListResponse,
    TestCaseStats,
    AIGenerateTestCasesRequest,
    AIGenerateTestCasesResponse
)

__all__ = [
    # Common types
    "BaseModel",
    "ProjectStatus",
    "UserStoryStatus", 
    "TestCaseStatus",
    "Priority",
    "UserRole",
    
    # Project models
    "ProjectBase",
    "ProjectCreate",
    "ProjectUpdate", 
    "ProjectResponse",
    "ProjectListResponse",
    "ProjectStats",
    
    # User story models
    "UserStoryBase",
    "UserStoryCreate",
    "UserStoryUpdate",
    "UserStoryResponse", 
    "UserStoryListResponse",
    "UserStoryStats",
    
    # Test case models
    "TestStep",
    "TestCaseBase",
    "TestCaseCreate",
    "TestCaseUpdate",
    "TestCaseResponse",
    "TestCaseListResponse", 
    "TestCaseStats",
    "AIGenerateTestCasesRequest",
    "AIGenerateTestCasesResponse"
]
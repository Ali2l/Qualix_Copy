"""
Test case-related Pydantic models for the Qualix application.

This module defines the data models for test case management functionality,
including test case creation, updates, and responses.
"""

from typing import List, Optional
from pydantic import Field, validator

from .common import BaseModel, TestCaseStatus, Priority


class TestStep(BaseModel):
    """Model for individual test steps within a test case."""
    step_number: int = Field(..., ge=1, description="Sequential step number")
    action: str = Field(..., min_length=1, max_length=1000, description="Action to perform in this step")
    expected_result: str = Field(..., min_length=1, max_length=1000, description="Expected result for this step")

    @validator('action')
    def validate_action(cls, v):
        """Validate test step action is not empty after stripping whitespace."""
        if not v.strip():
            raise ValueError('Test step action cannot be empty')
        return v.strip()

    @validator('expected_result')
    def validate_expected_result(cls, v):
        """Validate expected result is not empty after stripping whitespace."""
        if not v.strip():
            raise ValueError('Expected result cannot be empty')
        return v.strip()


class TestCaseBase(BaseModel):
    """Base test case model with common fields."""
    title: str = Field(..., min_length=1, max_length=255, description="Test case title")
    description: str = Field(..., min_length=1, max_length=2000, description="Test case description")
    preconditions: Optional[str] = Field(None, max_length=1000, description="Prerequisites for executing the test")
    test_steps: List[TestStep] = Field(..., min_items=1, description="List of test steps")
    expected_result: str = Field(..., min_length=1, max_length=1000, description="Overall expected result")
    user_story_id: str = Field(..., description="ID of the user story this test case belongs to")
    status: TestCaseStatus = Field(TestCaseStatus.DRAFT, description="Current test case status")
    priority: Priority = Field(Priority.MEDIUM, description="Test case priority level")
    test_type: Optional[str] = Field("functional", description="Type of test (functional, integration, etc.)")
    tags: Optional[List[str]] = Field(default_factory=list, description="Tags for categorizing test cases")

    @validator('title')
    def validate_title(cls, v):
        """Validate test case title is not empty after stripping whitespace."""
        if not v.strip():
            raise ValueError('Test case title cannot be empty')
        return v.strip()

    @validator('description')
    def validate_description(cls, v):
        """Validate test case description is not empty after stripping whitespace."""
        if not v.strip():
            raise ValueError('Test case description cannot be empty')
        return v.strip()

    @validator('expected_result')
    def validate_expected_result(cls, v):
        """Validate expected result is not empty after stripping whitespace."""
        if not v.strip():
            raise ValueError('Expected result cannot be empty')
        return v.strip()

    @validator('test_steps')
    def validate_test_steps(cls, v):
        """Validate test steps are properly numbered and not empty."""
        if not v:
            raise ValueError('At least one test step is required')
        
        # Ensure step numbers are sequential starting from 1
        for i, step in enumerate(v, 1):
            if step.step_number != i:
                step.step_number = i
        
        return v

    @validator('tags')
    def validate_tags(cls, v):
        """Clean and validate tags list."""
        if v:
            # Remove empty tags and strip whitespace
            cleaned_tags = [tag.strip().lower() for tag in v if tag.strip()]
            # Remove duplicates while preserving order
            seen = set()
            return [tag for tag in cleaned_tags if not (tag in seen or seen.add(tag))]
        return v or []


class TestCaseCreate(TestCaseBase):
    """Model for creating a new test case."""
    # Inherits all fields from TestCaseBase
    # tenant_id will be set by the backend based on authenticated user
    pass


class TestCaseUpdate(BaseModel):
    """Model for updating an existing test case."""
    title: Optional[str] = Field(None, min_length=1, max_length=255, description="Test case title")
    description: Optional[str] = Field(None, min_length=1, max_length=2000, description="Test case description")
    preconditions: Optional[str] = Field(None, max_length=1000, description="Prerequisites for executing the test")
    test_steps: Optional[List[TestStep]] = Field(None, min_items=1, description="List of test steps")
    expected_result: Optional[str] = Field(None, min_length=1, max_length=1000, description="Overall expected result")
    status: Optional[TestCaseStatus] = Field(None, description="Current test case status")
    priority: Optional[Priority] = Field(None, description="Test case priority level")
    test_type: Optional[str] = Field(None, description="Type of test (functional, integration, etc.)")
    tags: Optional[List[str]] = Field(None, description="Tags for categorizing test cases")

    @validator('title')
    def validate_title(cls, v):
        """Validate test case title is not empty after stripping whitespace."""
        if v is not None and not v.strip():
            raise ValueError('Test case title cannot be empty')
        return v.strip() if v else v

    @validator('description')
    def validate_description(cls, v):
        """Validate test case description is not empty after stripping whitespace."""
        if v is not None and not v.strip():
            raise ValueError('Test case description cannot be empty')
        return v.strip() if v else v

    @validator('expected_result')
    def validate_expected_result(cls, v):
        """Validate expected result is not empty after stripping whitespace."""
        if v is not None and not v.strip():
            raise ValueError('Expected result cannot be empty')
        return v.strip() if v else v

    @validator('test_steps')
    def validate_test_steps(cls, v):
        """Validate test steps are properly numbered and not empty."""
        if v is not None:
            if not v:
                raise ValueError('At least one test step is required')
            
            # Ensure step numbers are sequential starting from 1
            for i, step in enumerate(v, 1):
                if step.step_number != i:
                    step.step_number = i
        
        return v

    @validator('tags')
    def validate_tags(cls, v):
        """Clean and validate tags list."""
        if v is not None:
            # Remove empty tags and strip whitespace
            cleaned_tags = [tag.strip().lower() for tag in v if tag.strip()]
            # Remove duplicates while preserving order
            seen = set()
            return [tag for tag in cleaned_tags if not (tag in seen or seen.add(tag))]
        return v


class TestCaseResponse(TestCaseBase):
    """Model for test case API responses."""
    id: str = Field(..., description="Unique test case identifier")
    user_story_title: Optional[str] = Field(None, description="Title of the user story this test case belongs to")
    project_id: Optional[str] = Field(None, description="ID of the project this test case belongs to")
    project_name: Optional[str] = Field(None, description="Name of the project this test case belongs to")
    created_by: Optional[str] = Field(None, description="ID of the user who created the test case")
    reviewed_by: Optional[str] = Field(None, description="ID of the user who reviewed the test case")
    reviewed_at: Optional[str] = Field(None, description="Timestamp when the test case was reviewed")
    
    class Config:
        """Pydantic configuration for test case response."""
        # Allow extra fields for future extensibility
        extra = "ignore"


class TestCaseListResponse(BaseModel):
    """Model for paginated test case list responses."""
    test_cases: List[TestCaseResponse] = Field(..., description="List of test cases")
    total: int = Field(..., description="Total number of test cases")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Number of items per page")
    has_next: bool = Field(..., description="Whether there are more pages")
    has_previous: bool = Field(..., description="Whether there are previous pages")


class TestCaseStats(BaseModel):
    """Model for test case statistics."""
    total_test_cases: int = Field(..., description="Total number of test cases")
    draft_test_cases: int = Field(..., description="Number of draft test cases")
    pending_review_test_cases: int = Field(..., description="Number of test cases pending review")
    approved_test_cases: int = Field(..., description="Number of approved test cases")
    rejected_test_cases: int = Field(..., description="Number of rejected test cases")
    test_cases_by_priority: dict = Field(..., description="Test cases grouped by priority level")
    test_cases_by_type: dict = Field(..., description="Test cases grouped by test type")


class AIGenerateTestCasesRequest(BaseModel):
    """Model for AI test case generation requests."""
    user_story_id: str = Field(..., description="ID of the user story to generate test cases for")
    num_test_cases: Optional[int] = Field(3, ge=1, le=10, description="Number of test cases to generate")
    test_types: Optional[List[str]] = Field(
        default_factory=lambda: ["functional"], 
        description="Types of test cases to generate"
    )
    include_edge_cases: Optional[bool] = Field(True, description="Whether to include edge case scenarios")
    
    @validator('test_types')
    def validate_test_types(cls, v):
        """Validate and clean test types list."""
        if v:
            valid_types = {"functional", "integration", "ui", "api", "performance", "security", "edge_case"}
            cleaned_types = [t.strip().lower() for t in v if t.strip().lower() in valid_types]
            return cleaned_types if cleaned_types else ["functional"]
        return ["functional"]


class AIGenerateTestCasesResponse(BaseModel):
    """Model for AI test case generation responses."""
    generated_test_cases: List[TestCaseCreate] = Field(..., description="List of generated test cases")
    user_story_id: str = Field(..., description="ID of the user story used for generation")
    generation_metadata: dict = Field(..., description="Metadata about the generation process")
    success: bool = Field(..., description="Whether the generation was successful")
    message: Optional[str] = Field(None, description="Additional information about the generation")
"""
Test case management API routes.

This module handles CRUD operations for test cases, including creation,
retrieval, updating, deletion, and approval workflows.
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import JSONResponse
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel

# Create router instance
router = APIRouter()

# Request/Response models
class CreateTestCaseRequest(BaseModel):
    title: str
    description: str
    steps: List[str]
    expected_result: str
    user_story_id: str
    priority: Optional[str] = "medium"
    type: Optional[str] = "manual"
    tags: Optional[List[str]] = []
    estimated_duration: Optional[int] = None

class UpdateTestCaseRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    steps: Optional[List[str]] = None
    expected_result: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    type: Optional[str] = None
    tags: Optional[List[str]] = None
    estimated_duration: Optional[int] = None

class ReviewTestCaseRequest(BaseModel):
    status: str  # "approved" or "rejected"
    review_comments: Optional[str] = None


@router.get("/", summary="List test cases")
async def list_test_cases(
    project_id: Optional[str] = Query(None, description="Filter by project ID"),
    user_story_id: Optional[str] = Query(None, description="Filter by user story ID"),
    status: Optional[str] = Query(None, description="Filter by status"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    priority: Optional[str] = Query(None, description="Filter by priority"),
    type: Optional[str] = Query(None, description="Filter by type"),
    search: Optional[str] = Query(None, description="Search in title and description")
):
    """
    Retrieve test cases with optional filtering.
    
    Args:
        project_id: Optional project ID to filter test cases
        user_story_id: Optional user story ID to filter test cases
        status: Optional status to filter test cases
        
    Returns:
        List of test cases
    """
    # Placeholder implementation with dummy data
    dummy_test_cases = [
        {
            "id": "tc-001",
            "title": "Valid Login Test",
            "description": "Test successful login with valid credentials",
            "user_story_id": "story-001",
            "project_id": "proj-001",
            "steps": [
                "Navigate to login page",
                "Enter valid username and password",
                "Click login button",
                "Verify redirect to dashboard"
            ],
            "expected_result": "User should be successfully logged in and redirected to dashboard",
            "status": "approved",
            "priority": "high",
            "type": "functional",
            "created_by": "user-qa-001",
            "approved_by": "user-pm-001",
            "created_at": "2025-01-16T10:30:00Z",
            "updated_at": "2025-01-20T15:45:00Z"
        },
        {
            "id": "tc-002",
            "title": "Invalid Login Test",
            "description": "Test login failure with invalid credentials",
            "user_story_id": "story-001",
            "project_id": "proj-001",
            "steps": [
                "Navigate to login page",
                "Enter invalid username and password",
                "Click login button",
                "Verify error message is displayed"
            ],
            "expected_result": "Error message should be displayed and user should remain on login page",
            "status": "approved",
            "priority": "high",
            "type": "negative",
            "created_by": "user-qa-001",
            "approved_by": "user-pm-001",
            "created_at": "2025-01-16T11:00:00Z",
            "updated_at": "2025-01-20T15:50:00Z"
        },
        {
            "id": "tc-003",
            "title": "Create Test Case with Valid Data",
            "description": "Test creating a test case with all required fields",
            "user_story_id": "story-002",
            "project_id": "proj-001",
            "steps": [
                "Navigate to test case creation page",
                "Fill in all required fields",
                "Select associated user story",
                "Click save button",
                "Verify test case is created successfully"
            ],
            "expected_result": "Test case should be created and linked to the user story",
            "status": "pending_review",
            "priority": "medium",
            "type": "functional",
            "created_by": "user-qa-002",
            "created_at": "2025-01-22T09:15:00Z",
            "updated_at": "2025-01-22T09:15:00Z"
        },
        {
            "id": "tc-004",
            "title": "AI Test Case Generation Happy Path",
            "description": "Test successful AI generation of test cases from user story",
            "user_story_id": "story-003",
            "project_id": "proj-001",
            "steps": [
                "Select a user story with acceptance criteria",
                "Click 'Generate Test Cases' button",
                "Wait for AI processing",
                "Review generated test cases",
                "Verify test cases match acceptance criteria"
            ],
            "expected_result": "AI should generate relevant test cases based on user story acceptance criteria",
            "status": "draft",
            "priority": "medium",
            "type": "functional",
            "created_by": "user-qa-001",
            "created_at": "2025-01-23T14:20:00Z",
            "updated_at": "2025-01-23T14:20:00Z"
        },
        {
            "id": "tc-005",
            "title": "Test Case Approval Workflow",
            "description": "Test the approval process for pending test cases",
            "user_story_id": "story-004",
            "project_id": "proj-001",
            "steps": [
                "Login as project manager",
                "Navigate to pending test cases",
                "Review test case details",
                "Click approve button",
                "Verify status changes to approved"
            ],
            "expected_result": "Test case status should change to approved and be ready for execution",
            "status": "approved",
            "priority": "high",
            "type": "workflow",
            "created_by": "user-qa-002",
            "approved_by": "user-pm-001",
            "created_at": "2025-01-21T16:30:00Z",
            "updated_at": "2025-01-24T10:15:00Z"
        },
        {
            "id": "tc-006",
            "title": "Multi-tenant Project Isolation",
            "description": "Verify projects are isolated between tenants",
            "user_story_id": "story-005",
            "project_id": "proj-002",
            "steps": [
                "Login as tenant admin for tenant A",
                "Create a project",
                "Login as tenant admin for tenant B",
                "Attempt to view tenant A's project",
                "Verify access is denied"
            ],
            "expected_result": "Tenant B should not be able to access tenant A's projects",
            "status": "approved",
            "priority": "critical",
            "type": "security",
            "created_by": "user-qa-003",
            "approved_by": "user-pm-002",
            "created_at": "2025-01-19T11:45:00Z",
            "updated_at": "2025-01-23T13:20:00Z"
        }
    ]
    
    # Apply filters
    filtered_test_cases = dummy_test_cases
    
    if project_id:
        filtered_test_cases = [tc for tc in filtered_test_cases if tc["project_id"] == project_id]
    
    if user_story_id:
        filtered_test_cases = [tc for tc in filtered_test_cases if tc["user_story_id"] == user_story_id]
    
    if status:
        filtered_test_cases = [tc for tc in filtered_test_cases if tc["status"] == status]
    
    if priority:
        filtered_test_cases = [tc for tc in filtered_test_cases if tc["priority"] == priority]
    
    if type:
        filtered_test_cases = [tc for tc in filtered_test_cases if tc["type"] == type]
    
    if search:
        search_lower = search.lower()
        filtered_test_cases = [
            tc for tc in filtered_test_cases 
            if search_lower in tc["title"].lower() or 
               search_lower in tc["description"].lower()
        ]
    
    # Apply pagination
    total = len(filtered_test_cases)
    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    paginated_test_cases = filtered_test_cases[start_idx:end_idx]
    
    return JSONResponse(
        status_code=200,
        content={
            "data": {
                "testCases": paginated_test_cases,
                "total": total,
                "page": page,
                "limit": limit
            },
            "message": "Test cases retrieved successfully"
        }
    )


@router.post("/", summary="Create a new test case")
async def create_test_case(test_case_data: CreateTestCaseRequest):
    """
    Create a new test case for a user story.
    
    Returns:
        Created test case information
    """
    # Generate a unique ID (in real implementation, this would come from database)
    import uuid
    test_case_id = f"tc-{str(uuid.uuid4())[:8]}"
    
    # Create test case object
    new_test_case = {
        "id": test_case_id,
        "title": test_case_data.title,
        "description": test_case_data.description,
        "steps": test_case_data.steps,
        "expected_result": test_case_data.expected_result,
        "user_story_id": test_case_data.user_story_id,
        "project_id": "proj-001",  # Would be derived from user story
        "priority": test_case_data.priority,
        "status": "draft",
        "type": test_case_data.type,
        "tags": test_case_data.tags or [],
        "estimated_duration": test_case_data.estimated_duration,
        "created_by": "user-qa-001",  # Would come from auth context
        "tenant_id": "tenant-001",    # Would come from auth context
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }
    
    return JSONResponse(
        status_code=201,
        content={
            "data": new_test_case,
            "message": "Test case created successfully"
        }
    )


@router.get("/{test_case_id}", summary="Get test case by ID")
async def get_test_case(test_case_id: str):
    """
    Retrieve a specific test case by ID.
    
    Args:
        test_case_id: Unique identifier for the test case
        
    Returns:
        Test case details
    """
    # Placeholder implementation
    return JSONResponse(
        status_code=200,
        content={
            "data": {
                "id": test_case_id,
                "title": "Sample Test Case",
                "description": "Sample test case description",
                "user_story_id": "sample-story-id",
                "steps": [
                    "Step 1: Open application",
                    "Step 2: Login with valid credentials",
                    "Step 3: Navigate to dashboard"
                ],
                "expected_result": "User should see dashboard with welcome message",
                "status": "approved",
                "priority": "high",
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat()
            },
            "message": "Test case retrieved successfully"
        }
    )


@router.put("/{test_case_id}", summary="Update test case")
async def update_test_case(test_case_id: str, test_case_data: UpdateTestCaseRequest):
    """
    Update an existing test case.
    
    Args:
        test_case_id: Unique identifier for the test case
        
    Returns:
        Updated test case information
    """
    # In real implementation, would fetch from database and update
    updated_test_case = {
        "id": test_case_id,
        "title": test_case_data.title or "Updated Test Case",
        "description": test_case_data.description or "Updated description",
        "steps": test_case_data.steps or ["Updated step 1", "Updated step 2"],
        "expected_result": test_case_data.expected_result or "Updated expected result",
        "user_story_id": "story-001",  # Would be preserved from existing record
        "project_id": "proj-001",      # Would be preserved from existing record
        "priority": test_case_data.priority or "medium",
        "status": test_case_data.status or "pending_review",
        "type": test_case_data.type or "manual",
        "tags": test_case_data.tags or [],
        "estimated_duration": test_case_data.estimated_duration,
        "created_by": "user-qa-001",
        "tenant_id": "tenant-001",
        "created_at": "2025-01-16T10:30:00Z",  # Would be preserved
        "updated_at": datetime.utcnow().isoformat()
    }
    
    return JSONResponse(
        status_code=200,
        content={
            "data": updated_test_case,
            "message": "Test case updated successfully"
        }
    )


@router.delete("/{test_case_id}", summary="Delete test case")
async def delete_test_case(test_case_id: str):
    """
    Delete a test case.
    
    Args:
        test_case_id: Unique identifier for the test case
        
    Returns:
        Deletion confirmation
    """
    # Placeholder implementation
    return JSONResponse(
        status_code=200,
        content={
            "message": f"Test case {test_case_id} deleted successfully"
        }
    )


@router.patch("/{test_case_id}/review", summary="Review test case")
async def review_test_case(test_case_id: str, review_data: ReviewTestCaseRequest):
    """
    Review a test case (approve or reject).
    
    Args:
        test_case_id: Unique identifier for the test case
        review_data: Review decision and comments
        
    Returns:
        Review confirmation
    """
    # In real implementation, would update database record
    reviewed_test_case = {
        "id": test_case_id,
        "title": "Sample Test Case",
        "description": "Sample test case description",
        "steps": ["Step 1", "Step 2", "Step 3"],
        "expected_result": "Expected outcome",
        "user_story_id": "story-001",
        "project_id": "proj-001",
        "priority": "high",
        "status": review_data.status,
        "type": "manual",
        "tags": [],
        "reviewed_by": "user-pm-001",  # Would come from auth context
        "reviewed_at": datetime.utcnow().isoformat(),
        "review_comments": review_data.review_comments,
        "created_by": "user-qa-001",
        "tenant_id": "tenant-001",
        "created_at": "2025-01-16T10:30:00Z",
        "updated_at": datetime.utcnow().isoformat()
    }
    
    action = "approved" if review_data.status == "approved" else "rejected"
    
    return JSONResponse(
        status_code=200,
        content={
            "data": reviewed_test_case,
            "message": f"Test case {action} successfully"
        }
    )


@router.post("/{test_case_id}/approve", summary="Approve test case")
async def approve_test_case(test_case_id: str):
    """
    Approve a test case for execution.
    
    Args:
        test_case_id: Unique identifier for the test case
        
    Returns:
        Approval confirmation
    """
    # Use the review endpoint internally
    review_data = ReviewTestCaseRequest(status="approved")
    return await review_test_case(test_case_id, review_data)


@router.post("/{test_case_id}/reject", summary="Reject test case")
async def reject_test_case(test_case_id: str):
    """
    Reject a test case and request revisions.
    
    Args:
        test_case_id: Unique identifier for the test case
        
    Returns:
        Rejection confirmation
    """
    # Use the review endpoint internally
    review_data = ReviewTestCaseRequest(status="rejected")
    return await review_test_case(test_case_id, review_data)
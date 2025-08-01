"""
Test case management API routes.

This module handles CRUD operations for test cases, including creation,
retrieval, updating, deletion, and approval workflows.
"""

from fastapi import APIRouter, HTTPException, Depends, Query, Request
from fastapi.responses import JSONResponse
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel
from ..services.test_case_service import TestCaseService
from ..middleware.auth_middleware import get_current_user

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
    request: Request,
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
    user = get_current_user(request)
    service = TestCaseService()
    
    result = await service.get_test_cases(
        tenant_id=user["tenant_id"],
        user_story_id=user_story_id,
        project_id=project_id,
        status=status,
        priority=priority,
        test_type=type,
        search=search,
        page=page,
        limit=limit
    )
    
    return JSONResponse(
        status_code=200,
        content={
            "data": result,
            "message": "Test cases retrieved successfully"
        }
    )


@router.post("/", summary="Create a new test case")
async def create_test_case(request: Request, test_case_data: CreateTestCaseRequest):
    """
    Create a new test case for a user story.
    
    Returns:
        Created test case information
    """
    user = get_current_user(request)
    service = TestCaseService()
    
    # Prepare test case data
    test_case_dict = {
        "title": test_case_data.title,
        "description": test_case_data.description,
        "steps": test_case_data.steps,
        "expected_result": test_case_data.expected_result,
        "user_story_id": test_case_data.user_story_id,
        "priority": test_case_data.priority,
        "type": test_case_data.type,
        "tags": test_case_data.tags or [],
        "estimated_duration": test_case_data.estimated_duration,
    }
    
    # TODO: Get project_id from user_story_id lookup
    test_case_dict["project_id"] = "proj-001"  # Placeholder
    
    new_test_case = await service.create_test_case(
        test_case_data=test_case_dict,
        tenant_id=user["tenant_id"],
        created_by=user["uid"]
    )
    
    return JSONResponse(
        status_code=201,
        content={
            "data": new_test_case,
            "message": "Test case created successfully"
        }
    )


@router.get("/{test_case_id}", summary="Get test case by ID")
async def get_test_case(request: Request, test_case_id: str):
    """
    Retrieve a specific test case by ID.
    
    Args:
        test_case_id: Unique identifier for the test case
        
    Returns:
        Test case details
    """
    user = get_current_user(request)
    service = TestCaseService()
    
    test_case = await service.get_test_case(test_case_id, user["tenant_id"])
    
    return JSONResponse(
        status_code=200,
        content={
            "data": test_case,
            "message": "Test case retrieved successfully"
        }
    )


@router.put("/{test_case_id}", summary="Update test case")
async def update_test_case(request: Request, test_case_id: str, test_case_data: UpdateTestCaseRequest):
    """
    Update an existing test case.
    
    Args:
        test_case_id: Unique identifier for the test case
        
    Returns:
        Updated test case information
    """
    user = get_current_user(request)
    service = TestCaseService()
    
    # Prepare updates (only include non-None values)
    updates = {}
    if test_case_data.title is not None:
        updates["title"] = test_case_data.title
    if test_case_data.description is not None:
        updates["description"] = test_case_data.description
    if test_case_data.steps is not None:
        updates["steps"] = test_case_data.steps
    if test_case_data.expected_result is not None:
        updates["expected_result"] = test_case_data.expected_result
    if test_case_data.priority is not None:
        updates["priority"] = test_case_data.priority
    if test_case_data.status is not None:
        updates["status"] = test_case_data.status
    if test_case_data.type is not None:
        updates["type"] = test_case_data.type
    if test_case_data.tags is not None:
        updates["tags"] = test_case_data.tags
    if test_case_data.estimated_duration is not None:
        updates["estimated_duration"] = test_case_data.estimated_duration
    
    updated_test_case = await service.update_test_case(
        test_case_id=test_case_id,
        updates=updates,
        tenant_id=user["tenant_id"],
        updated_by=user["uid"]
    )
    
    return JSONResponse(
        status_code=200,
        content={
            "data": updated_test_case,
            "message": "Test case updated successfully"
        }
    )


@router.delete("/{test_case_id}", summary="Delete test case")
async def delete_test_case(request: Request, test_case_id: str):
    """
    Delete a test case.
    
    Args:
        test_case_id: Unique identifier for the test case
        
    Returns:
        Deletion confirmation
    """
    user = get_current_user(request)
    service = TestCaseService()
    
    await service.delete_test_case(test_case_id, user["tenant_id"])
    
    return JSONResponse(
        status_code=200,
        content={
            "message": f"Test case {test_case_id} deleted successfully"
        }
    )


@router.patch("/{test_case_id}/review", summary="Review test case")
async def review_test_case(request: Request, test_case_id: str, review_data: ReviewTestCaseRequest):
    """
    Review a test case (approve or reject).
    
    Args:
        test_case_id: Unique identifier for the test case
        review_data: Review decision and comments
        
    Returns:
        Review confirmation
    """
    user = get_current_user(request)
    service = TestCaseService()
    
    reviewed_test_case = await service.update_test_case_status(
        test_case_id=test_case_id,
        new_status=review_data.status,
        tenant_id=user["tenant_id"],
        updated_by=user["uid"],
        review_comments=review_data.review_comments
    )
    
    action = "approved" if review_data.status == "approved" else "rejected"
    
    return JSONResponse(
        status_code=200,
        content={
            "data": reviewed_test_case,
            "message": f"Test case {action} successfully"
        }
    )


@router.post("/{test_case_id}/approve", summary="Approve test case")
async def approve_test_case(request: Request, test_case_id: str):
    """
    Approve a test case for execution.
    
    Args:
        test_case_id: Unique identifier for the test case
        
    Returns:
        Approval confirmation
    """
    # Use the review endpoint internally
    review_data = ReviewTestCaseRequest(status="approved")
    return await review_test_case(request, test_case_id, review_data)


@router.post("/{test_case_id}/reject", summary="Reject test case")
async def reject_test_case(request: Request, test_case_id: str):
    """
    Reject a test case and request revisions.
    
    Args:
        test_case_id: Unique identifier for the test case
        
    Returns:
        Rejection confirmation
    """
    # Use the review endpoint internally
    review_data = ReviewTestCaseRequest(status="rejected")
    return await review_test_case(request, test_case_id, review_data)


# Add bulk operations endpoint
@router.patch("/bulk", summary="Bulk update test cases")
async def bulk_update_test_cases(request: Request, bulk_data: dict):
    """
    Bulk update multiple test cases.
    
    Args:
        bulk_data: Contains testCaseIds and updates
        
    Returns:
        Bulk update confirmation
    """
    user = get_current_user(request)
    service = TestCaseService()
    
    test_case_ids = bulk_data.get("testCaseIds", [])
    updates = bulk_data.get("updates", {})
    
    updated_test_cases = await service.bulk_update_test_cases(
        test_case_ids=test_case_ids,
        updates=updates,
        tenant_id=user["tenant_id"],
        updated_by=user["uid"]
    )
    
    return JSONResponse(
        status_code=200,
        content={
            "data": updated_test_cases,
            "message": f"Successfully updated {len(updated_test_cases)} test cases"
        }
    )
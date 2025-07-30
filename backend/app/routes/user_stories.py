"""
User story management API routes.

This module handles CRUD operations for user stories within projects,
including creation, retrieval, updating, and deletion.
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import JSONResponse
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel

# Create router instance
router = APIRouter()

# Request/Response models
class CreateUserStoryRequest(BaseModel):
    title: str
    description: str
    project_id: str
    acceptance_criteria: List[str]
    priority: Optional[str] = "medium"
    status: Optional[str] = "draft"
    assigned_to: Optional[str] = None
    estimated_hours: Optional[int] = None

class UpdateUserStoryRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    acceptance_criteria: Optional[List[str]] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    assigned_to: Optional[str] = None
    estimated_hours: Optional[int] = None


@router.get("/", summary="List user stories")
async def list_user_stories(
    project_id: Optional[str] = Query(None, description="Filter by project ID"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    status: Optional[str] = Query(None, description="Filter by status"),
    priority: Optional[str] = Query(None, description="Filter by priority"),
    search: Optional[str] = Query(None, description="Search in title and description")
):
    """
    Retrieve user stories, optionally filtered by project.
    
    Args:
        project_id: Optional project ID to filter stories
        
    Returns:
        List of user stories
    """
    # Placeholder implementation with dummy data
    dummy_stories = [
        {
            "id": "story-001",
            "title": "User Authentication",
            "description": "As a user, I want to log in to the system so that I can access my personalized dashboard and manage my test cases.",
            "project_id": "proj-001",
            "acceptance_criteria": [
                "Given valid credentials, when I log in, then I should be redirected to my dashboard",
                "Given invalid credentials, when I log in, then I should see an error message",
                "Given I'm already logged in, when I visit the login page, then I should be redirected to dashboard"
            ],
            "status": "ready",
            "priority": "high",
            "story_points": 5,
            "created_at": "2025-01-15T10:00:00Z",
            "updated_at": "2025-01-20T14:30:00Z"
        },
        {
            "id": "story-002",
            "title": "Create Test Cases",
            "description": "As a QA engineer, I want to create test cases for user stories so that I can ensure comprehensive test coverage.",
            "project_id": "proj-001",
            "acceptance_criteria": [
                "Given a user story, when I create a test case, then it should be linked to that story",
                "Given test case details, when I save, then all required fields should be validated",
                "Given a created test case, when I view it, then all details should be displayed correctly"
            ],
            "status": "in_progress",
            "priority": "high",
            "story_points": 8,
            "created_at": "2025-01-16T09:15:00Z",
            "updated_at": "2025-01-22T11:45:00Z"
        },
        {
            "id": "story-003",
            "title": "AI Test Case Generation",
            "description": "As a project manager, I want to generate test cases automatically using AI so that I can reduce manual effort and improve coverage.",
            "project_id": "proj-001",
            "acceptance_criteria": [
                "Given a user story with acceptance criteria, when I request AI generation, then relevant test cases should be created",
                "Given generated test cases, when I review them, then they should be editable before approval",
                "Given AI generation fails, when I retry, then I should get a helpful error message"
            ],
            "status": "draft",
            "priority": "medium",
            "story_points": 13,
            "created_at": "2025-01-18T13:20:00Z",
            "updated_at": "2025-01-18T13:20:00Z"
        },
        {
            "id": "story-004",
            "title": "Test Case Approval Workflow",
            "description": "As a project manager, I want to approve or reject test cases so that only quality test cases are executed.",
            "project_id": "proj-001",
            "acceptance_criteria": [
                "Given pending test cases, when I review them, then I should be able to approve or reject",
                "Given I reject a test case, when I provide feedback, then the QA engineer should be notified",
                "Given approved test cases, when I view them, then they should be marked as ready for execution"
            ],
            "status": "ready",
            "priority": "medium",
            "story_points": 5,
            "created_at": "2025-01-17T16:30:00Z",
            "updated_at": "2025-01-21T09:15:00Z"
        },
        {
            "id": "story-005",
            "title": "Multi-tenant Project Management",
            "description": "As a tenant admin, I want to manage projects within my organization so that different teams can work independently.",
            "project_id": "proj-002",
            "acceptance_criteria": [
                "Given I'm a tenant admin, when I create a project, then it should be isolated to my tenant",
                "Given multiple projects, when I list them, then I should only see projects from my tenant",
                "Given project permissions, when I assign users, then they should only access assigned projects"
            ],
            "status": "ready",
            "priority": "high",
            "story_points": 8,
            "created_at": "2025-01-19T08:45:00Z",
            "updated_at": "2025-01-23T12:00:00Z"
        },
        {
            "id": "story-006",
            "title": "Test Execution Tracking",
            "description": "As a QA engineer, I want to track test execution results so that I can monitor testing progress and identify issues.",
            "project_id": "proj-001",
            "acceptance_criteria": [
                "Given executed test cases, when I view results, then I should see pass/fail status",
                "Given failed tests, when I investigate, then I should see detailed failure information",
                "Given test execution history, when I generate reports, then I should see trends over time"
            ],
            "status": "draft",
            "priority": "medium",
            "story_points": 8,
            "created_at": "2025-01-20T14:15:00Z",
            "updated_at": "2025-01-20T14:15:00Z"
        },
        {
            "id": "story-007",
            "title": "Role-Based Access Control",
            "description": "As a super admin, I want to manage user roles and permissions so that users can only access appropriate features.",
            "project_id": "proj-002",
            "acceptance_criteria": [
                "Given user roles, when I assign permissions, then users should only see authorized features",
                "Given role changes, when I update them, then access should be immediately updated",
                "Given unauthorized access attempts, when they occur, then they should be logged and blocked"
            ],
            "status": "in_progress",
            "priority": "high",
            "story_points": 13,
            "created_at": "2025-01-14T11:30:00Z",
            "updated_at": "2025-01-24T16:20:00Z"
        },
        {
            "id": "story-008",
            "title": "Test Case Templates",
            "description": "As a QA engineer, I want to create and use test case templates so that I can standardize test case creation.",
            "project_id": "proj-001",
            "acceptance_criteria": [
                "Given common test patterns, when I create templates, then they should be reusable",
                "Given a template, when I use it, then it should pre-populate test case fields",
                "Given template updates, when I modify them, then existing test cases should remain unchanged"
            ],
            "status": "draft",
            "priority": "low",
            "story_points": 5,
            "created_at": "2025-01-21T10:00:00Z",
            "updated_at": "2025-01-21T10:00:00Z"
        }
    ]
    
    # Apply filters
    filtered_stories = dummy_stories
    
    if project_id:
        filtered_stories = [story for story in filtered_stories if story["project_id"] == project_id]
    
    if status:
        filtered_stories = [story for story in filtered_stories if story["status"] == status]
    
    if priority:
        filtered_stories = [story for story in filtered_stories if story["priority"] == priority]
    
    if search:
        search_lower = search.lower()
        filtered_stories = [
            story for story in filtered_stories 
            if search_lower in story["title"].lower() or 
               search_lower in story["description"].lower()
        ]
    
    # Apply pagination
    total = len(filtered_stories)
    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    paginated_stories = filtered_stories[start_idx:end_idx]
    
    return JSONResponse(
        status_code=200,
        content={
            "data": {
                "userStories": paginated_stories,
                "total": total,
                "page": page,
                "limit": limit
            },
            "message": "User stories retrieved successfully"
        }
    )


@router.post("/", summary="Create a new user story")
async def create_user_story(story_data: CreateUserStoryRequest):
    """
    Create a new user story within a project.
    
    Returns:
        Created user story information
    """
    # Generate a unique ID (in real implementation, this would come from database)
    import uuid
    story_id = f"story-{str(uuid.uuid4())[:8]}"
    
    # Create user story object
    new_story = {
        "id": story_id,
        "title": story_data.title,
        "description": story_data.description,
        "project_id": story_data.project_id,
        "acceptance_criteria": story_data.acceptance_criteria,
        "status": story_data.status,
        "priority": story_data.priority,
        "assigned_to": story_data.assigned_to,
        "estimated_hours": story_data.estimated_hours,
        "story_points": 3,  # Default value
        "tenant_id": "tenant-001",  # Would come from auth context
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }
    
    return JSONResponse(
        status_code=201,
        content={
            "data": new_story,
            "message": "User story created successfully"
        }
    )


@router.get("/{story_id}", summary="Get user story by ID")
async def get_user_story(story_id: str):
    """
    Retrieve a specific user story by ID.
    
    Args:
        story_id: Unique identifier for the user story
        
    Returns:
        User story details
    """
    # Dummy stories lookup
    dummy_stories = {
        "story-001": {
            "id": "story-001",
            "title": "User Authentication",
            "description": "As a user, I want to log in to the system so that I can access my personalized dashboard and manage my test cases.",
            "project_id": "proj-001",
            "acceptance_criteria": [
                "Given valid credentials, when I log in, then I should be redirected to my dashboard",
                "Given invalid credentials, when I log in, then I should see an error message",
                "Given I'm already logged in, when I visit the login page, then I should be redirected to dashboard"
            ],
            "status": "ready",
            "priority": "high",
            "story_points": 5,
            "created_at": "2025-01-15T10:00:00Z",
            "updated_at": "2025-01-20T14:30:00Z"
        },
        "story-002": {
            "id": "story-002",
            "title": "Create Test Cases",
            "description": "As a QA engineer, I want to create test cases for user stories so that I can ensure comprehensive test coverage.",
            "project_id": "proj-001",
            "acceptance_criteria": [
                "Given a user story, when I create a test case, then it should be linked to that story",
                "Given test case details, when I save, then all required fields should be validated",
                "Given a created test case, when I view it, then all details should be displayed correctly"
            ],
            "status": "in_progress",
            "priority": "high",
            "story_points": 8,
            "created_at": "2025-01-16T09:15:00Z",
            "updated_at": "2025-01-22T11:45:00Z"
        },
        "story-003": {
            "id": "story-003",
            "title": "AI Test Case Generation",
            "description": "As a project manager, I want to generate test cases automatically using AI so that I can reduce manual effort and improve coverage.",
            "project_id": "proj-001",
            "acceptance_criteria": [
                "Given a user story with acceptance criteria, when I request AI generation, then relevant test cases should be created",
                "Given generated test cases, when I review them, then they should be editable before approval",
                "Given AI generation fails, when I retry, then I should get a helpful error message"
            ],
            "status": "draft",
            "priority": "medium",
            "story_points": 13,
            "created_at": "2025-01-18T13:20:00Z",
            "updated_at": "2025-01-18T13:20:00Z"
        }
    }
    
    # Return specific story if it exists, otherwise return a generic one
    if story_id in dummy_stories:
        story_data = dummy_stories[story_id]
    else:
        story_data = {
            "id": story_id,
            "title": "Sample User Story",
            "description": "As a user, I want to perform an action so that I can achieve a goal",
            "project_id": "sample-project-id",
            "acceptance_criteria": [
                "Given a precondition, when an action occurs, then a result happens",
                "Given another condition, when a different action occurs, then another result happens"
            ],
            "status": "ready",
            "priority": "medium",
            "story_points": 3,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
    
    return JSONResponse(
        status_code=200,
        content={
            "data": story_data,
            "message": "User story retrieved successfully"
        }
    )


@router.put("/{story_id}", summary="Update user story")
async def update_user_story(story_id: str, story_data: UpdateUserStoryRequest):
    """
    Update an existing user story.
    
    Args:
        story_id: Unique identifier for the user story
        
    Returns:
        Updated user story information
    """
    # In real implementation, would fetch from database and update
    updated_story = {
        "id": story_id,
        "title": story_data.title or "Updated User Story",
        "description": story_data.description or "Updated story description",
        "project_id": "proj-001",  # Would be preserved from existing record
        "acceptance_criteria": story_data.acceptance_criteria or ["Updated acceptance criteria"],
        "status": story_data.status or "ready",
        "priority": story_data.priority or "medium",
        "assigned_to": story_data.assigned_to,
        "estimated_hours": story_data.estimated_hours,
        "story_points": 3,
        "tenant_id": "tenant-001",
        "created_at": "2025-01-15T10:00:00Z",  # Would be preserved
        "updated_at": datetime.utcnow().isoformat()
    }
    
    return JSONResponse(
        status_code=200,
        content={
            "data": updated_story,
            "message": "User story updated successfully"
        }
    )


@router.delete("/{story_id}", summary="Delete user story")
async def delete_user_story(story_id: str):
    """
    Delete a user story and all associated test cases.
    
    Args:
        story_id: Unique identifier for the user story
        
    Returns:
        Deletion confirmation
    """
    # Placeholder implementation
    return JSONResponse(
        status_code=200,
        content={
            "message": f"User story {story_id} deleted successfully"
        }
    )


@router.get("/{story_id}/test-cases", summary="Get test cases for user story")
async def get_story_test_cases(story_id: str):
    """
    Retrieve all test cases associated with a user story.
    
    Args:
        story_id: Unique identifier for the user story
        
    Returns:
        List of test cases for the story
    """
    # Dummy test cases for specific stories
    story_test_cases = {
        "story-001": [
            {
                "id": "tc-001",
                "title": "Valid Login Test",
                "description": "Test successful login with valid credentials",
                "status": "approved",
                "priority": "high",
                "type": "functional"
            },
            {
                "id": "tc-002",
                "title": "Invalid Login Test",
                "description": "Test login failure with invalid credentials",
                "status": "approved",
                "priority": "high",
                "type": "negative"
            }
        ],
        "story-002": [
            {
                "id": "tc-003",
                "title": "Create Test Case with Valid Data",
                "description": "Test creating a test case with all required fields",
                "status": "pending_review",
                "priority": "medium",
                "type": "functional"
            }
        ],
        "story-003": [
            {
                "id": "tc-004",
                "title": "AI Test Case Generation Happy Path",
                "description": "Test successful AI generation of test cases from user story",
                "status": "draft",
                "priority": "medium",
                "type": "functional"
            }
        ]
    }
    
    test_cases = story_test_cases.get(story_id, [])
    
    return JSONResponse(
        status_code=200,
        content={
            "data": test_cases,
            "message": "Test cases retrieved successfully",
            "story_id": story_id,
            "total": len(test_cases)
        }
    )
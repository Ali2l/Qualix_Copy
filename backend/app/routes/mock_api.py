"""Mock API routes for testing without Firestore."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/mock", tags=["mock"])


@router.get("/projects")
async def get_mock_projects():
    """Get mock projects."""
    return {
        "data": [
            {
                "id": "proj-1",
                "name": "E-commerce Platform",
                "description": "Online shopping platform",
                "status": "active",
                "priority": "high",
                "team_size": 8,
                "created_at": "2024-01-15T10:30:00Z"
            },
            {
                "id": "proj-2", 
                "name": "Mobile Banking App",
                "description": "Banking mobile application",
                "status": "active",
                "priority": "medium",
                "team_size": 12,
                "created_at": "2024-01-10T14:20:00Z"
            },
            {
                "id": "proj-3",
                "name": "CRM System", 
                "description": "Customer relationship management",
                "status": "archived",
                "priority": "low",
                "team_size": 6,
                "created_at": "2024-01-05T09:15:00Z"
            }
        ],
        "total": 3
    }


@router.get("/user-stories")
async def get_mock_user_stories():
    """Get mock user stories."""
    return {
        "data": [
            {
                "id": "US-001",
                "title": "User Login Functionality",
                "summary": "Secure user login",
                "description": "As a user, I want to login securely",
                "status": "in_progress",
                "priority": "high",
                "sprint": "Sprint 1",
                "release": "v1.0",
                "project_id": "proj-1",
                "cleaned": True,
                "created_at": "2024-01-15T10:30:00Z"
            },
            {
                "id": "US-002",
                "title": "Password Reset",
                "summary": "Password reset functionality", 
                "description": "As a user, I want to reset my password",
                "status": "done",
                "priority": "medium",
                "sprint": "Sprint 1",
                "release": "v1.0",
                "project_id": "proj-1",
                "cleaned": False,
                "created_at": "2024-01-14T14:20:00Z"
            }
        ],
        "total": 2
    }


@router.get("/dashboard/stats")
async def get_mock_dashboard_stats():
    """Get mock dashboard statistics."""
    return {
        "totalProjects": 18,
        "rawUserStories": 316,
        "cleanedUserStories": 156,
        "generatedTestCases": 4664,
        "validTestCases": 2800,
        "invalidTestCases": 1864,
        "sprintMappings": 108,
        "approvalRate": 73.5
    }


@router.get("/requests")
async def get_mock_requests():
    """Get mock requests."""
    return {
        "data": [
            {
                "id": "req-1",
                "name": "John Doe",
                "email": "john.doe@company.com",
                "requested_role": "qa_engineer",
                "reason": "Need access to create test cases",
                "status": "pending",
                "created_at": "2024-01-15T10:30:00Z"
            },
            {
                "id": "req-2",
                "name": "Jane Smith", 
                "email": "jane.smith@company.com",
                "requested_role": "project_manager",
                "reason": "Promoted to project manager role",
                "status": "approved",
                "created_at": "2024-01-14T14:20:00Z"
            }
        ],
        "total": 2
    }
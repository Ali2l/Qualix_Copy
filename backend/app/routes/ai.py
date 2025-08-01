"""
AI services API routes.

This module handles AI-powered test case generation and other AI-related
functionality for the Qualix platform.
"""

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel
from ..services.ai_service import AIService, TestCaseGenerationRequest
from ..services.user_story_service import UserStoryService
from ..services.test_case_service import TestCaseService
from ..middleware.auth_middleware import get_current_user

# Create router instance
router = APIRouter()

# Request/Response models
class GenerateTestCasesRequest(BaseModel):
    user_story_id: str
    count: Optional[int] = 3
    type: Optional[str] = "manual"
    priority: Optional[str] = "medium"


class GeneratedTestCaseResponse(BaseModel):
    id: str
    title: str
    description: str
    steps: List[str]
    expected_result: str
    user_story_id: str
    project_id: str
    priority: str
    status: str
    type: str
    tags: List[str]
    tenant_id: str
    created_by: str
    created_at: str
    updated_at: str


class GenerateTestCasesResponse(BaseModel):
    data: List[GeneratedTestCaseResponse]
    message: str
    user_story: Dict[str, Any]
    generated_count: int


@router.post("/generate-testcases", summary="Generate test cases from user story")
async def generate_test_cases(
    request_data: GenerateTestCasesRequest,
    request: Request
):
    """
    Generate test cases using AI based on a user story and acceptance criteria.
    
    Args:
        request_data: Test case generation request
        request: FastAPI request object for auth
    
    Returns:
        Generated test cases stored in Firestore
    """
    try:
        # Get current user for tenant isolation
        user = get_current_user(request)
        tenant_id = user["tenant_id"]
        user_id = user["uid"]
        
        # Initialize services
        user_story_service = UserStoryService()
        ai_service = AIService()
        test_case_service = TestCaseService()
        
        # Fetch the user story from Firestore
        user_story = await user_story_service.get_user_story(
            request_data.user_story_id, 
            tenant_id
        )
        
        if not user_story:
            raise HTTPException(
                status_code=404,
                detail="User story not found"
            )
        
        # Prepare AI generation request with fallback acceptance criteria
        acceptance_criteria = user_story.get("acceptance_criteria", [])
        if not acceptance_criteria:
            # Generate default acceptance criteria based on user story
            acceptance_criteria = [
                f"User should be able to {user_story.get('title', 'complete the task').lower()}",
                "System should provide appropriate feedback to the user",
                "All inputs should be validated properly",
                "The feature should work across different browsers and devices"
            ]
        
        ai_request = TestCaseGenerationRequest(
            user_story_title=user_story.get("title", ""),
            user_story_description=user_story.get("description", ""),
            acceptance_criteria=acceptance_criteria,
            project_context=f"Project: {user_story.get('project_id', 'Unknown')}"
        )
        
        # Generate test cases using AI (mock for now)
        generated_test_cases = await ai_service.generate_test_cases(ai_request)
        
        # Validate generated test cases
        validated_test_cases = await ai_service.validate_generated_test_cases(generated_test_cases)
        
        # Store each test case in Firestore
        stored_test_cases = []
        
        for i, test_case in enumerate(validated_test_cases[:request_data.count]):
            # Prepare test case data for storage
            test_case_data = {
                "title": test_case.title,
                "description": test_case.description,
                "steps": test_case.steps,
                "expected_result": test_case.expected_result,
                "user_story_id": request_data.user_story_id,
                "project_id": user_story.get("project_id", ""),
                "priority": test_case.priority,
                "status": "not_validated",  # As requested
                "type": request_data.type,
                "tags": ["ai-generated"],
                "tenant_id": tenant_id,
                "created_by": user_id,
                "is_edited": False
            }
            
            # Store in Firestore
            stored_test_case = await test_case_service.create_test_case(
                test_case_data=test_case_data,
                tenant_id=tenant_id,
                created_by=user_id
            )
            
            stored_test_cases.append(stored_test_case)
        
        return JSONResponse(
            status_code=200,
            content={
                "data": stored_test_cases,
                "message": f"Successfully generated and stored {len(stored_test_cases)} test cases",
                "user_story": {
                    "id": user_story.get("id"),
                    "title": user_story.get("title"),
                    "description": user_story.get("description")
                },
                "generated_count": len(stored_test_cases)
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate test cases: {str(e)}"
        )


@router.post("/analyze-coverage", summary="Analyze test coverage")
async def analyze_test_coverage():
    """
    Analyze test coverage for a user story or project using AI.
    
    Returns:
        Coverage analysis results
    """
    # Placeholder implementation
    return JSONResponse(
        status_code=200,
        content={
            "data": {
                "coverage_analysis": {
                    "overall_coverage": 75.5,
                    "functional_coverage": 80.0,
                    "edge_case_coverage": 60.0,
                    "negative_test_coverage": 70.0
                },
                "recommendations": [
                    "Add more edge case testing for input validation",
                    "Include negative test scenarios for error handling",
                    "Consider performance testing for large datasets"
                ],
                "missing_scenarios": [
                    "Invalid input handling",
                    "Network timeout scenarios",
                    "Concurrent user access"
                ],
                "analysis_metadata": {
                    "analyzed_at": datetime.utcnow().isoformat(),
                    "model_used": "coverage-analyzer",
                    "confidence": 0.78
                }
            },
            "message": "Coverage analysis completed successfully"
        }
    )


@router.post("/improve-testcase", summary="Improve existing test case")
async def improve_test_case():
    """
    Use AI to improve an existing test case with better steps and coverage.
    
    Returns:
        Improved test case suggestions
    """
    # Placeholder implementation
    return JSONResponse(
        status_code=200,
        content={
            "data": {
                "original_test_case_id": "placeholder-id",
                "improvements": {
                    "enhanced_steps": [
                        "Enhanced Step 1: More detailed action",
                        "Enhanced Step 2: Better verification method",
                        "Enhanced Step 3: Comprehensive validation"
                    ],
                    "additional_validations": [
                        "Verify error messages are user-friendly",
                        "Check accessibility compliance",
                        "Validate responsive design"
                    ],
                    "suggested_edge_cases": [
                        "Test with maximum input length",
                        "Test with special characters",
                        "Test with empty inputs"
                    ]
                },
                "improvement_score": 8.5,
                "improvement_metadata": {
                    "improved_at": datetime.utcnow().isoformat(),
                    "model_used": "test-improver",
                    "areas_improved": ["clarity", "coverage", "edge_cases"]
                }
            },
            "message": "Test case improvements generated successfully"
        }
    )


@router.get("/models", summary="List available AI models")
async def list_ai_models():
    """
    Get information about available AI models and their capabilities.
    
    Returns:
        List of available AI models
    """
    # Placeholder implementation
    return JSONResponse(
        status_code=200,
        content={
            "data": {
                "available_models": [
                    {
                        "id": "local-llm",
                        "name": "Local LLM",
                        "description": "Local language model for test generation",
                        "capabilities": ["test_generation", "coverage_analysis"],
                        "status": "available",
                        "version": "1.0.0"
                    },
                    {
                        "id": "test-improver",
                        "name": "Test Case Improver",
                        "description": "Specialized model for improving existing test cases",
                        "capabilities": ["test_improvement", "quality_analysis"],
                        "status": "available",
                        "version": "1.2.0"
                    }
                ],
                "default_model": "local-llm"
            },
            "message": "AI models retrieved successfully"
        }
    )


@router.get("/health", summary="Check AI service health")
async def ai_service_health():
    """
    Check the health and availability of AI services.
    
    Returns:
        AI service health status
    """
    # Placeholder implementation
    return JSONResponse(
        status_code=200,
        content={
            "data": {
                "service_status": "healthy",
                "models_available": 2,
                "last_generation": datetime.utcnow().isoformat(),
                "average_response_time": "2.3s",
                "success_rate": 98.5
            },
            "message": "AI service is healthy"
        }
    )
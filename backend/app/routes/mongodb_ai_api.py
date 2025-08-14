"""
AI services API routes (MongoDB tenant-aware).

This module handles AI-powered test case generation via Ollama and other AI-related
functionality for the Qualix platform.
"""

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel
from ..services.mongodb_ai_service import MongoDBLLMService
from ..middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/api/v1/ai", tags=["ai"])

class GenerateTestCasesRequest(BaseModel):
    user_story_id: Optional[str] = None
    story: Optional[Dict[str, Any]] = None
    project_id: Optional[str] = None
    count: Optional[int] = 3
    type: Optional[str] = "manual"
    priority: Optional[str] = None
    tags: Optional[List[str]] = None

@router.post("/generate-testcases")
async def generate_test_cases(
    request: Request,
    generate_request: GenerateTestCasesRequest
):
    """Generate test cases for a user story using AI (Ollama)."""
    try:
        user = get_current_user(request)
        service = MongoDBLLMService()
        user_id = user.get("uid", user.get("user_id", "unknown"))

        test_cases = await service.generate_test_cases(
            request=request,
            user_story_id=generate_request.user_story_id,
            created_by=user_id,
            project_id=generate_request.project_id,
            count=generate_request.count or 3,
            priority=generate_request.priority,
            test_type=generate_request.type,
            tags=generate_request.tags,
            story=generate_request.story,
        )

        return {
            "success": True,
            "generated_count": len(test_cases),
            "test_cases": test_cases,
        }
    except HTTPException:
        # Propagate HTTP-level errors (404 story not found, 503 LLM down, etc.)
        raise
    except Exception as e:
        # Unexpected errors -> 500
        raise HTTPException(status_code=500, detail=f"Failed to generate test cases: {str(e)}")
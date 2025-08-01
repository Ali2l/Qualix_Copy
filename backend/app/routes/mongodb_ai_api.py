"""AI API routes using MongoDB."""

from fastapi import APIRouter, Request
from pydantic import BaseModel
from ..services.mongodb_ai_service import MongoDBLLMService
from ..middleware.auth_middleware import get_current_user

router = APIRouter(prefix="/api/v1/ai", tags=["ai"])

class GenerateTestCasesRequest(BaseModel):
    user_story_id: str
    project_id: str = None

@router.post("/generate-testcases")
async def generate_test_cases(
    request: Request,
    generate_request: GenerateTestCasesRequest
):
    """Generate test cases for a user story using AI."""
    try:
        user = get_current_user(request)
        service = MongoDBLLMService()
        
        # Get tenant_id with fallback
        tenant_id = user.get("tenant_id", "default_tenant")
        user_id = user.get("uid", user.get("user_id", "unknown"))
        
        test_cases = await service.generate_test_cases(
            user_story_id=generate_request.user_story_id,
            tenant_id=tenant_id,
            created_by=user_id,
            project_id=generate_request.project_id
        )
        
        return {
            "success": True,
            "generated_count": len(test_cases),
            "test_cases": test_cases
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "generated_count": 0,
            "test_cases": []
        }
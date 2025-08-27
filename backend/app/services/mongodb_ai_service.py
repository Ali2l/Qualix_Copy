"""AI service for test case generation using MongoDB."""

from typing import Dict, Any, List, Optional
from fastapi import HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from .mongodb_test_case_service import MongoDBTestCaseService
# Mock LLM service classes for now
class LLMServiceUnavailable(Exception):
    pass

class LLMServiceError(Exception):
    pass

class LLMService:
    async def generate_test_cases_from_story(self, story, count=3, priority=None, test_type="manual"):
        # Mock implementation - returns sample test cases
        return [
            {
                "title": f"Test case {i+1} for {story.get('title', 'story')}",
                "description": f"Mock test case {i+1} description",
                "steps": [f"Step 1 for test {i+1}", f"Step 2 for test {i+1}"],
                "expected": f"Expected result for test case {i+1}",
                "priority": priority or "medium",
                "type": test_type
            }
            for i in range(count)
        ]
from ..db.tenant_router import tenant_router
import logging
import uuid

logger = logging.getLogger(__name__)

class MongoDBLLMService:
    """Service for AI-powered test case generation using MongoDB."""
    
    def __init__(self):
        """Initialize the AI service."""
        self._db: Optional[AsyncIOMotorDatabase] = None
        self.test_case_service = MongoDBTestCaseService()
    
    async def _get_db_from_request(self, request: Request) -> AsyncIOMotorDatabase:
        """Get tenant database instance from request."""
        return await tenant_router.get_tenant_db_from_request(request)
    
    async def generate_test_cases(
        self,
        request: Request,
        user_story_id: Optional[str],
        created_by: str,
        project_id: Optional[str] = None,
        count: int = 3,
        priority: Optional[str] = None,
        test_type: Optional[str] = None,
        tags: Optional[List[str]] = None,
        story: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Generate test cases for a user story using LLM (Ollama).
        
        Args:
            user_story_id: User story ID to generate test cases for (optional if 'story' provided)
            created_by: User ID who requested generation
            project_id: Optional project ID
            count: Number of test cases to generate (default 3)
            priority: Optional priority override for generated test cases
            test_type: Optional type override (e.g., "manual", "functional")
            tags: Optional list of tags to apply to generated test cases
            story: Optional full story dict. If provided, will be used instead of fetching by ID.
            
        Returns:
            List of generated test case data
        """
        try:
            db = await self._get_db_from_request(request)

            # Resolve story either from argument or by fetching via ID
            user_story: Optional[Dict[str, Any]] = story
            if user_story is None:
                if not user_story_id:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Either 'user_story_id' or 'story' must be provided",
                    )
                user_story = await db.raw_all_issues.find_one({"_id": user_story_id})

            if not user_story:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User story not found",
                )

            # Normalize identifiers
            resolved_story_id = user_story_id or user_story.get("_id") or user_story.get("id")
            resolved_project_id = project_id or user_story.get("project_id")

            # Call Ollama through LLMService
            llm = LLMService()
            try:
                llm_cases = await llm.generate_test_cases_from_story(
                    story=user_story,
                    count=count,
                    priority=priority,
                    test_type=test_type or "manual",
                )
            except LLMServiceUnavailable as e:
                # Translate to HTTP 503 to indicate dependency outage
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail=str(e),
                ) from e
            except LLMServiceError as e:
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail=str(e),
                ) from e

            # Build documents to insert with required metadata
            docs_to_create: List[Dict[str, Any]] = []
            for c in llm_cases:
                doc = {
                    # content
                    "title": c.get("title") or "AI Generated Test",
                    "steps": c.get("steps") or [],
                    "expected_result": c.get("expected_result") or c.get("expected") or "",
                    # associations
                    "user_story_id": resolved_story_id,
                    "project_id": resolved_project_id,
                    # metadata
                    "status": "not_validated",
                    "approved": False,
                    "priority": c.get("priority") or priority or user_story.get("priority", "medium"),
                    "type": c.get("type") or test_type or "manual",
                    "tags": (tags or ["ai-generated"]),
                    # story context
                    "sprint": user_story.get("sprint"),
                    "release": user_story.get("release"),
                }
                docs_to_create.append(doc)

            # Save generated test cases to MongoDB
            created_test_cases: List[Dict[str, Any]] = []
            for test_case_data in docs_to_create:
                created_test_case = await self.test_case_service.create_test_case(
                    request=request,
                    test_case_data=test_case_data,
                    created_by=created_by,
                )
                created_test_cases.append(created_test_case)

            logger.info(
                f"Generated {len(created_test_cases)} test cases for user story {resolved_story_id} via LLM"
            )

            return created_test_cases
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to generate test cases: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to generate test cases: {str(e)}"
            )
    
    def _mock_generate_test_cases(
        self, 
        user_story: Dict[str, Any], 
        user_story_id: str, 
        project_id: str,
        count: int,
        priority: Optional[str],
        test_type: Optional[str],
        tags: Optional[List[str]]
    ) -> List[Dict[str, Any]]:
        """
        Mock AI test case generation.
        In a real implementation, this would call an LLM API.
        """
        story_title = user_story.get("title", "User Story")
        story_description = user_story.get("description", "")
        
        # Generate mock test cases based on templates
        test_cases = []
        
        test_case_templates = [
            {
                "title": f"Verify {story_title} - Happy Path",
                "steps": [
                    "Navigate to the relevant page",
                    "Perform the main action described in the user story",
                    "Verify the expected outcome"
                ],
                "expected_result": f"The system should successfully complete the action described in: {story_title}",
                "status": "valid",
                "approved": False
            },
            {
                "title": f"Verify {story_title} - Error Handling",
                "steps": [
                    "Navigate to the relevant page",
                    "Attempt the action with invalid input",
                    "Verify appropriate error handling"
                ],
                "expected_result": "The system should display appropriate error messages and handle invalid input gracefully",
                "status": "valid",
                "approved": False
            },
            {
                "title": f"Verify {story_title} - Edge Cases",
                "steps": [
                    "Navigate to the relevant page",
                    "Test with boundary values or edge cases",
                    "Verify system behavior"
                ],
                "expected_result": "The system should handle edge cases appropriately",
                "status": "valid",
                "approved": False
            }
        ]
        
        max_count = max(0, min(count, len(test_case_templates)))
        for i, template in enumerate(test_case_templates[:max_count]):
            test_case = {
                "_id": f"TC-{str(uuid.uuid4())[:8].upper()}",
                "user_story_id": user_story_id,
                "project_id": project_id,
                "title": template["title"],
                "steps": template["steps"],
                "expected_result": template["expected_result"],
                "status": "not_validated",
                "approved": template["approved"],
                "priority": priority or user_story.get("priority", "medium"),
                "type": test_type or "functional",
                "tags": tags or ["ai-generated"],
            }
            test_cases.append(test_case)
        
        return test_cases
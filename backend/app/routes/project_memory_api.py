"""
API routes for AI memory and project context management.
"""
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Depends, Request, status
from motor.motor_asyncio import AsyncIOMotorDatabase
import logging

from app.db.tenant_router import get_tenant_db_from_request, get_master_db
from app.middleware.auth_middleware import require_role
from app.services.project_memory_service import ProjectMemoryService
from app.models.project_memory import ProjectMemory, ProjectSummary, GlobalPattern

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/memory", tags=["AI Memory"])


async def get_memory_service(
    request: Request,
    tenant_db: AsyncIOMotorDatabase = Depends(get_tenant_db_from_request),
    master_db: AsyncIOMotorDatabase = Depends(get_master_db)
) -> ProjectMemoryService:
    """Get project memory service with database connections."""
    return ProjectMemoryService(tenant_db, master_db)


# Project Memory Endpoints
@router.get("/projects/{project_id}")
@require_role(["project_manager", "tenant_admin", "super_admin"])
async def get_project_memory(
    project_id: str,
    request: Request,
    memory_service: ProjectMemoryService = Depends(get_memory_service)
):
    """Get project memory for a specific project."""
    try:
        tenant_id = request.state.tenant_info["tenant_id"]
        
        memory = await memory_service.get_project_memory(project_id, tenant_id)
        if not memory:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project memory not found"
            )
        
        return {
            "status": "success",
            "data": memory.model_dump(by_alias=True)
        }
        
    except Exception as e:
        logger.error(f"Error getting project memory: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get project memory: {str(e)}"
        )


@router.put("/projects/{project_id}")
@require_role(["project_manager", "tenant_admin", "super_admin"])
async def update_project_memory(
    project_id: str,
    updates: Dict[str, Any],
    request: Request,
    memory_service: ProjectMemoryService = Depends(get_memory_service)
):
    """Update project memory with new information."""
    try:
        tenant_id = request.state.tenant_info["tenant_id"]
        user_id = request.state.user["uid"]
        
        success = await memory_service.update_project_memory(
            project_id, tenant_id, updates, user_id
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to update project memory"
            )
        
        return {
            "status": "success",
            "message": "Project memory updated successfully"
        }
        
    except Exception as e:
        logger.error(f"Error updating project memory: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update project memory: {str(e)}"
        )


# Story Context Endpoints
@router.get("/stories/{story_id}/context")
@require_role(["qa_engineer", "project_manager", "tenant_admin", "super_admin"])
async def get_story_context(
    story_id: str,
    project_id: str,
    request: Request,
    memory_service: ProjectMemoryService = Depends(get_memory_service)
):
    """Get context for a specific user story."""
    try:
        tenant_id = request.state.tenant_info["tenant_id"]
        
        context = await memory_service.get_story_context(story_id, project_id, tenant_id)
        if not context:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Story context not found"
            )
        
        return {
            "status": "success", 
            "data": context.dict(by_alias=True)
        }
        
    except Exception as e:
        logger.error(f"Error getting story context: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get story context: {str(e)}"
        )


@router.get("/stories/{story_id}/generation-context")
@require_role(["qa_engineer", "project_manager", "tenant_admin", "super_admin"])
async def get_generation_context(
    story_id: str,
    project_id: str,
    request: Request,
    max_tokens: int = 2000,
    memory_service: ProjectMemoryService = Depends(get_memory_service)
):
    """Get ranked context for AI test case generation."""
    try:
        tenant_id = request.state.tenant_info["tenant_id"]
        
        context = await memory_service.get_context_for_generation(
            story_id, project_id, tenant_id, max_tokens
        )
        
        return {
            "status": "success",
            "data": context,
            "confidence_score": context.get("confidence_score", 0.0)
        }
        
    except Exception as e:
        logger.error(f"Error getting generation context: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get generation context: {str(e)}"
        )


# Feedback Processing
@router.post("/feedback")
@require_role(["qa_engineer", "project_manager", "tenant_admin", "super_admin"])
async def process_feedback(
    feedback_data: Dict[str, Any],
    request: Request,
    memory_service: ProjectMemoryService = Depends(get_memory_service)
):
    """Process user feedback on generated test cases."""
    try:
        tenant_id = request.state.tenant_info["tenant_id"]
        user_id = request.state.user["uid"]
        
        required_fields = ["story_id", "project_id", "test_case_id", "feedback", "feedback_score"]
        for field in required_fields:
            if field not in feedback_data:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Missing required field: {field}"
                )
        
        success = await memory_service.process_feedback(
            story_id=feedback_data["story_id"],
            project_id=feedback_data["project_id"],
            tenant_id=tenant_id,
            test_case_id=feedback_data["test_case_id"],
            feedback=feedback_data["feedback"],
            feedback_score=float(feedback_data["feedback_score"]),
            user_id=user_id
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to process feedback"
            )
        
        return {
            "status": "success",
            "message": "Feedback processed successfully"
        }
        
    except Exception as e:
        logger.error(f"Error processing feedback: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process feedback: {str(e)}"
        )


# Project Summaries
@router.get("/projects/{project_id}/summary")
@require_role(["viewer", "qa_engineer", "project_manager", "tenant_admin", "super_admin"])
async def get_project_summary(
    project_id: str,
    request: Request,
    memory_service: ProjectMemoryService = Depends(get_memory_service)
):
    """Get project summary with role-based view filtering."""
    tenant_id = request.state.tenant_info["tenant_id"]
    user_role = request.state.user.get("role", "viewer")
    
    summary = await memory_service.get_project_summary(project_id, tenant_id)
    if not summary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project summary not found"
        )
    
    try:
        
        # Role-based filtering
        # Convert model to dict and ensure all ObjectIds are strings
        summary_data = summary.model_dump(by_alias=True)
        
        # Convert any remaining ObjectIds to strings for JSON serialization
        def convert_objectids_recursive(obj):
            from bson import ObjectId
            if isinstance(obj, dict):
                return {k: convert_objectids_recursive(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_objectids_recursive(item) for item in obj]
            elif isinstance(obj, ObjectId):
                return str(obj)
            else:
                return obj
        
        summary_data = convert_objectids_recursive(summary_data)
        
        # Viewers see only approved summaries with limited detail
        if user_role == "viewer":
            if summary.status != "approved":
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied to draft summaries"
                )
            # Remove sensitive fields for viewers
            filtered_data = {
                "title": summary_data["title"],
                "overview": summary_data["overview"], 
                "key_features": summary_data["key_features"],
                "business_context": summary_data["business_context"],
                "status": summary_data["status"]
            }
            return {"status": "success", "data": filtered_data}
        
        return {
            "status": "success",
            "data": summary_data
        }
        
    except Exception as e:
        logger.exception(f"Error getting project summary: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get project summary: {str(e)}"
        )


@router.post("/projects/{project_id}/summary/generate")
@require_role(["project_manager", "tenant_admin", "super_admin"])
async def generate_project_summary(
    project_id: str,
    generation_options: Dict[str, Any],
    request: Request,
    memory_service: ProjectMemoryService = Depends(get_memory_service)
):
    """Generate AI-powered project summary with open questions."""
    try:
        tenant_id = request.state.tenant_info["tenant_id"]
        
        # Import here to avoid circular imports
        from app.services.ollama_service import ollama_service
        from app.services.mongodb_data_service import MongoDBDataService
        
        # Get all user stories for this project  
        service = MongoDBDataService()
        user_stories = await service.get_user_stories(request=request, project_id=project_id, limit=1000)
        
        if not user_stories:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No user stories found for this project"
            )
        
        # Extract model from generation_options if provided
        model = generation_options.get('model') if generation_options else None
        
        # Generate summary using Ollama service with user stories
        summary_result = await ollama_service.generate_project_summary(
            project_id=project_id,
            tenant_id=tenant_id,
            user_stories=user_stories,  # Already dictionaries from mongodb_data_service
            memory_service=memory_service,
            model=model
        )
        
        return {
            "status": "success",
            "message": "Project summary generated successfully",
            "data": summary_result
        }
        
    except Exception as e:
        logger.error(f"Error generating project summary: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate project summary: {str(e)}"
        )


@router.put("/projects/{project_id}/summary/status")
@require_role(["project_manager", "tenant_admin", "super_admin"])
async def update_summary_status(
    project_id: str,
    status_update: Dict[str, Any],
    request: Request,
    memory_service: ProjectMemoryService = Depends(get_memory_service)
):
    """Update project summary approval status."""
    try:
        tenant_id = request.state.tenant_info["tenant_id"]
        user_id = request.state.user["uid"]
        
        required_fields = ["status"]
        for field in required_fields:
            if field not in status_update:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Missing required field: {field}"
                )
        
        valid_statuses = ["draft", "pending_review", "approved", "rejected"]
        if status_update["status"] not in valid_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status. Must be one of: {valid_statuses}"
            )
        
        success = await memory_service.update_project_summary_status(
            project_id=project_id,
            tenant_id=tenant_id,
            status=status_update["status"],
            approved_by=user_id,
            pm_notes=status_update.get("pm_notes")
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to update summary status"
            )
        
        return {
            "status": "success",
            "message": f"Summary status updated to {status_update['status']}"
        }
        
    except Exception as e:
        logger.error(f"Error updating summary status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update summary status: {str(e)}"
        )


# Global Patterns (Super Admin only)
@router.get("/patterns/global")
@require_role(["super_admin"])
async def get_global_patterns(
    request: Request,
    domain: Optional[str] = None,
    pattern_type: Optional[str] = None,
    limit: int = 20,
    memory_service: ProjectMemoryService = Depends(get_memory_service)
):
    """Get global patterns (Super Admin only)."""
    try:
        patterns = await memory_service.get_global_patterns(
            domain=domain,
            pattern_type=pattern_type,
            limit=limit
        )
        
        return {
            "status": "success",
            "data": [pattern.model_dump(by_alias=True) for pattern in patterns],
            "count": len(patterns)
        }
        
    except Exception as e:
        logger.error(f"Error getting global patterns: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get global patterns: {str(e)}"
        )


@router.post("/patterns/global")
@require_role(["super_admin"])
async def create_global_pattern(
    pattern_data: Dict[str, Any],
    request: Request,
    memory_service: ProjectMemoryService = Depends(get_memory_service)
):
    """Create new global pattern (Super Admin only)."""
    try:
        user_id = request.state.user["uid"]
        
        # Add creator information
        pattern_data["created_by"] = user_id
        
        pattern = GlobalPattern(**pattern_data)
        success = await memory_service.create_global_pattern(pattern)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to create global pattern"
            )
        
        return {
            "status": "success",
            "message": "Global pattern created successfully"
        }
        
    except Exception as e:
        logger.error(f"Error creating global pattern: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create global pattern: {str(e)}"
        )

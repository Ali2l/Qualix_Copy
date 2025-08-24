"""
MongoDB service for AI test generation jobs and test cases.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from fastapi import HTTPException, Request, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
import logging
import asyncio
from ..db.tenant_router import tenant_router
from .ollama_service import ollama_service
from .mongodb_data_service import MongoDBDataService

logger = logging.getLogger(__name__)

class MongoDBGenerationJobsService:
    """Service for managing AI test generation jobs and test cases using MongoDB."""
    
    def __init__(self):
        """Initialize the generation jobs service."""
        self._db: Optional[AsyncIOMotorDatabase] = None
        self.data_service = MongoDBDataService()
    
    async def _get_db_from_request(self, request: Request) -> AsyncIOMotorDatabase:
        """Get tenant database instance from request."""
        return await tenant_router.get_tenant_db_from_request(request)
    
    async def create_job(
        self,
        request: Request,
        model_id: str,
        story_ids: List[str],
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a new AI test generation job.
        
        Args:
            request: Request object for tenant DB access
            model_id: AI model identifier
            story_ids: List of user story IDs to generate test cases for
            params: Optional generation parameters (temperature, max_tokens, etc.)
            
        Returns:
            Dictionary containing job details
        """
        try:
            db = await self._get_db_from_request(request)
            tenant_id = request.state.tenant_info["tenant_id"]
            user_id = request.state.user.get("user_id") or request.state.user.get("uid")
            
            # Get model name
            model_name = self._get_model_name(model_id)
            
            # Create job document
            job_doc = {
                "_id": str(ObjectId()),
                "tenant_id": tenant_id,
                "user_id": user_id,
                "status": "queued",
                "model_id": model_id,
                "model_name": model_name,
                "story_ids": story_ids,
                "total_stories": len(story_ids),
                "processed_stories": 0,
                "success_count": 0,
                "error_count": 0,
                "created_at": datetime.utcnow().isoformat(),
                "params": params or {}
            }
            
            # Insert job
            await db.generation_jobs.insert_one(job_doc)
            logger.info(f"Created generation job {job_doc['_id']} for {len(story_ids)} stories")
            
            # Process job immediately instead of queueing
            await self._process_job_immediately(
                db=db,
                job_id=job_doc["_id"]
            )
            
            # Get updated job status after processing
            updated_job = await db.generation_jobs.find_one({"_id": job_doc["_id"]})
            return self._format_job_response(updated_job)
            
        except Exception as e:
            logger.error(f"Failed to create generation job: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create generation job: {str(e)}"
            )
    
    async def get_job_status(self, request: Request, job_id: str) -> Dict[str, Any]:
        """Get job status and details."""
        try:
            db = await self._get_db_from_request(request)
            
            job = await db.generation_jobs.find_one({"_id": job_id})
            if not job:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Job not found"
                )
            
            return self._format_job_response(job)
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to get job status: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get job status: {str(e)}"
            )
    
    async def get_job_history(
        self, 
        request: Request, 
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Get recent job history for tenant."""
        try:
            db = await self._get_db_from_request(request)
            
            cursor = db.generation_jobs.find({}).sort("created_at", -1).limit(limit)
            jobs = await cursor.to_list(length=None)
            
            return [self._format_job_response(job) for job in jobs]
            
        except Exception as e:
            logger.error(f"Failed to get job history: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get job history: {str(e)}"
            )
    
    async def get_job_test_cases(self, request: Request, job_id: str) -> List[Dict[str, Any]]:
        """Get test cases generated by a job."""
        try:
            db = await self._get_db_from_request(request)
            
            cursor = db.generated_test_cases.find({"job_id": job_id})
            test_cases = await cursor.to_list(length=None)
            
            return [self._format_test_case_response(tc) for tc in test_cases]
            
        except Exception as e:
            logger.error(f"Failed to get job test cases: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get job test cases: {str(e)}"
            )
    
    async def update_test_case_approval(
        self, 
        request: Request, 
        test_case_id: str, 
        approved: bool
    ) -> Dict[str, Any]:
        """Update test case approval status."""
        try:
            db = await self._get_db_from_request(request)
            
            result = await db.generated_test_cases.update_one(
                {"_id": test_case_id},
                {
                    "$set": {
                        "approved": approved,
                        "updated_at": datetime.utcnow().isoformat()
                    }
                }
            )
            
            if result.matched_count == 0:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Test case not found"
                )
            
            # Get updated test case
            test_case = await db.generated_test_cases.find_one({"_id": test_case_id})
            return self._format_test_case_response(test_case)
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to update test case approval: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to update test case approval: {str(e)}"
            )
    
    async def bulk_update_test_case_approval(
        self, 
        request: Request, 
        test_case_ids: List[str], 
        approved: bool
    ) -> Dict[str, int]:
        """Bulk update test case approval status."""
        try:
            db = await self._get_db_from_request(request)
            
            result = await db.generated_test_cases.update_many(
                {"_id": {"$in": test_case_ids}},
                {
                    "$set": {
                        "approved": approved,
                        "updated_at": datetime.utcnow().isoformat()
                    }
                }
            )
            
            return {"updated": result.modified_count}
            
        except Exception as e:
            logger.error(f"Failed to bulk update test case approval: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to bulk update test case approval: {str(e)}"
            )
    
    async def _process_job_immediately(self, db: AsyncIOMotorDatabase, job_id: str):
        """Process generation job immediately using Ollama AI."""
        try:
            logger.info(f"Starting immediate processing for job {job_id}")
            logger.info(f"Using provided database connection")
            
            # Update job status to running
            await db.generation_jobs.update_one(
                {"_id": job_id},
                {"$set": {"status": "running", "started_at": datetime.utcnow().isoformat()}}
            )
            logger.info(f"Updated job {job_id} status to running")
            
            # Get job details
            job = await db.generation_jobs.find_one({"_id": job_id})
            if not job:
                logger.error(f"Job {job_id} not found in database")
                return
            
            logger.info(f"Processing job {job_id} with model {job['model_id']} for {len(job['story_ids'])} stories")
            
            success_count = 0
            error_count = 0
            
            # Generate AI test cases for each story
            for i, story_id in enumerate(job["story_ids"]):
                try:
                    logger.info(f"Processing story {i+1}/{len(job['story_ids'])}: {story_id}")
                    
                    # Update progress
                    await db.generation_jobs.update_one(
                        {"_id": job_id},
                        {"$set": {"processed_stories": i + 1}}
                    )
                    logger.info(f"Processing story {i+1}/{len(job['story_ids'])}: {story_id}")
                    
                    # Get user story details from database
                    user_story = await self._get_user_story_details(db, story_id)
                    if not user_story:
                        logger.error(f"Could not retrieve user story {story_id}")
                        error_count += 1
                        continue
                    
                    logger.info(f"Retrieved user story: {user_story['title'][:50]}...")
                    logger.info(f"Story description: {user_story['description'][:100]}...")
                    logger.info(f"Acceptance criteria count: {len(user_story.get('acceptance_criteria', []))}")
                    logger.info(f"Calling Ollama with model {job['model_id']}")
                    
                    # Generate test cases using Ollama
                    test_cases_data = await ollama_service.generate_test_cases(
                        user_story=user_story,
                        model=job["model_id"],
                        temperature=job["params"].get("temperature", 0.7),
                        max_tokens=job["params"].get("maxTokens", 2000)
                    )
                    
                    logger.info(f"Ollama returned {len(test_cases_data)} test cases")
                    
                    # Format and insert test cases
                    for tc_data in test_cases_data:
                        test_case = {
                            "_id": str(ObjectId()),
                            "job_id": job_id,
                            "story_id": story_id,
                            "title": tc_data["title"],
                            "steps": tc_data["steps"],
                            "expected": tc_data["expected"],
                            "priority": tc_data.get("priority", "medium"),
                            "type": tc_data.get("type", "functional"),
                            "approved": False,
                            "created_at": datetime.utcnow().isoformat(),
                            "tenant_id": job["tenant_id"]
                        }
                        await db.generated_test_cases.insert_one(test_case)
                    
                    success_count += 1
                    logger.info(f"Generated {len(test_cases_data)} test cases for story {story_id}")
                    
                except Exception as e:
                    logger.error(f"Error processing story {story_id}: {e}")
                    error_count += 1
            
            # Update job as completed
            await db.generation_jobs.update_one(
                {"_id": job_id},
                {
                    "$set": {
                        "status": "completed",
                        "completed_at": datetime.utcnow().isoformat(),
                        "success_count": success_count,
                        "error_count": error_count
                    }
                }
            )
            
            logger.info(f"Completed generation job {job_id}: {success_count} success, {error_count} errors")
            
        except Exception as e:
            logger.error(f"Error processing job {job_id}: {e}")
            # Update job as failed
            await db.generation_jobs.update_one(
                {"_id": job_id},
                {
                    "$set": {
                        "status": "failed",
                        "completed_at": datetime.utcnow().isoformat(),
                        "error": str(e)
                    }
                }
            )
    
    async def _get_user_story_details(self, db: AsyncIOMotorDatabase, story_id: str) -> Optional[Dict[str, Any]]:
        """Get user story details for AI generation."""
        try:
            # Try to get user story directly from database
            user_story = await db.user_stories.find_one({"_id": story_id})
            if user_story:
                return {
                    "id": user_story.get("_id", story_id),
                    "title": user_story.get("title", ""),
                    "description": user_story.get("description", ""),
                    "acceptance_criteria": user_story.get("acceptance_criteria", []),
                    "priority": user_story.get("priority", "medium"),
                    "status": user_story.get("status", "todo")
                }
            
            # Fallback to minimal story data
            logger.warning(f"User story {story_id} not found in database, using fallback")
            return {
                "id": story_id,
                "title": f"User Story {story_id[:8]}",
                "description": "User story description not available",
                "acceptance_criteria": ["Acceptance criteria will be defined"],
                "priority": "medium",
                "status": "todo"
            }
            
        except Exception as e:
            logger.error(f"Error getting user story details for {story_id}: {e}")
            return None
    
    def _get_model_name(self, model_id: str) -> str:
        """Get human-readable model name."""
        model_names = {
            "default": "Default Model",
            "gpt-4": "GPT-4",
            "gpt-3.5-turbo": "GPT-3.5 Turbo",
            "claude-3": "Claude 3",
            "llama3.1": "Llama 3.1",
            "llama3": "Llama 3",
            "codellama": "Code Llama",
            "mistral": "Mistral",
            "phi3": "Phi-3"
        }
        return model_names.get(model_id, model_id)
    
    def _format_job_response(self, job: Dict[str, Any]) -> Dict[str, Any]:
        """Format job document for API response."""
        return {
            "id": job["_id"],
            "status": job["status"],
            "modelId": job["model_id"],
            "modelName": job["model_name"],
            "storyIds": job["story_ids"],
            "totalStories": job["total_stories"],
            "processedStories": job.get("processed_stories", 0),
            "successCount": job.get("success_count", 0),
            "errorCount": job.get("error_count", 0),
            "createdAt": job["created_at"],
            "completedAt": job.get("completed_at"),
            "error": job.get("error")
        }
    
    def _format_test_case_response(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """Format test case document for API response."""
        return {
            "id": test_case["_id"],
            "storyId": test_case["story_id"],
            "title": test_case["title"],
            "steps": test_case["steps"],
            "expected": test_case["expected"],
            "approved": test_case["approved"],
            "jobId": test_case["job_id"],
            "priority": test_case.get("priority", "medium"),
            "type": test_case.get("type", "functional"),
            "createdAt": test_case["created_at"]
        }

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
from .project_memory_service import ProjectMemoryService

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
        """Create a new generation job."""
        try:
            db = await self._get_db_from_request(request)
            tenant_id = request.state.tenant_info["tenant_id"]
            user_id = request.state.user.get("user_id") or request.state.user.get("uid")
            
            # Check for existing test cases to avoid duplication
            existing_test_cases = await self._check_existing_test_cases(db, story_ids)
            if existing_test_cases:
                logger.info(f"Found existing test cases for stories: {list(existing_test_cases.keys())}")
                # Return existing test cases instead of generating new ones
                return {
                    "id": None,  # No job created
                    "status": "existing_found",
                    "modelId": model_id,
                    "modelName": self._get_model_name(model_id),
                    "storyIds": story_ids,
                    "totalStories": len(story_ids),
                    "existingTestCases": [
                        self._format_test_case_response(tc) 
                        for story_id in story_ids 
                        for tc in existing_test_cases.get(story_id, [])
                    ],
                    "message": f"Found existing test cases for {len(existing_test_cases)} stories. Displaying existing test cases instead of generating new ones."
                }
            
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
            
            cursor = db.generated_testcases.find({"job_id": job_id})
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
            
            # Set both status and approved fields based on approval
            status_value = "valid" if approved else "invalid"
            
            result = await db.generated_testcases.update_one(
                {"_id": test_case_id},
                {
                    "$set": {
                        "approved": approved,
                        "status": status_value,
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
            test_case = await db.generated_testcases.find_one({"_id": test_case_id})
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
            
            # Set both status and approved fields based on approval
            status_value = "valid" if approved else "invalid"
            
            result = await db.generated_testcases.update_many(
                {"_id": {"$in": test_case_ids}},
                {
                    "$set": {
                        "approved": approved,
                        "status": status_value,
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
    
    async def update_test_case(
        self,
        request: Request,
        test_case_id: str,
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update test case fields and mark as edited."""
        try:
            db = await self._get_db_from_request(request)
            
            # Prepare update document
            update_doc = {
                **updates,
                "updated_at": datetime.utcnow().isoformat()
            }
            
            # Update the test case
            result = await db.generated_testcases.find_one_and_update(
                {"_id": test_case_id},
                {"$set": update_doc},
                return_document=True
            )
            
            if not result:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Test case {test_case_id} not found"
                )
            
            return self._format_test_case_response(result)
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to update test case: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to update test case: {str(e)}"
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
                    logger.info(f"Calling Ollama with model {job['model_id']} and AI memory context")
                    
                    # Initialize memory service for context-aware generation
                    master_db = tenant_router.get_master_db()
                    memory_service = ProjectMemoryService(db, master_db)
                    
                    # Generate test cases using Ollama with memory context
                    logger.info(f"Calling ollama_service.generate_test_cases for story {story_id}")
                    
                    # Clean model ID - if it's from local_ollama provider, extract just the model name
                    model_for_generation = job["model_id"]
                    if model_for_generation.startswith("local_ollama:"):
                        model_for_generation = model_for_generation.replace("local_ollama:", "")
                        logger.info(f"Using local Ollama model: {model_for_generation}")
                    
                    test_cases_data = await ollama_service.generate_test_cases(
                        user_story=user_story,
                        model=model_for_generation,
                        temperature=job["params"].get("temperature", 0.7),
                        max_tokens=job["params"].get("maxTokens", 2000),
                        memory_service=memory_service,
                        tenant_id=job["tenant_id"]
                    )
                    
                    logger.info(f"Ollama returned {len(test_cases_data)} test cases")
                    logger.info(f"Test cases data: {test_cases_data}")
                    
                    # Get user story details for additional fields
                    user_story_details = await self._get_user_story_details(db, story_id)
                    
                    # Format and insert test cases
                    logger.info(f"Processing {len(test_cases_data)} test cases for insertion")
                    for idx, tc_data in enumerate(test_cases_data):
                        logger.info(f"Processing test case {idx + 1}: {tc_data}")
                        test_case = {
                            "_id": str(ObjectId()),
                            "job_id": job_id,
                            "story_id": story_id,
                            "title": tc_data["title"],
                            "steps": tc_data["steps"],
                            "expected": tc_data["expected"],
                            "priority": tc_data.get("priority", "medium"),
                            "type": tc_data.get("type", "functional"),
                            "status": "not_validated",  # New field: valid/invalid/not_validated
                            "sprint": user_story_details.get("sprint") if user_story_details else None,
                            "project_id": user_story_details.get("project_id") if user_story_details else None,
                            "release": user_story_details.get("release") if user_story_details else None,
                            "approved": False,
                            "created_at": datetime.utcnow().isoformat(),
                            "tenant_id": job["tenant_id"]
                        }
                        logger.info(f"Inserting test case into database: {test_case['_id']}")
                        result = await db.generated_testcases.insert_one(test_case)
                        logger.info(f"Inserted test case with ID: {result.inserted_id}")
                    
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
            # Search across multiple collections (same as get_user_stories)
            collections_to_search = ["raw_user_stories", "tasks", "bugs", "improvements", "features", "other_issues"]
            
            for collection_name in collections_to_search:
                try:
                    collection = db[collection_name]
                    # Try to find by jira_key first (most common), then by _id
                    user_story = await collection.find_one({"jira_key": story_id})
                    
                    if not user_story:
                        # Try MongoDB ObjectId if story_id looks like one
                        try:
                            from bson import ObjectId
                            if len(story_id) == 24:  # ObjectId length
                                user_story = await collection.find_one({"_id": ObjectId(story_id)})
                        except:
                            pass
                    
                    if user_story:
                        logger.info(f"Found user story {story_id} in collection {collection_name}")
                        
                        # Extract acceptance criteria from description if not present
                        acceptance_criteria = user_story.get("acceptance_criteria", [])
                        if not acceptance_criteria:
                            description = user_story.get("description", "")
                            # Try to extract acceptance criteria from description
                            if "acceptance criteria" in description.lower() or "ac:" in description.lower():
                                # Simple extraction - split by lines and find criteria
                                lines = description.split('\n')
                                criteria = []
                                in_ac_section = False
                                for line in lines:
                                    line = line.strip()
                                    if "acceptance criteria" in line.lower() or "ac:" in line.lower():
                                        in_ac_section = True
                                        continue
                                    if in_ac_section and line and (line.startswith('-') or line.startswith('*') or line.startswith('•')):
                                        criteria.append(line.lstrip('-*• '))
                                    elif in_ac_section and line and not line.startswith('-'):
                                        # Stop when we hit non-list item
                                        break
                                acceptance_criteria = criteria if criteria else ["Generated from user story description"]
                        
                        return {
                            "id": user_story.get("jira_key", str(user_story.get("_id", story_id))),
                            "title": user_story.get("title", user_story.get("summary", "")),
                            "description": user_story.get("description", ""),
                            "acceptance_criteria": acceptance_criteria if acceptance_criteria else ["Test the functionality described in the user story"],
                            "priority": user_story.get("priority", "medium"),
                            "status": user_story.get("status", "todo"),
                            "sprint": user_story.get("sprint"),
                            "project_id": user_story.get("project_key", user_story.get("project_id")), 
                            "release": user_story.get("release")
                        }
                except Exception as e:
                    logger.debug(f"Error searching {collection_name} for story {story_id}: {e}")
                    continue
            
            # Fallback to minimal story data if not found
            logger.warning(f"User story {story_id} not found in any collection, using fallback")
            return {
                "id": story_id,
                "title": f"User Story {story_id}",
                "description": "User story description not available. Please ensure the story exists in the database.",
                "acceptance_criteria": ["Verify the functionality works as expected"],
                "priority": "medium",
                "status": "todo"
            }
            
        except Exception as e:
            logger.error(f"Error getting user story details for {story_id}: {e}")
            return None
    
    async def _check_existing_test_cases(self, db: AsyncIOMotorDatabase, story_ids: List[str]) -> Dict[str, List[Dict]]:
        """Check if test cases already exist for given story IDs."""
        try:
            existing_cases = {}
            
            for story_id in story_ids:
                cursor = db.generated_testcases.find({"story_id": story_id})
                test_cases = await cursor.to_list(length=None)
                
                if test_cases:
                    existing_cases[story_id] = test_cases
                    logger.info(f"Found {len(test_cases)} existing test cases for story {story_id}")
            
            return existing_cases
            
        except Exception as e:
            logger.error(f"Error checking existing test cases: {e}")
            return {}
    
    async def get_test_cases_by_story_id(self, request: Request, story_id: str) -> List[Dict[str, Any]]:
        """Get all test cases for a specific user story."""
        try:
            db = await self._get_db_from_request(request)
            
            cursor = db.generated_testcases.find({"story_id": story_id})
            test_cases = await cursor.to_list(length=None)
            
            return [self._format_test_case_response(tc) for tc in test_cases]
            
        except Exception as e:
            logger.error(f"Failed to get test cases for story {story_id}: {e}")
            return []
    
    async def get_test_case_count_by_story_id(self, request: Request, story_id: str) -> int:
        """Get count of test cases for a specific user story."""
        try:
            db = await self._get_db_from_request(request)
            
            count = await db.generated_testcases.count_documents({"story_id": story_id})
            return count
            
        except Exception as e:
            logger.error(f"Failed to get test case count for story {story_id}: {e}")
            return 0
    
    async def delete_test_cases_by_story_id(self, request: Request, story_id: str) -> int:
        """Delete all test cases for a specific user story."""
        try:
            db = await self._get_db_from_request(request)
            
            result = await db.generated_testcases.delete_many({"story_id": story_id})
            logger.info(f"Deleted {result.deleted_count} test cases for story {story_id}")
            return result.deleted_count
            
        except Exception as e:
            logger.error(f"Failed to delete test cases for story {story_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to delete test cases: {str(e)}"
            )
    
    def _get_model_name(self, model_id: str) -> str:
        """Get human-readable model name."""
        # Handle local_ollama prefix
        clean_model_id = model_id
        if model_id.startswith("local_ollama:"):
            clean_model_id = model_id.replace("local_ollama:", "")
        
        model_names = {
            "gemma3:1b": "Gemma 3 1B",
            "gemma3:4b": "Gemma 3 4B", 
            "qwen3:4b": "Qwen 3 4B"
        }
        return model_names.get(clean_model_id, clean_model_id)
    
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
            "status": test_case.get("status", "not_validated"),
            "sprint": test_case.get("sprint"),
            "projectId": test_case.get("project_id"),
            "release": test_case.get("release"),
            "createdAt": test_case["created_at"]
        }

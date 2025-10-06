"""
Service for managing AI memory and project context.
Implements the hybrid memory architecture with ranked retrieval.
"""
from typing import List, Dict, Optional, Any, Tuple
from datetime import datetime
import logging
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId

from app.models.project_memory import (
    ProjectMemory, StoryContext, GlobalPattern, ProjectSummary,
    DomainContext, TestCasePattern, FeedbackHistory
)

logger = logging.getLogger(__name__)


def _convert_objectids_to_strings(doc):
    """Recursively convert ObjectIds to strings in MongoDB documents."""
    if isinstance(doc, dict):
        return {key: _convert_objectids_to_strings(value) for key, value in doc.items()}
    elif isinstance(doc, list):
        return [_convert_objectids_to_strings(item) for item in doc]
    elif isinstance(doc, ObjectId):
        return str(doc)
    else:
        return doc


class ProjectMemoryService:
    """Service for managing project-specific AI memory."""
    
    def __init__(self, tenant_db: AsyncIOMotorDatabase, master_db: AsyncIOMotorDatabase):
        self.tenant_db = tenant_db
        self.master_db = master_db
        self.project_memories = tenant_db.project_memories
        self.story_contexts = tenant_db.story_contexts
        self.global_patterns = master_db.global_patterns
        self.project_summaries = tenant_db.project_summaries
    
    # Project Memory Management
    async def get_project_memory(self, project_id: str, tenant_id: str) -> Optional[ProjectMemory]:
        """Get project memory or create if it doesn't exist."""
        try:
            memory_doc = await self.project_memories.find_one({
                "project_id": project_id,
                "tenant_id": tenant_id
            })
            
            if memory_doc:
                # Convert ALL ObjectIds to strings recursively for Pydantic v2 compatibility
                memory_doc = _convert_objectids_to_strings(memory_doc)
                return ProjectMemory.model_validate(memory_doc)
            
            # Create new project memory
            new_memory = ProjectMemory(
                project_id=project_id,
                tenant_id=tenant_id,
                updated_by="system"
            )
            
            result = await self.project_memories.insert_one(new_memory.model_dump(by_alias=True))
            new_memory.id = result.inserted_id
            
            logger.info(f"Created new project memory for project {project_id}")
            return new_memory
            
        except Exception as e:
            logger.error(f"Error getting project memory: {e}")
            return None
    
    async def update_project_memory(
        self, 
        project_id: str, 
        tenant_id: str,
        updates: Dict[str, Any],
        updated_by: str
    ) -> bool:
        """Update project memory with new information."""
        try:
            update_data = {
                **updates,
                "last_updated": datetime.utcnow(),
                "updated_by": updated_by,
                "$inc": {"version": 1}
            }
            
            result = await self.project_memories.update_one(
                {"project_id": project_id, "tenant_id": tenant_id},
                {"$set": update_data}
            )
            
            return result.modified_count > 0
            
        except Exception as e:
            logger.error(f"Error updating project memory: {e}")
            return False
    
    # Story Context Management  
    async def get_story_context(self, story_id: str, project_id: str, tenant_id: str) -> Optional[StoryContext]:
        """Get story context or create if it doesn't exist."""
        try:
            context_doc = await self.story_contexts.find_one({
                "story_id": story_id,
                "project_id": project_id,
                "tenant_id": tenant_id
            })
            
            if context_doc:
                # Convert ALL ObjectIds to strings recursively for Pydantic v2 compatibility
                context_doc = _convert_objectids_to_strings(context_doc)
                return StoryContext.model_validate(context_doc)
            
            # Create new story context
            new_context = StoryContext(
                story_id=story_id,
                project_id=project_id,
                tenant_id=tenant_id,
                updated_by="system"
            )
            
            result = await self.story_contexts.insert_one(new_context.model_dump(by_alias=True))
            new_context.id = result.inserted_id
            
            logger.info(f"Created new story context for story {story_id}")
            return new_context
            
        except Exception as e:
            logger.error(f"Error getting story context: {e}")
            return None
    
    async def update_story_context(
        self,
        story_id: str,
        project_id: str, 
        tenant_id: str,
        updates: Dict[str, Any],
        updated_by: str
    ) -> bool:
        """Update story context with feedback and generated test cases."""
        try:
            # Store previous version in history before updating
            current = await self.story_contexts.find_one({
                "story_id": story_id,
                "project_id": project_id,
                "tenant_id": tenant_id
            })
            
            if current:
                version_snapshot = {
                    "version": current.get("version", 1),
                    "updated_at": current.get("last_updated"),
                    "updated_by": current.get("updated_by")
                }
                updates["$push"] = {"version_history": version_snapshot}
            
            update_data = {
                **updates,
                "last_updated": datetime.utcnow(),
                "updated_by": updated_by,
                "$inc": {"version": 1}
            }
            
            result = await self.story_contexts.update_one(
                {"story_id": story_id, "project_id": project_id, "tenant_id": tenant_id},
                {"$set": update_data}
            )
            
            return result.modified_count > 0
            
        except Exception as e:
            logger.error(f"Error updating story context: {e}")
            return False
    
    # Memory Retrieval with Ranking
    async def get_context_for_generation(
        self,
        story_id: str,
        project_id: str,
        tenant_id: str,
        max_context_tokens: int = 2000
    ) -> Dict[str, Any]:
        """
        Get ranked context for test case generation.
        Returns context in priority order: Story > Project facts > Prior TCs > Global patterns.
        """
        try:
            context = {
                "story_context": None,
                "project_memory": None,
                "related_stories": [],
                "global_patterns": [],
                "confidence_score": 0.0
            }
            
            # 1. Story-level context (highest priority)
            story_context = await self.get_story_context(story_id, project_id, tenant_id)
            if story_context:
                context["story_context"] = story_context
                context["confidence_score"] += 0.4
            
            # 2. Project-level memory (second priority)  
            project_memory = await self.get_project_memory(project_id, tenant_id)
            if project_memory:
                context["project_memory"] = project_memory
                context["confidence_score"] += 0.3
            
            # 3. Related stories with similar context (third priority)
            if story_context and story_context.related_stories:
                related_contexts = []
                for related_id in story_context.related_stories[:3]:  # Top 3 related
                    related = await self.get_story_context(related_id, project_id, tenant_id)
                    if related and related.generated_test_cases:
                        related_contexts.append(related)
                
                context["related_stories"] = related_contexts
                if related_contexts:
                    context["confidence_score"] += 0.2
            
            # 4. Global patterns (lowest priority, filtered by domain)
            domain_filter = None
            if project_memory and project_memory.domain_context.technical_stack:
                # Try to infer domain from technical stack
                stack = project_memory.domain_context.technical_stack
                if any(tech in ["react", "vue", "angular"] for tech in stack):
                    domain_filter = "web_application"
                elif any(tech in ["mobile", "ios", "android"] for tech in stack):
                    domain_filter = "mobile_application"
            
            global_patterns = await self.get_global_patterns(
                domain=domain_filter,
                limit=5,
                min_quality_score=0.7
            )
            context["global_patterns"] = global_patterns
            if global_patterns:
                context["confidence_score"] += 0.1
            
            logger.info(f"Retrieved context for story {story_id} with confidence {context['confidence_score']:.2f}")
            return context
            
        except Exception as e:
            logger.error(f"Error getting context for generation: {e}")
            return {"confidence_score": 0.0}
    
    # Global Patterns Management
    async def get_global_patterns(
        self,
        domain: Optional[str] = None,
        pattern_type: Optional[str] = None,
        limit: int = 10,
        min_quality_score: float = 0.5
    ) -> List[GlobalPattern]:
        """Get global patterns filtered by criteria."""
        try:
            query = {
                "is_active": True,
                "quality_score": {"$gte": min_quality_score}
            }
            
            if domain:
                query["domain"] = domain
            if pattern_type:
                query["pattern_type"] = pattern_type
            
            cursor = self.global_patterns.find(query).sort("quality_score", -1).limit(limit)
            patterns = []
            
            async for doc in cursor:
                # Convert ALL ObjectIds to strings recursively for Pydantic v2 compatibility
                doc = _convert_objectids_to_strings(doc)
                patterns.append(GlobalPattern.model_validate(doc))
            
            return patterns
            
        except Exception as e:
            logger.error(f"Error getting global patterns: {e}")
            return []
    
    async def create_global_pattern(self, pattern: GlobalPattern) -> bool:
        """Create a new global pattern."""
        try:
            result = await self.global_patterns.insert_one(pattern.model_dump(by_alias=True))
            return result.inserted_id is not None
            
        except Exception as e:
            logger.error(f"Error creating global pattern: {e}")
            return False
    
    # Feedback Processing
    async def process_feedback(
        self,
        story_id: str,
        project_id: str,
        tenant_id: str,
        test_case_id: str,
        feedback: str,  # "approved" or "rejected"
        feedback_score: float,
        user_id: str
    ) -> bool:
        """Process user feedback and update confidence scores."""
        try:
            # Update story context
            story_update = {
                f"feedback_scores.{test_case_id}": feedback_score
            }
            
            await self.update_story_context(
                story_id, project_id, tenant_id, story_update, user_id
            )
            
            # Update project memory statistics
            project_memory = await self.get_project_memory(project_id, tenant_id)
            if project_memory:
                # Recalculate average approval rate
                current_total = project_memory.total_test_cases_generated
                current_avg = project_memory.average_approval_rate
                
                new_total = current_total + 1
                new_avg = ((current_avg * current_total) + feedback_score) / new_total
                
                project_update = {
                    "total_test_cases_generated": new_total,
                    "average_approval_rate": new_avg
                }
                
                await self.update_project_memory(
                    project_id, tenant_id, project_update, user_id
                )
            
            logger.info(f"Processed feedback for test case {test_case_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error processing feedback: {e}")
            return False
    
    # Project Summary Management
    async def get_project_summary(self, project_id: str, tenant_id: str) -> Optional[ProjectSummary]:
        """Get the latest approved project summary."""
        try:
            summary_doc = await self.project_summaries.find_one(
                {"project_id": project_id, "tenant_id": tenant_id},
                sort=[("version", -1)]
            )
            
            if summary_doc:
                # Convert ALL ObjectIds to strings recursively for Pydantic v2 compatibility
                summary_doc = _convert_objectids_to_strings(summary_doc)
                return ProjectSummary.model_validate(summary_doc)
            return None
            
        except Exception as e:
            logger.error(f"Error getting project summary: {e}")
            return None
    
    async def create_project_summary(
        self,
        project_id: str,
        tenant_id: str,
        summary_data: Dict[str, Any],
        generated_from_stories: List[str]
    ) -> Optional[ProjectSummary]:
        """Create a new project summary."""
        try:
            logger.info(f"Creating project summary with data: {summary_data}")
            
            summary = ProjectSummary(
                project_id=project_id,
                tenant_id=tenant_id,
                generated_from_stories=generated_from_stories,
                **summary_data
            )
            
            logger.info(f"Project summary object created successfully")
            
            result = await self.project_summaries.insert_one(summary.model_dump(by_alias=True))
            summary.id = result.inserted_id
            
            logger.info(f"Created project summary for project {project_id}, DB ID: {result.inserted_id}")
            return summary
            
        except Exception as e:
            logger.error(f"Error creating project summary: {e}", exc_info=True)
            return None
    
    async def update_project_summary_status(
        self,
        project_id: str,
        tenant_id: str,
        status: str,
        approved_by: str,
        pm_notes: Optional[str] = None
    ) -> bool:
        """Update project summary approval status."""
        try:
            update_data = {
                "status": status,
                "last_updated": datetime.utcnow()
            }
            
            if status == "approved":
                update_data.update({
                    "approved_by": approved_by,
                    "approval_date": datetime.utcnow()
                })
            
            if pm_notes:
                update_data["pm_notes"] = pm_notes
            
            result = await self.project_summaries.update_one(
                {"project_id": project_id, "tenant_id": tenant_id},
                {"$set": update_data}
            )
            
            return result.modified_count > 0
            
        except Exception as e:
            logger.error(f"Error updating project summary status: {e}")
            return False

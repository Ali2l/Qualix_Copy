"""
Database models for AI memory and project context system.
"""
from datetime import datetime
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from bson import ObjectId


class PyObjectId(ObjectId):
    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        from pydantic_core import core_schema
        return core_schema.no_info_plain_validator_function(cls.validate)

    @classmethod
    def validate(cls, v, validation_info=None):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema, handler):
        field_schema.update(type="string")
        return field_schema


class DomainContext(BaseModel):
    """Domain-specific business context for a project."""
    business_rules: List[str] = Field(default_factory=list, description="Key business rules and constraints")
    glossary: Dict[str, str] = Field(default_factory=dict, description="Domain-specific terminology")
    technical_stack: List[str] = Field(default_factory=list, description="Technologies and frameworks used")
    stakeholders: List[str] = Field(default_factory=list, description="Key stakeholders and roles")
    compliance_requirements: List[str] = Field(default_factory=list, description="Regulatory or compliance needs")


class TestCasePattern(BaseModel):
    """Learned patterns for test case generation."""
    pattern_type: str = Field(..., description="Type of pattern (validation, edge_case, scenario)")
    pattern_name: str = Field(..., description="Human-readable pattern name")
    description: str = Field(..., description="What this pattern covers")
    template: str = Field(..., description="Template or example for this pattern")
    confidence_score: float = Field(default=0.0, description="Confidence based on usage and feedback")
    usage_count: int = Field(default=0, description="How many times this pattern was used")
    success_rate: float = Field(default=0.0, description="Rate of positive feedback for this pattern")


class FeedbackHistory(BaseModel):
    """User feedback on generated test cases."""
    approved_patterns: List[str] = Field(default_factory=list, description="Test case patterns that were approved")
    rejected_patterns: List[str] = Field(default_factory=list, description="Test case patterns that were rejected")
    user_preferences: Dict[str, Any] = Field(default_factory=dict, description="User-specific preferences")
    feedback_scores: Dict[str, float] = Field(default_factory=dict, description="Average scores per pattern type")


class ProjectMemory(BaseModel):
    """Main project memory document stored in tenant database."""
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    project_id: str = Field(..., description="Reference to the project")
    tenant_id: str = Field(..., description="Tenant identifier")
    
    # Core memory components
    domain_context: DomainContext = Field(default_factory=DomainContext)
    test_case_patterns: List[TestCasePattern] = Field(default_factory=list)
    feedback_history: FeedbackHistory = Field(default_factory=FeedbackHistory)
    
    # Memory metadata
    version: int = Field(default=1, description="Version number for tracking changes")
    confidence_level: float = Field(default=0.0, description="Overall confidence in this memory")
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_by: str = Field(..., description="User ID who last updated this memory")
    
    # Memory statistics
    total_stories_processed: int = Field(default=0, description="Number of user stories processed")
    total_test_cases_generated: int = Field(default=0, description="Number of test cases generated")
    average_approval_rate: float = Field(default=0.0, description="Average approval rate for generated test cases")

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class StoryContext(BaseModel):
    """Context and memory for individual user stories."""
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    story_id: str = Field(..., description="Reference to the user story")
    project_id: str = Field(..., description="Reference to the project")
    tenant_id: str = Field(..., description="Tenant identifier")
    
    # Story-specific memory
    generated_test_cases: List[str] = Field(default_factory=list, description="IDs of generated test cases")
    feedback_scores: Dict[str, float] = Field(default_factory=dict, description="Feedback scores per test case")
    related_stories: List[str] = Field(default_factory=list, description="Related story IDs based on similarity")
    
    # AI context
    assumptions_made: List[str] = Field(default_factory=list, description="Assumptions made during generation")
    context_embeddings: Optional[List[float]] = Field(default=None, description="Vector embeddings for similarity")
    key_entities: List[str] = Field(default_factory=list, description="Extracted entities from story")
    complexity_score: float = Field(default=0.0, description="Estimated complexity of the story")
    
    # Version control
    version: int = Field(default=1, description="Version number")
    version_history: List[Dict[str, Any]] = Field(default_factory=list, description="Previous versions")
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    updated_by: str = Field(..., description="User ID who last updated")

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class GlobalPattern(BaseModel):
    """Global reusable patterns stored in master database."""
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    pattern_id: str = Field(..., description="Unique pattern identifier")
    
    # Pattern classification
    domain: str = Field(..., description="Domain this pattern applies to (e-commerce, finance, etc.)")
    pattern_type: str = Field(..., description="Type of pattern (test_strategy, edge_case, validation_rule)")
    category: str = Field(..., description="Sub-category within pattern type")
    
    # Pattern content
    name: str = Field(..., description="Human-readable pattern name")
    description: str = Field(..., description="Detailed description of the pattern")
    content: Dict[str, Any] = Field(..., description="Pattern template and examples")
    keywords: List[str] = Field(default_factory=list, description="Keywords for pattern matching")
    
    # Quality metrics
    usage_stats: Dict[str, int] = Field(default_factory=dict, description="Usage statistics across tenants")
    quality_score: float = Field(default=0.0, description="Quality score based on feedback")
    success_rate: float = Field(default=0.0, description="Success rate across all usage")
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    created_by: str = Field(..., description="Creator of this pattern")
    is_active: bool = Field(default=True, description="Whether pattern is active")

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class ProjectSummary(BaseModel):
    """AI-generated project summary with open questions."""
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    project_id: str = Field(..., description="Reference to the project")
    tenant_id: str = Field(..., description="Tenant identifier")
    
    # Summary content
    title: str = Field(..., description="Project title")
    overview: str = Field(..., description="High-level project overview")
    key_features: List[str] = Field(default_factory=list, description="Key features and capabilities")
    technical_details: Dict[str, str] = Field(default_factory=dict, description="Technical architecture details")
    business_context: str = Field(..., description="Business context and objectives")
    
    # Open questions for PM review
    open_questions: List[Dict[str, str]] = Field(default_factory=list, description="Categorized open questions")
    # open_questions format: [{"category": "requirements", "question": "...", "priority": "high"}]
    
    # Approval workflow
    status: str = Field(default="draft", description="Status: draft, pending_review, approved, rejected")
    approved_by: Optional[str] = Field(default=None, description="User who approved this summary")
    approval_date: Optional[datetime] = Field(default=None)
    pm_notes: Optional[str] = Field(default=None, description="Project manager notes")
    
    # Generation metadata
    generated_from_stories: List[str] = Field(default_factory=list, description="Story IDs used for generation")
    confidence_score: float = Field(default=0.0, description="AI confidence in this summary")
    version: int = Field(default=1, description="Version number")
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    generated_by_ai: bool = Field(default=True, description="Whether this was AI-generated")

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

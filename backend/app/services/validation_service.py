"""Data validation service."""

import re
from typing import List, Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel, ValidationError
from fastapi import HTTPException, status


class ValidationResult(BaseModel):
    """Result of validation operation."""
    is_valid: bool
    errors: List[str] = []
    warnings: List[str] = []


class ValidationService:
    """Service for data validation and integrity checks."""
    
    def __init__(self):
        """Initialize the validation service."""
        self.email_pattern = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
        self.project_name_pattern = re.compile(r'^[a-zA-Z0-9\s\-_]{3,100}$')
    
    async def validate_project_data(self, project_data: Dict[str, Any]) -> ValidationResult:
        """
        Validate project data.
        
        Args:
            project_data: Project data to validate
            
        Returns:
            Validation result with errors and warnings
        """
        errors = []
        warnings = []
        
        # Required fields
        required_fields = ["name", "description"]
        for field in required_fields:
            if not project_data.get(field):
                errors.append(f"Field '{field}' is required")
        
        # Project name validation
        name = project_data.get("name", "")
        if name and not self.project_name_pattern.match(name):
            errors.append("Project name must be 3-100 characters and contain only letters, numbers, spaces, hyphens, and underscores")
        
        # Description length
        description = project_data.get("description", "")
        if description and len(description) > 1000:
            errors.append("Project description cannot exceed 1000 characters")
        
        # Status validation
        valid_statuses = ["active", "inactive", "completed", "archived"]
        status_value = project_data.get("status", "active")
        if status_value not in valid_statuses:
            errors.append(f"Status must be one of: {', '.join(valid_statuses)}")
        
        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings
        )
    
    async def validate_user_story_data(self, story_data: Dict[str, Any]) -> ValidationResult:
        """
        Validate user story data.
        
        Args:
            story_data: User story data to validate
            
        Returns:
            Validation result with errors and warnings
        """
        errors = []
        warnings = []
        
        # Required fields
        required_fields = ["title", "description", "project_id"]
        for field in required_fields:
            if not story_data.get(field):
                errors.append(f"Field '{field}' is required")
        
        # Title validation
        title = story_data.get("title", "")
        if title and (len(title) < 5 or len(title) > 200):
            errors.append("User story title must be between 5 and 200 characters")
        
        # Description validation
        description = story_data.get("description", "")
        if description and len(description) > 2000:
            errors.append("User story description cannot exceed 2000 characters")
        
        # Acceptance criteria validation
        acceptance_criteria = story_data.get("acceptance_criteria", [])
        if not isinstance(acceptance_criteria, list):
            errors.append("Acceptance criteria must be a list")
        elif len(acceptance_criteria) == 0:
            warnings.append("User story has no acceptance criteria")
        elif len(acceptance_criteria) > 20:
            errors.append("User story cannot have more than 20 acceptance criteria")
        
        # Validate each acceptance criterion
        for i, criterion in enumerate(acceptance_criteria):
            if not isinstance(criterion, str):
                errors.append(f"Acceptance criterion {i+1} must be a string")
            elif len(criterion) > 500:
                errors.append(f"Acceptance criterion {i+1} cannot exceed 500 characters")
        
        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings
        )
    
    async def validate_test_case_data(self, test_case_data: Dict[str, Any]) -> ValidationResult:
        """
        Validate test case data.
        
        Args:
            test_case_data: Test case data to validate
            
        Returns:
            Validation result with errors and warnings
        """
        errors = []
        warnings = []
        
        # Required fields
        required_fields = ["title", "description", "steps", "expected_result"]
        for field in required_fields:
            if not test_case_data.get(field):
                errors.append(f"Field '{field}' is required")
        
        # Title validation
        title = test_case_data.get("title", "")
        if title and (len(title) < 5 or len(title) > 200):
            errors.append("Test case title must be between 5 and 200 characters")
        
        # Description validation
        description = test_case_data.get("description", "")
        if description and len(description) > 1000:
            errors.append("Test case description cannot exceed 1000 characters")
        
        # Steps validation
        steps = test_case_data.get("steps", [])
        if not isinstance(steps, list):
            errors.append("Test case steps must be a list")
        elif len(steps) == 0:
            errors.append("Test case must have at least one step")
        elif len(steps) > 50:
            errors.append("Test case cannot have more than 50 steps")
        
        # Validate each step
        for i, step in enumerate(steps):
            if not isinstance(step, str):
                errors.append(f"Test case step {i+1} must be a string")
            elif len(step) > 500:
                errors.append(f"Test case step {i+1} cannot exceed 500 characters")
        
        # Expected result validation
        expected_result = test_case_data.get("expected_result", "")
        if expected_result and len(expected_result) > 1000:
            errors.append("Expected result cannot exceed 1000 characters")
        
        # Priority validation
        valid_priorities = ["low", "medium", "high", "critical"]
        priority = test_case_data.get("priority", "medium")
        if priority not in valid_priorities:
            errors.append(f"Priority must be one of: {', '.join(valid_priorities)}")
        
        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings
        )
    
    async def validate_tenant_id(self, tenant_id: str) -> ValidationResult:
        """
        Validate tenant ID format.
        
        Args:
            tenant_id: Tenant ID to validate
            
        Returns:
            Validation result
        """
        errors = []
        
        if not tenant_id:
            errors.append("Tenant ID is required")
        elif not isinstance(tenant_id, str):
            errors.append("Tenant ID must be a string")
        elif len(tenant_id) < 3 or len(tenant_id) > 50:
            errors.append("Tenant ID must be between 3 and 50 characters")
        elif not re.match(r'^[a-zA-Z0-9\-_]+$', tenant_id):
            errors.append("Tenant ID can only contain letters, numbers, hyphens, and underscores")
        
        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors
        )
    
    async def validate_user_role(self, role: str) -> ValidationResult:
        """
        Validate user role.
        
        Args:
            role: User role to validate
            
        Returns:
            Validation result
        """
        errors = []
        valid_roles = ["super_admin", "tenant_admin", "project_manager", "qa_engineer", "viewer"]
        
        if not role:
            errors.append("User role is required")
        elif role not in valid_roles:
            errors.append(f"User role must be one of: {', '.join(valid_roles)}")
        
        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors
        )
    
    async def sanitize_input(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sanitize input data to prevent injection attacks.
        
        Args:
            data: Input data to sanitize
            
        Returns:
            Sanitized data
        """
        sanitized = {}
        
        for key, value in data.items():
            if isinstance(value, str):
                # Basic HTML/script tag removal
                sanitized_value = re.sub(r'<[^>]*>', '', value)
                # Remove potential SQL injection patterns
                sanitized_value = re.sub(r'[;\'"\\]', '', sanitized_value)
                sanitized[key] = sanitized_value.strip()
            elif isinstance(value, list):
                sanitized[key] = [self._sanitize_string(item) if isinstance(item, str) else item for item in value]
            else:
                sanitized[key] = value
        
        return sanitized
    
    def _sanitize_string(self, text: str) -> str:
        """
        Sanitize a single string value.
        
        Args:
            text: String to sanitize
            
        Returns:
            Sanitized string
        """
        if not isinstance(text, str):
            return text
        
        # Remove HTML tags
        sanitized = re.sub(r'<[^>]*>', '', text)
        # Remove potential script injection
        sanitized = re.sub(r'javascript:', '', sanitized, flags=re.IGNORECASE)
        # Remove SQL injection patterns
        sanitized = re.sub(r'[;\'"\\]', '', sanitized)
        
        return sanitized.strip()
    
    async def validate_pydantic_model(self, model_class: type, data: Dict[str, Any]) -> ValidationResult:
        """
        Validate data against a Pydantic model.
        
        Args:
            model_class: Pydantic model class
            data: Data to validate
            
        Returns:
            Validation result
        """
        try:
            model_class(**data)
            return ValidationResult(is_valid=True)
        except ValidationError as e:
            errors = [f"{error['loc'][0]}: {error['msg']}" for error in e.errors()]
            return ValidationResult(is_valid=False, errors=errors)
"""AI service for test case generation."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class TestCaseGenerationRequest(BaseModel):
    """Request model for test case generation."""
    user_story_title: str
    user_story_description: str
    acceptance_criteria: List[str]
    project_context: Optional[str] = None


class GeneratedTestCase(BaseModel):
    """Generated test case model."""
    title: str
    description: str
    steps: List[str]
    expected_result: str
    priority: str = "medium"


class AIService:
    """Service for AI-powered test case generation."""
    
    def __init__(self):
        """Initialize the AI service."""
        self.model_config = {
            "provider": "mock",  # Can be "local", "remote", or "mock"
            "model_name": "default",
            "max_tokens": 2000,
            "temperature": 0.7
        }
    
    async def generate_test_cases(
        self, 
        request: TestCaseGenerationRequest
    ) -> List[GeneratedTestCase]:
        """
        Generate test cases from user story using AI.
        
        Args:
            request: Test case generation request with user story details
            
        Returns:
            List of generated test cases
        """
        # Prepare the prompt for AI model
        prompt = self._build_generation_prompt(request)
        
        # Generate test cases based on configured provider
        if self.model_config["provider"] == "mock":
            return await self._generate_mock_test_cases(request)
        elif self.model_config["provider"] == "local":
            return await self._generate_local_test_cases(prompt)
        elif self.model_config["provider"] == "remote":
            return await self._generate_remote_test_cases(prompt)
        else:
            raise ValueError(f"Unsupported AI provider: {self.model_config['provider']}")
    
    def _build_generation_prompt(self, request: TestCaseGenerationRequest) -> str:
        """
        Build AI prompt for test case generation.
        
        Args:
            request: Test case generation request
            
        Returns:
            Formatted prompt string
        """
        prompt = f"""
Generate comprehensive test cases for the following user story:

Title: {request.user_story_title}
Description: {request.user_story_description}

Acceptance Criteria:
"""
        for i, criteria in enumerate(request.acceptance_criteria, 1):
            prompt += f"{i}. {criteria}\n"
        
        if request.project_context:
            prompt += f"\nProject Context: {request.project_context}\n"
        
        prompt += """
Please generate 3-5 test cases that cover:
- Happy path scenarios
- Edge cases
- Error conditions
- Boundary conditions

For each test case, provide:
- Clear title
- Description
- Step-by-step instructions
- Expected result
- Priority level (high/medium/low)

Format the response as structured data that can be parsed.
"""
        return prompt
    
    async def _generate_mock_test_cases(
        self, 
        request: TestCaseGenerationRequest
    ) -> List[GeneratedTestCase]:
        """
        Generate mock test cases for development/testing.
        
        Args:
            request: Test case generation request
            
        Returns:
            List of mock generated test cases
        """
        import random
        
        # Extract key words from title and description for more realistic test cases
        title_words = request.user_story_title.lower().split()
        desc_words = request.user_story_description.lower().split()
        
        # Common test case patterns
        test_patterns = [
            {
                "suffix": "Happy Path",
                "description": f"Verify that the {request.user_story_title.lower()} functionality works correctly under normal conditions",
                "steps": [
                    "Navigate to the relevant page/section",
                    "Enter valid input data as specified",
                    "Execute the main action",
                    "Verify successful completion",
                    "Check that all expected elements are displayed"
                ],
                "expected_result": "The feature works as expected with valid input and displays appropriate success feedback",
                "priority": "high"
            },
            {
                "suffix": "Input Validation",
                "description": f"Verify that the {request.user_story_title.lower()} properly validates user input",
                "steps": [
                    "Navigate to the input form/interface",
                    "Enter invalid or malformed data",
                    "Attempt to submit/proceed",
                    "Verify validation messages appear",
                    "Confirm no action is taken with invalid data"
                ],
                "expected_result": "System displays clear validation errors and prevents invalid operations",
                "priority": "high"
            },
            {
                "suffix": "Edge Cases",
                "description": f"Verify that the {request.user_story_title.lower()} handles boundary conditions properly",
                "steps": [
                    "Navigate to the feature",
                    "Test with minimum/maximum allowed values",
                    "Test with empty or null inputs",
                    "Test with special characters",
                    "Verify system behavior at boundaries"
                ],
                "expected_result": "Edge cases are handled gracefully without system errors",
                "priority": "medium"
            },
            {
                "suffix": "Error Handling",
                "description": f"Verify that the {request.user_story_title.lower()} provides appropriate error messages",
                "steps": [
                    "Navigate to the feature",
                    "Trigger error conditions (network issues, server errors, etc.)",
                    "Observe system response",
                    "Verify error messages are user-friendly",
                    "Confirm system remains stable"
                ],
                "expected_result": "Clear, actionable error messages are displayed and system remains stable",
                "priority": "medium"
            },
            {
                "suffix": "User Experience",
                "description": f"Verify that the {request.user_story_title.lower()} provides good user experience",
                "steps": [
                    "Navigate through the complete user flow",
                    "Check loading states and feedback",
                    "Verify responsive design on different screen sizes",
                    "Test keyboard navigation and accessibility",
                    "Confirm intuitive user interface"
                ],
                "expected_result": "Feature provides smooth, accessible, and intuitive user experience",
                "priority": "medium"
            }
        ]
        
        # Generate 3-5 test cases randomly
        num_cases = random.randint(3, 5)
        selected_patterns = random.sample(test_patterns, min(num_cases, len(test_patterns)))
        
        generated_cases = []
        for pattern in selected_patterns:
            test_case = GeneratedTestCase(
                title=f"{request.user_story_title} - {pattern['suffix']}",
                description=pattern["description"],
                steps=pattern["steps"],
                expected_result=pattern["expected_result"],
                priority=pattern["priority"]
            )
            generated_cases.append(test_case)
        
        return generated_cases
    
    async def _generate_local_test_cases(self, prompt: str) -> List[GeneratedTestCase]:
        """
        Generate test cases using local AI model.
        
        Args:
            prompt: Formatted prompt for AI model
            
        Returns:
            List of generated test cases
        """
        # Placeholder for local AI model integration
        # This would integrate with a local LLM service
        raise NotImplementedError("Local AI model integration not yet implemented")
    
    async def _generate_remote_test_cases(self, prompt: str) -> List[GeneratedTestCase]:
        """
        Generate test cases using remote AI service.
        
        Args:
            prompt: Formatted prompt for AI model
            
        Returns:
            List of generated test cases
        """
        # Placeholder for remote AI service integration
        # This would integrate with OpenAI, Anthropic, etc.
        raise NotImplementedError("Remote AI service integration not yet implemented")
    
    async def validate_generated_test_cases(
        self, 
        test_cases: List[GeneratedTestCase]
    ) -> List[GeneratedTestCase]:
        """
        Validate and filter generated test cases.
        
        Args:
            test_cases: List of generated test cases
            
        Returns:
            List of validated test cases
        """
        validated_cases = []
        
        for test_case in test_cases:
            # Basic validation
            if (test_case.title and 
                test_case.description and 
                test_case.steps and 
                test_case.expected_result):
                validated_cases.append(test_case)
        
        return validated_cases
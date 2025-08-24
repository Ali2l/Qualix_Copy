"""
Ollama service for AI test case generation using local LLM models.
"""

import httpx
import json
import logging
import os
from typing import Dict, Any, List, Optional
from fastapi import HTTPException

logger = logging.getLogger(__name__)

class OllamaService:
    """Service for interacting with Ollama API for AI test case generation."""
    
    def __init__(self):
        self.base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
        self.timeout = 300  # 5 minutes timeout for AI generation
        self.default_model = os.getenv('OLLAMA_DEFAULT_MODEL', 'gemma3:4b')
    
    async def generate_test_cases(
        self, 
        user_story: Dict[str, Any],
        model: str = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> List[Dict[str, Any]]:
        """
        Generate test cases for a user story using Ollama.
        
        Args:
            user_story: User story data containing title, description, acceptance criteria
            model: Ollama model to use (defaults to configured default)
            temperature: Generation temperature (0.0-1.0)
            max_tokens: Maximum tokens to generate
            
        Returns:
            List of generated test cases
        """
        try:
            model_name = model or self.default_model
            
            # Create comprehensive prompt for test case generation
            prompt = self._create_test_case_prompt(user_story)
            
            # Generate test cases using Ollama
            response_text = await self._call_ollama_generate(
                model=model_name,
                prompt=prompt,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            # Parse the response into structured test cases
            test_cases = self._parse_test_cases_response(response_text, user_story['id'])
            
            logger.info(f"Generated {len(test_cases)} test cases for story {user_story['id']}")
            return test_cases
            
        except Exception as e:
            logger.error(f"Failed to generate test cases for story {user_story['id']}: {e}")
            raise HTTPException(
                status_code=500,
                detail=f"AI test case generation failed: {str(e)}"
            )
    
    async def _call_ollama_generate(
        self, 
        model: str, 
        prompt: str, 
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """Call Ollama API to generate text."""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                payload = {
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                        "num_predict": max_tokens
                    }
                }
                
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json=payload
                )
                
                if response.status_code != 200:
                    raise HTTPException(
                        status_code=response.status_code,
                        detail=f"Ollama API error: {response.text}"
                    )
                
                result = response.json()
                return result.get('response', '')
                
        except httpx.TimeoutException:
            raise HTTPException(
                status_code=504,
                detail="AI generation timeout - please try again"
            )
        except httpx.ConnectError:
            raise HTTPException(
                status_code=503,
                detail="Cannot connect to Ollama service. Please ensure Ollama is running."
            )
    
    def _create_test_case_prompt(self, user_story: Dict[str, Any]) -> str:
        """Create a comprehensive prompt for test case generation."""
        
        acceptance_criteria = user_story.get('acceptance_criteria', [])
        if isinstance(acceptance_criteria, list) and acceptance_criteria:
            criteria_text = "\n".join([f"- {criterion}" for criterion in acceptance_criteria])
        else:
            criteria_text = "- No specific acceptance criteria provided"
        
        prompt = f"""You are a QA expert tasked with generating comprehensive test cases for a user story. 

**User Story Details:**
Title: {user_story.get('title', 'N/A')}
Description: {user_story.get('description', 'N/A')}
Priority: {user_story.get('priority', 'medium')}
Status: {user_story.get('status', 'todo')}

**Acceptance Criteria:**
{criteria_text}

**Instructions:**
Generate 3-5 comprehensive test cases that cover different scenarios including:
1. Happy path scenarios
2. Edge cases
3. Error handling scenarios
4. Boundary conditions

For each test case, provide:
- A clear, descriptive title
- Detailed step-by-step instructions
- Expected results
- Priority level (high/medium/low)

**Output Format:**
Please format your response as a JSON array where each test case follows this structure:
```json
[
  {{
    "title": "Clear, descriptive test case title",
    "steps": [
      "Step 1: Detailed instruction",
      "Step 2: Detailed instruction",
      "Step 3: Detailed instruction"
    ],
    "expected": "Clear description of expected outcome",
    "priority": "high|medium|low",
    "type": "functional|boundary|error|integration"
  }}
]
```

Generate the test cases now:"""
        
        return prompt
    
    def _parse_test_cases_response(self, response_text: str, story_id: str) -> List[Dict[str, Any]]:
        """Parse Ollama response into structured test cases."""
        try:
            # Try to extract JSON from the response
            json_start = response_text.find('[')
            json_end = response_text.rfind(']') + 1
            
            if json_start == -1 or json_end == 0:
                # Fallback: parse unstructured response
                return self._parse_unstructured_response(response_text, story_id)
            
            json_str = response_text[json_start:json_end]
            test_cases_data = json.loads(json_str)
            
            # Validate and format test cases
            formatted_test_cases = []
            for i, tc in enumerate(test_cases_data):
                if isinstance(tc, dict):
                    formatted_tc = {
                        "title": tc.get("title", f"Test Case {i+1}"),
                        "steps": tc.get("steps", ["Step 1: Execute test"]),
                        "expected": tc.get("expected", "Expected result"),
                        "priority": tc.get("priority", "medium"),
                        "type": tc.get("type", "functional"),
                        "story_id": story_id
                    }
                    
                    # Ensure steps is a list
                    if isinstance(formatted_tc["steps"], str):
                        formatted_tc["steps"] = [formatted_tc["steps"]]
                    
                    formatted_test_cases.append(formatted_tc)
            
            return formatted_test_cases if formatted_test_cases else self._create_fallback_test_case(story_id)
            
        except (json.JSONDecodeError, KeyError) as e:
            logger.warning(f"Failed to parse JSON response: {e}. Using fallback parsing.")
            return self._parse_unstructured_response(response_text, story_id)
    
    def _parse_unstructured_response(self, response_text: str, story_id: str) -> List[Dict[str, Any]]:
        """Parse unstructured response when JSON parsing fails."""
        try:
            # Simple heuristic parsing for unstructured text
            lines = response_text.split('\n')
            test_cases = []
            current_case = None
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # Look for test case titles (usually numbered or have keywords)
                if any(keyword in line.lower() for keyword in ['test case', 'scenario', 'test:']):
                    if current_case:
                        test_cases.append(current_case)
                    
                    current_case = {
                        "title": line,
                        "steps": [],
                        "expected": "",
                        "priority": "medium",
                        "type": "functional",
                        "story_id": story_id
                    }
                elif current_case and any(keyword in line.lower() for keyword in ['step', 'action', '1.', '2.', '3.']):
                    current_case["steps"].append(line)
                elif current_case and any(keyword in line.lower() for keyword in ['expected', 'result', 'outcome']):
                    current_case["expected"] = line
                elif current_case and line:
                    # Add as additional step or extend description
                    if not current_case["expected"]:
                        current_case["steps"].append(line)
            
            if current_case:
                test_cases.append(current_case)
            
            # Ensure we have at least one test case
            return test_cases if test_cases else self._create_fallback_test_case(story_id)
            
        except Exception as e:
            logger.error(f"Failed to parse unstructured response: {e}")
            return self._create_fallback_test_case(story_id)
    
    def _create_fallback_test_case(self, story_id: str) -> List[Dict[str, Any]]:
        """Create a fallback test case when parsing fails."""
        return [{
            "title": f"Generated Test Case for Story {story_id[:8]}",
            "steps": [
                "Step 1: Navigate to the application",
                "Step 2: Execute the functionality described in the user story",
                "Step 3: Verify the expected behavior"
            ],
            "expected": "The functionality should work as described in the user story acceptance criteria",
            "priority": "medium",
            "type": "functional",
            "story_id": story_id
        }]
    
    async def check_ollama_health(self) -> Dict[str, Any]:
        """Check if Ollama service is running and accessible."""
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                
                if response.status_code == 200:
                    models = response.json().get('models', [])
                    return {
                        "status": "healthy",
                        "available_models": [model.get('name', 'unknown') for model in models],
                        "default_model": self.default_model
                    }
                else:
                    return {
                        "status": "unhealthy",
                        "error": f"HTTP {response.status_code}"
                    }
                    
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e)
            }
    
    async def get_available_models(self) -> List[Dict[str, Any]]:
        """Get list of available Ollama models."""
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                
                if response.status_code != 200:
                    raise HTTPException(
                        status_code=response.status_code,
                        detail="Failed to fetch Ollama models"
                    )
                
                models_data = response.json().get('models', [])
                
                # Format models for frontend consumption
                models = []
                for model in models_data:
                    models.append({
                        "id": model.get('name', 'unknown'),
                        "name": model.get('name', 'Unknown Model'),
                        "provider": "local",
                        "description": f"Local Ollama model: {model.get('name', 'unknown')}",
                        "enabled": True,
                        "size": model.get('size', 0)
                    })
                
                return models
                
        except Exception as e:
            logger.error(f"Failed to get available models: {e}")
            # Return default model as fallback
            return [{
                "id": self.default_model,
                "name": f"{self.default_model} (Default)",
                "provider": "local", 
                "description": f"Default Ollama model: {self.default_model}",
                "enabled": True,
                "size": 0
            }]

# Global instance
ollama_service = OllamaService()

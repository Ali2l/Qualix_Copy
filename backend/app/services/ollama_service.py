"""
Ollama service for AI test case generation using local LLM models.
Enhanced with AI memory and project context integration.
"""

import httpx
import json
import logging
import os
from typing import Dict, Any, List, Optional
from fastapi import HTTPException
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.services.project_memory_service import ProjectMemoryService
from app.models.project_memory import ProjectMemory, StoryContext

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
        max_tokens: int = 2000,
        memory_service: Optional[ProjectMemoryService] = None,
        tenant_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate test cases for a user story using Ollama with AI memory context.
        
        Args:
            user_story: User story data containing title, description, acceptance criteria
            model: Ollama model to use (defaults to configured default)
            temperature: Generation temperature (0.0-1.0)
            max_tokens: Maximum tokens to generate
            memory_service: Optional memory service for context retrieval
            tenant_id: Tenant ID for memory context
            
        Returns:
            List of generated test cases with enhanced context
        """
        try:
            model_name = model or self.default_model
            
            # Retrieve memory context if available
            context = None
            if memory_service and tenant_id:
                context = await memory_service.get_context_for_generation(
                    story_id=user_story['id'],
                    project_id=user_story.get('project_id', ''),
                    tenant_id=tenant_id
                )
            
            # Create context-aware prompt for test case generation
            prompt = self._create_context_aware_prompt(user_story, context)
            
            # Generate test cases using Ollama
            logger.info(f"Calling Ollama API with model {model_name}")
            response_text = await self._call_ollama_generate(
                model=model_name,
                prompt=prompt,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            logger.info(f"Ollama response received, length: {len(response_text)} chars")
            logger.info(f"Ollama response: {response_text[:500]}...")  # First 500 chars
            
            # Parse the response into structured test cases
            test_cases = self._parse_test_cases_response(response_text, user_story['id'])
            logger.info(f"Parsed {len(test_cases)} test cases from response")
            
            # Update memory with generated test cases if memory service is available
            if memory_service and tenant_id and test_cases:
                await self._update_story_memory(
                    memory_service, user_story, test_cases, tenant_id, context
                )
            
            logger.info(f"Generated {len(test_cases)} test cases for story {user_story['id']} with context confidence: {context.get('confidence_score', 0.0) if context else 0.0:.2f}")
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
    
    def _create_context_aware_prompt(self, user_story: Dict[str, Any], context: Optional[Dict[str, Any]]) -> str:
        """Create a context-aware prompt using AI memory."""
        
        acceptance_criteria = user_story.get('acceptance_criteria', [])
        if isinstance(acceptance_criteria, list) and acceptance_criteria:
            criteria_text = "\n".join([f"- {criterion}" for criterion in acceptance_criteria])
        else:
            criteria_text = "- No specific acceptance criteria provided"
        
        # Base prompt
        prompt = f"""You are a QA expert tasked with generating comprehensive test cases for a user story. You have access to project context and memory to ensure consistency and quality.

**User Story Details:**
Title: {user_story.get('title', 'N/A')}
Description: {user_story.get('description', 'N/A')}
Priority: {user_story.get('priority', 'medium')}
Status: {user_story.get('status', 'todo')}

**Acceptance Criteria:**
{criteria_text}"""

        # Add project context if available
        if context and context.get('project_memory'):
            project_memory = context['project_memory']
            if hasattr(project_memory, 'domain_context'):
                domain_context = project_memory.domain_context
                
                if domain_context.business_rules:
                    prompt += f"\n\n**Project Business Rules:**\n" + "\n".join([f"- {rule}" for rule in domain_context.business_rules])
                
                if domain_context.glossary:
                    prompt += f"\n\n**Project Glossary:**\n" + "\n".join([f"- {term}: {definition}" for term, definition in domain_context.glossary.items()])
                
                if domain_context.technical_stack:
                    prompt += f"\n\n**Technical Stack:** {', '.join(domain_context.technical_stack)}"
                
                if domain_context.compliance_requirements:
                    prompt += f"\n\n**Compliance Requirements:**\n" + "\n".join([f"- {req}" for req in domain_context.compliance_requirements])

        # Add related stories context
        if context and context.get('related_stories'):
            prompt += "\n\n**Related Stories Context:**\n"
            for related in context['related_stories'][:2]:  # Top 2 related
                if hasattr(related, 'generated_test_cases') and related.generated_test_cases:
                    prompt += f"- Related story patterns: Focus on consistency with similar test scenarios\n"

        # Add successful patterns from memory
        if context and context.get('project_memory') and hasattr(context['project_memory'], 'test_case_patterns'):
            patterns = context['project_memory'].test_case_patterns
            if patterns:
                high_confidence_patterns = [p for p in patterns if p.confidence_score > 0.7]
                if high_confidence_patterns:
                    prompt += f"\n\n**Proven Test Patterns (use these approaches):**\n"
                    for pattern in high_confidence_patterns[:3]:  # Top 3 patterns
                        prompt += f"- {pattern.pattern_name}: {pattern.description}\n"

        # Add global patterns if available
        if context and context.get('global_patterns'):
            prompt += f"\n\n**Industry Best Practices:**\n"
            for pattern in context['global_patterns'][:2]:  # Top 2 global patterns
                if hasattr(pattern, 'name') and hasattr(pattern, 'description'):
                    prompt += f"- {pattern.name}: {pattern.description}\n"

        prompt += f"""

**Instructions:**
Generate 3-5 comprehensive test cases that:
1. Follow the project's business rules and terminology
2. Leverage successful patterns from similar stories
3. Cover happy path, edge cases, error handling, and boundary conditions
4. Align with the technical stack and compliance requirements
5. Maintain consistency with the project's testing approach

For each test case, provide:
- A clear, descriptive title using project terminology
- Detailed step-by-step instructions
- Expected results that align with business rules
- Priority level (high/medium/low)

**Output Format:**
Please format your response as a JSON array where each test case follows this structure:
```json
[
  {{
    "title": "Clear, descriptive test case title",
    "steps": [
      "Navigate to the login page",
      "Enter valid username and password", 
      "Click the login button",
      "Verify successful login"
    ],
    "expected": "Clear description of expected outcome",
    "priority": "high|medium|low",
    "type": "functional|boundary|error|integration"
  }}
]
```

**IMPORTANT:** Do NOT include step numbers (like "1.", "Step 1:", etc.) in the steps array. Write steps as plain action descriptions.

Generate the test cases now:"""
        
        return prompt

    def _create_test_case_prompt(self, user_story: Dict[str, Any]) -> str:
        """Create a basic prompt for test case generation (fallback)."""
        return self._create_context_aware_prompt(user_story, None)
    
    def _parse_test_cases_response(self, response_text: str, story_id: str) -> List[Dict[str, Any]]:
        """Parse Ollama response into structured test cases."""
        try:
            # Try to extract JSON from the response - look for both array and object formats
            json_start_array = response_text.find('[')
            json_end_array = response_text.rfind(']') + 1
            json_start_object = response_text.find('{')
            json_end_object = response_text.rfind('}') + 1
            
            json_str = None
            test_cases_data = None
            
            # Try array format first (expected format)
            if json_start_array != -1 and json_end_array > 0:
                json_str = response_text[json_start_array:json_end_array]
                logger.info(f"Found JSON array in response: {json_str[:200]}...")
                test_cases_data = json.loads(json_str)
            # Try object format (fallback)
            elif json_start_object != -1 and json_end_object > 0:
                json_str = response_text[json_start_object:json_end_object]
                logger.info(f"Found JSON object in response: {json_str[:200]}...")
                parsed_obj = json.loads(json_str)
                # Look for test_cases array in the object
                if isinstance(parsed_obj, dict) and 'test_cases' in parsed_obj:
                    test_cases_data = parsed_obj['test_cases']
                    logger.info(f"Extracted test_cases array with {len(test_cases_data)} items")
                else:
                    # Try to convert single object to array
                    test_cases_data = [parsed_obj] if isinstance(parsed_obj, dict) else []
            else:
                logger.warning("No JSON found in response, using fallback parsing")
                return self._parse_unstructured_response(response_text, story_id)
            
            # Validate and format test cases
            formatted_test_cases = []
            logger.info(f"Processing {len(test_cases_data) if test_cases_data else 0} test cases for formatting")
            
            for i, tc in enumerate(test_cases_data or []):
                if isinstance(tc, dict):
                    logger.info(f"Processing test case {i}: {tc}")
                    
                    # Handle different field naming conventions from Ollama
                    title = tc.get("title") or tc.get("description") or tc.get("case_id") or f"Test Case {i+1}"
                    steps = tc.get("steps", [])
                    expected = tc.get("expected") or tc.get("expected_output") or tc.get("expected_result") or "Expected result"
                    
                    # Convert steps to list if it's a string
                    if isinstance(steps, str):
                        steps = [steps]
                    elif not steps:
                        steps = ["Step 1: Execute the test scenario"]
                    
                    formatted_tc = {
                        "title": title,
                        "steps": steps,
                        "expected": expected,
                        "priority": tc.get("priority", "medium"),
                        "type": tc.get("type", "functional"),
                        "story_id": story_id
                    }
                    
                    logger.info(f"Formatted test case: {formatted_tc}")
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
    
    async def _update_story_memory(
        self,
        memory_service: ProjectMemoryService,
        user_story: Dict[str, Any],
        generated_test_cases: List[Dict[str, Any]],
        tenant_id: str,
        context: Optional[Dict[str, Any]]
    ) -> None:
        """Update story memory with generated test cases and context."""
        try:
            story_id = user_story['id']
            project_id = user_story.get('project_id', '')
            
            # Extract test case IDs
            test_case_ids = [f"tc_{story_id}_{i}" for i in range(len(generated_test_cases))]
            
            # Extract key entities from the story (simple keyword extraction)
            story_text = f"{user_story.get('title', '')} {user_story.get('description', '')}"
            key_entities = self._extract_key_entities(story_text)
            
            # Calculate complexity score based on acceptance criteria and description length
            complexity_score = self._calculate_complexity_score(user_story)
            
            # Update story context
            story_updates = {
                "generated_test_cases": test_case_ids,
                "key_entities": key_entities,
                "complexity_score": complexity_score,
                "assumptions_made": self._extract_assumptions_from_context(context) if context else []
            }
            
            await memory_service.update_story_context(
                story_id=story_id,
                project_id=project_id,
                tenant_id=tenant_id,
                updates=story_updates,
                updated_by="ai_system"
            )
            
            # Update project memory statistics
            project_updates = {
                "$inc": {
                    "total_stories_processed": 1,
                    "total_test_cases_generated": len(generated_test_cases)
                }
            }
            
            await memory_service.update_project_memory(
                project_id=project_id,
                tenant_id=tenant_id,
                updates=project_updates,
                updated_by="ai_system"
            )
            
            logger.info(f"Updated memory for story {story_id} with {len(generated_test_cases)} test cases")
            
        except Exception as e:
            logger.error(f"Failed to update story memory: {e}")
            # Don't fail the whole generation if memory update fails
    
    def _extract_key_entities(self, text: str) -> List[str]:
        """Extract key entities from story text (simple keyword extraction)."""
        import re
        
        # Simple entity extraction - look for capitalized words and common domain terms
        words = re.findall(r'\b[A-Z][a-z]+\b', text)
        
        # Add common domain entities
        domain_terms = ['user', 'system', 'application', 'database', 'api', 'interface', 'login', 'account']
        entities = list(set(words + [term for term in domain_terms if term.lower() in text.lower()]))
        
        return entities[:10]  # Limit to top 10 entities
    
    def _calculate_complexity_score(self, user_story: Dict[str, Any]) -> float:
        """Calculate complexity score for a user story."""
        score = 0.0
        
        # Base score from description length
        description = user_story.get('description', '')
        score += min(len(description) / 500.0, 1.0) * 0.3  # Max 0.3 for length
        
        # Score from number of acceptance criteria
        criteria = user_story.get('acceptance_criteria', [])
        if isinstance(criteria, list):
            score += min(len(criteria) / 5.0, 1.0) * 0.4  # Max 0.4 for criteria count
        
        # Score from priority
        priority = user_story.get('priority', 'medium')
        priority_scores = {'low': 0.1, 'medium': 0.2, 'high': 0.3}
        score += priority_scores.get(priority, 0.2)
        
        return min(score, 1.0)  # Cap at 1.0
    
    def _extract_assumptions_from_context(self, context: Dict[str, Any]) -> List[str]:
        """Extract assumptions made during generation based on available context."""
        assumptions = []
        
        if not context or context.get('confidence_score', 0) < 0.5:
            assumptions.append("Limited project context available - using general testing patterns")
        
        if not context.get('project_memory'):
            assumptions.append("No project-specific business rules available")
        
        if not context.get('related_stories'):
            assumptions.append("No similar stories found for pattern matching")
        
        project_memory = context.get('project_memory')
        if project_memory and hasattr(project_memory, 'domain_context'):
            domain_context = project_memory.domain_context
            if not domain_context.technical_stack:
                assumptions.append("Technical stack unknown - using generic test approaches")
        
        return assumptions

    async def generate_project_summary(
        self,
        project_id: str,
        tenant_id: str,
        user_stories: List[Dict[str, Any]],
        memory_service: ProjectMemoryService,
        model: str = None
    ) -> Dict[str, Any]:
        """Generate AI-powered project summary with open questions."""
        try:
            model_name = model or self.default_model
            
            # Get project memory for context
            project_memory = await memory_service.get_project_memory(project_id, tenant_id)
            
            # Create summary generation prompt
            prompt = self._create_summary_prompt(user_stories, project_memory)
            
            # Generate summary using Ollama
            response_text = await self._call_ollama_generate(
                model=model_name,
                prompt=prompt,
                temperature=0.5,  # Lower temperature for more consistent summaries
                max_tokens=1500
            )
            
            # Parse the summary response
            summary_data = self._parse_summary_response(response_text)
            
            # Create project summary in database
            summary = await memory_service.create_project_summary(
                project_id=project_id,
                tenant_id=tenant_id,
                summary_data=summary_data,
                generated_from_stories=[story['id'] for story in user_stories]
            )
            
            logger.info(f"Generated project summary for project {project_id}")
            return summary.model_dump(by_alias=True) if summary else summary_data
            
        except Exception as e:
            logger.error(f"Failed to generate project summary: {e}")
            raise HTTPException(
                status_code=500,
                detail=f"Project summary generation failed: {str(e)}"
            )
    
    def _create_summary_prompt(self, user_stories: List[Dict[str, Any]], project_memory: Optional[ProjectMemory]) -> str:
        """Create enhanced prompt for comprehensive project summary generation."""
        
        # Build detailed user stories context with full information
        stories_detail = []
        for idx, story in enumerate(user_stories[:20], 1):  # Increased to 20 stories
            story_text = f"{idx}. **{story.get('id', 'N/A')}** - {story.get('title', 'Untitled')}\n"
            story_text += f"   Description: {story.get('description', 'No description provided')}\n"
            
            # Add acceptance criteria if available
            if story.get('acceptance_criteria'):
                story_text += f"   Acceptance Criteria: {story.get('acceptance_criteria')}\n"
            
            # Add status and priority for context
            if story.get('status'):
                story_text += f"   Status: {story.get('status')}\n"
            if story.get('priority'):
                story_text += f"   Priority: {story.get('priority')}\n"
            
            stories_detail.append(story_text)
        
        stories_summary = "\n".join(stories_detail)
        
        # Group stories by common themes/features for better analysis
        story_count_info = f"Analyzing {len(user_stories)} user stories"
        if len(user_stories) > 20:
            story_count_info += f" (showing first 20 in detail, {len(user_stories) - 20} additional stories exist)"
        
        prompt = f"""You are an expert Business Analyst and Technical Product Manager tasked with creating a comprehensive, actionable project summary. Your goal is to provide deep insights that help the team understand the project's scope, identify risks, and make informed decisions.

# PROJECT CONTEXT
{story_count_info}

# USER STORIES ANALYSIS
{stories_summary}
"""
        
        # Add rich project context if available
        if project_memory and hasattr(project_memory, 'domain_context'):
            domain_context = project_memory.domain_context
            prompt += "\n# EXISTING PROJECT KNOWLEDGE\n"
            
            if domain_context.business_rules:
                prompt += "**Business Rules:**\n" + "\n".join([f"- {rule}" for rule in domain_context.business_rules]) + "\n\n"
            
            if domain_context.technical_stack:
                prompt += f"**Technical Stack:** {', '.join(domain_context.technical_stack)}\n\n"
            
            if domain_context.compliance_requirements:
                prompt += "**Compliance Requirements:**\n" + "\n".join([f"- {req}" for req in domain_context.compliance_requirements]) + "\n\n"
            
            if domain_context.stakeholders:
                prompt += f"**Key Stakeholders:** {', '.join(domain_context.stakeholders)}\n\n"
        
        prompt += """
# YOUR TASK
Analyze the user stories comprehensively and create a professional project summary that includes:

## 1. PROJECT OVERVIEW
- Provide a clear, concise high-level description of what this project accomplishes
- Identify the primary problem being solved
- Describe the target users/audience

## 2. KEY FEATURES & CAPABILITIES
- List 5-8 major features derived from the user stories
- Prioritize features by business impact
- Group related features together
- Be specific and actionable

## 3. BUSINESS CONTEXT & VALUE
- Explain the business objectives and expected outcomes
- Identify the value proposition for users and stakeholders
- Note any competitive advantages or unique selling points
- Consider ROI and business impact

## 4. TECHNICAL APPROACH & ARCHITECTURE
- Infer the technical architecture from the stories
- Identify required integrations, APIs, or third-party services
- Note data handling and storage requirements
- Highlight scalability and performance considerations
- Mention security and compliance aspects

## 5. OPEN QUESTIONS & RISKS
Identify critical gaps requiring clarification in these categories:

**Requirements Questions (high priority first):**
- Missing or unclear functional requirements
- Ambiguous user stories that need refinement
- Conflicting requirements between stories
- Undefined business rules or validation logic

**Technical Questions (high priority first):**
- Unclear technical implementation details
- Missing non-functional requirements (performance, security, scalability)
- Integration points that need specification
- Technology choices that need validation

**Edge Cases & Error Scenarios (high priority first):**
- Unhandled error conditions
- Missing validation rules
- Potential security vulnerabilities
- Scalability concerns
- Data consistency and integrity questions

## 6. CONFIDENCE ASSESSMENT
Provide a confidence score (0.0 to 1.0) based on:
- Clarity and completeness of user stories (40%)
- Consistency across stories (30%)
- Presence of acceptance criteria (20%)
- Technical feasibility (10%)

# OUTPUT FORMAT
Respond ONLY with valid JSON in this exact structure:

```json
{
  "title": "Concise project name (2-5 words)",
  "overview": "2-3 sentence project overview focusing on problem, solution, and impact",
  "key_features": [
    "Feature 1: Clear description",
    "Feature 2: Clear description",
    "Feature 3: Clear description"
  ],
  "business_context": "1-2 paragraph explanation of business objectives, target users, and expected value",
  "technical_details": {
    "architecture": "Description of technical architecture and approach",
    "stack": "Technology stack summary",
    "integrations": "Third-party integrations and APIs",
    "data_handling": "Data storage and processing approach",
    "security": "Security and compliance considerations"
  },
  "open_questions": [
    {
      "category": "requirements",
      "question": "Specific, actionable question",
      "priority": "high"
    },
    {
      "category": "technical",
      "question": "Specific, actionable question",
      "priority": "medium"
    },
    {
      "category": "edge_cases",
      "question": "Specific, actionable question",
      "priority": "low"
    }
  ],
  "confidence_score": 0.75
}
```

# IMPORTANT GUIDELINES
- Be specific and actionable - avoid generic statements
- Focus on insights derived from actual user stories, not assumptions
- Prioritize open questions by business impact
- If information is missing from stories, mark it as an open question rather than making assumptions
- Keep language professional and concise
- Ensure JSON is valid and properly formatted

Generate the comprehensive project summary now:"""
        
        return prompt
    
    def _parse_summary_response(self, response_text: str) -> Dict[str, Any]:
        """Parse project summary response."""
        try:
            # Try to extract JSON from response
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            
            if json_start != -1 and json_end > 0:
                json_str = response_text[json_start:json_end]
                summary_data = json.loads(json_str)
                
                # Normalize the response to match expected format
                summary_data = self._normalize_summary_data(summary_data)
                return summary_data
            
            # Fallback to structured parsing if JSON fails
            return self._create_fallback_summary()
            
        except (json.JSONDecodeError, KeyError) as e:
            logger.warning(f"Failed to parse summary JSON: {e}, using fallback")
            return self._create_fallback_summary()
    
    def _normalize_summary_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize AI response to match ProjectSummary model format."""
        # Handle open_questions format
        if 'open_questions' in data:
            # If it's already in correct format, keep it
            if isinstance(data['open_questions'], list) and len(data['open_questions']) > 0:
                if isinstance(data['open_questions'][0], dict):
                    # Already correct format
                    pass
                elif isinstance(data['open_questions'][0], str):
                    # Convert string array to proper format
                    data['open_questions'] = [
                        {
                            "category": "requirements",
                            "question": q,
                            "priority": "medium"
                        }
                        for q in data['open_questions']
                    ]
        
        # Handle technical_questions if present (merge into open_questions)
        if 'technical_questions' in data:
            tech_questions = data.pop('technical_questions', [])
            if isinstance(tech_questions, list):
                for q in tech_questions:
                    if isinstance(q, str):
                        data.setdefault('open_questions', []).append({
                            "category": "technical",
                            "question": q,
                            "priority": "medium"
                        })
        
        # Ensure technical_details is a dict
        if 'technical_details' in data and isinstance(data['technical_details'], dict):
            # Flatten nested structures if needed
            tech_details = {}
            for key, value in data['technical_details'].items():
                if isinstance(value, str):
                    tech_details[key] = value
                else:
                    tech_details[key] = str(value)
            data['technical_details'] = tech_details
        
        return data
    
    def _create_fallback_summary(self) -> Dict[str, Any]:
        """Create fallback summary when parsing fails."""
        return {
            "title": "Generated Project Summary",
            "overview": "This project contains multiple user stories and features that need comprehensive testing coverage.",
            "key_features": ["User story management", "Test case generation", "Quality assurance"],
            "business_context": "Improving software quality and testing efficiency",
            "technical_details": {"architecture": "Modern web application", "stack": "Full-stack development"},
            "open_questions": [
                {"category": "requirements", "question": "Need clarification on specific business requirements", "priority": "high"},
                {"category": "technical", "question": "Technical implementation details need review", "priority": "medium"}
            ],
            "confidence_score": 0.3
        }

# Global instance
ollama_service = OllamaService()

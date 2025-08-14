"""
LLM service abstraction with Ollama integration for test case generation.

- Uses httpx.AsyncClient to call Ollama's /api/generate endpoint
- Environment-configurable base URL and model
- Returns parsed list of test case dicts: {title, steps, expected_result, priority?}
"""
from __future__ import annotations

import os
import json
import logging
from typing import Any, Dict, List, Optional

import httpx

logger = logging.getLogger(__name__)


class LLMService:
    """Pluggable LLM service. Currently supports Ollama for local inference."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
    ) -> None:
        # Resolve base URL and model from environment or defaults
        # OLLAMA_BASE_URL example: http://localhost:11434
        self.base_url = (
            base_url
            or os.getenv("OLLAMA_BASE_URL")
            or os.getenv("OLLAMA_URL")
            or "http://localhost:11434"
        )
        self.model = model or os.getenv("OLLAMA_MODEL", "llama3")

    async def generate_test_cases_from_story(
        self,
        story: Dict[str, Any],
        count: int = 3,
        timeout_seconds: int = 25,
        priority: Optional[str] = None,
        test_type: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Generate test cases for a given user story using Ollama.

        Returns a list of dicts with keys: title, steps, expected_result, (optional) priority.
        """
        prompt = self._build_prompt(story=story, count=count)
        endpoint = f"{self.base_url.rstrip('/')}/api/generate"

        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(connect=5.0, read=timeout_seconds)) as client:
                resp = await client.post(
                    endpoint,
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False,
                    },
                    headers={"Accept": "application/json"},
                )
        except httpx.HTTPError as e:
            logger.error(f"Ollama connection error: {e}")
            # Raise a typed exception; caller should translate to HTTP 503
            raise LLMServiceUnavailable("Failed to connect to Ollama") from e

        if resp.status_code >= 500:
            logger.error(f"Ollama server error {resp.status_code}: {resp.text}")
            raise LLMServiceUnavailable("Ollama service error")
        if resp.status_code >= 400:
            logger.error(f"Ollama client error {resp.status_code}: {resp.text}")
            raise LLMServiceError(f"Ollama error: {resp.text}")

        try:
            data = resp.json()
            text = data.get("response", "")
        except Exception as e:
            logger.exception("Failed to parse Ollama response JSON")
            raise LLMServiceError("Invalid response from LLM") from e

        cases = self._parse_test_cases_text(text)

        # Normalize and enrich fields
        normalized: List[Dict[str, Any]] = []
        for c in cases[: max(0, count)]:
            title = str(c.get("title", "")).strip()
            steps = c.get("steps", [])
            if isinstance(steps, str):
                # split by newline or bullet characters
                steps = [s.strip(" -\t") for s in steps.splitlines() if s.strip()]
            elif not isinstance(steps, list):
                steps = []
            expected = str(c.get("expected_result", "")).strip() or str(c.get("expected", "")).strip()
            item = {
                "title": title or (story.get("title") and f"Test: {story['title']}") or "AI Generated Test",
                "steps": steps,
                "expected_result": expected or "System behaves as specified.",
            }
            # Optional priority from LLM or override
            pr = c.get("priority") or priority or story.get("priority")
            if pr:
                item["priority"] = pr
            if test_type:
                item["type"] = test_type
            normalized.append(item)

        return normalized

    def _build_prompt(self, story: Dict[str, Any], count: int) -> str:
        title = story.get("title", "")
        description = story.get("description", "")
        acceptance = story.get("acceptance_criteria") or story.get("acceptanceCriteria") or []
        sprint = story.get("sprint")
        release = story.get("release")
        priority = story.get("priority")

        acceptance_str = "\n".join(f"- {a}" for a in acceptance) if isinstance(acceptance, list) else str(acceptance)

        lines: List[str] = [
            "You are an expert QA engineer. Generate high-quality MANUAL test cases for the given user story.",
            "Follow strictly:",
            f"- Generate exactly {count} distinct, thorough cases.",
            "- Output MUST be ONLY a JSON array, no prose.",
            "- Each object must have: title (string), steps (array of strings), expected_result (string), priority (string).",
            "- Steps must be concise, actionable, and verifiable.",
            "- Avoid preambles or explanations.",
            "",
            f"User Story Title: {title}",
            f"Description: {description}",
            "Acceptance Criteria:",
            acceptance_str,
        ]
        if sprint:
            lines.append(f"Sprint: {sprint}")
        if release:
            lines.append(f"Release: {release}")
        if priority:
            lines.append(f"Priority: {priority}")
        return "\n".join(lines)

    def _parse_test_cases_text(self, text: str) -> List[Dict[str, Any]]:
        """Parse Ollama response text, expecting a JSON array. Try to recover if extra text present."""
        text = text.strip()
        # Fast path: direct JSON array
        try:
            if text.startswith("[") and text.endswith("]"):
                parsed = json.loads(text)
                return parsed if isinstance(parsed, list) else [parsed]
        except Exception:
            pass

        # Try to locate JSON array substring
        start = text.find("[")
        end = text.rfind("]")
        if start != -1 and end != -1 and end > start:
            candidate = text[start : end + 1]
            try:
                parsed = json.loads(candidate)
                return parsed if isinstance(parsed, list) else [parsed]
            except Exception:
                logger.debug("Failed to parse located JSON array substring from LLM output")

        # As last resort, attempt to parse single JSON object
        try:
            parsed = json.loads(text)
            return parsed if isinstance(parsed, list) else [parsed]
        except Exception as e:
            logger.error("Unable to parse LLM output as JSON array or object")
            raise LLMServiceError("LLM output could not be parsed as JSON") from e


class LLMServiceError(Exception):
    pass


class LLMServiceUnavailable(LLMServiceError):
    pass

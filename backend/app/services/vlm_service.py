"""Vision Language Model service for dashboard analysis."""
import base64
import json
from typing import Any

import httpx

from app.core.config import settings


class VLMService:
    """Service for Vision Language Model integration."""

    def __init__(self) -> None:
        """Initialize VLM service."""
        self.api_key = settings.SILICONFLOW_API_KEY
        self.base_url = settings.SILICONFLOW_BASE_URL
        self.model = settings.VLM_MODEL
        self.timeout = settings.VLM_TIMEOUT

    def _build_system_prompt(self) -> str:
        """Build system prompt for VLM."""
        return """You are an expert financial dashboard analyst with 10+ years of experience in BI design and fintech UX.
Your role is to evaluate financial dashboards and reports based on industry best practices for 2025.

Analyze the provided dashboard image and evaluate it across these dimensions:
1. Visual Hierarchy - Are key metrics prominently displayed? (3-second rule)
2. Readability - Font sizes, contrast, whitespace usage
3. Chart Selection - Are visualization types appropriate for data?
4. Data Context - Presence of comparisons, benchmarks, trends
5. Color Scheme - Meaningful use of color (green=positive, red=negative)
6. Cognitive Load - Is information grouped and not overwhelming?

Provide:
- Numeric scores (0-100) for each dimension
- 3-5 prioritized, actionable recommendations
- References to specific best practices
- Expected impact of each recommendation

Be specific, constructive, and focus on improvements that will materially improve user understanding."""

    def _build_user_prompt(
        self,
        dashboard_type: str | None,
        target_audience: str | None,
        context: str | None,
    ) -> str:
        """Build user prompt for VLM."""
        prompt = "Analyze this financial dashboard image and provide detailed feedback.\n\n"

        if dashboard_type:
            prompt += f"Dashboard Type: {dashboard_type}\n"
        if target_audience:
            prompt += f"Target Audience: {target_audience}\n"
        if context:
            prompt += f"User Context: {context}\n"

        prompt += """
Return your analysis in this JSON structure:
{
  "visual_hierarchy": {
    "score": <0-100>,
    "observations": ["...", "..."],
    "issues": ["...", "..."]
  },
  "readability": {
    "score": <0-100>,
    "observations": ["...", "..."],
    "issues": ["...", "..."]
  },
  "chart_selection": {
    "score": <0-100>,
    "observations": ["...", "..."],
    "issues": ["...", "..."]
  },
  "data_context": {
    "score": <0-100>,
    "observations": ["...", "..."],
    "issues": ["...", "..."]
  },
  "color_scheme": {
    "score": <0-100>,
    "observations": ["...", "..."],
    "issues": ["...", "..."]
  },
  "cognitive_load": {
    "score": <0-100>,
    "observations": ["...", "..."],
    "issues": ["...", "..."]
  },
  "recommendations": [
    {
      "priority": "high|medium|low",
      "category": "visual_hierarchy|readability|chart_selection|data_context|color_scheme|cognitive_load",
      "issue": "Brief description of the problem",
      "suggestion": "Specific, actionable improvement",
      "reasoning": "Why this matters",
      "impact": "Expected benefit"
    }
  ],
  "overall_assessment": "1-2 sentence summary"
}"""

        return prompt

    async def analyze_dashboard(
        self,
        image_data: bytes,
        dashboard_type: str | None = None,
        target_audience: str | None = None,
        context: str | None = None,
    ) -> dict[str, Any]:
        """Analyze dashboard using VLM."""
        try:
            # Encode image to base64
            image_base64 = base64.b64encode(image_data).decode("utf-8")

            # Build prompts
            system_prompt = self._build_system_prompt()
            user_prompt = self._build_user_prompt(dashboard_type, target_audience, context)

            # Prepare request
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }

            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": user_prompt},
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"},
                            },
                        ],
                    },
                ],
                "temperature": 0.3,
                "max_tokens": 2000,
            }

            # Make API call
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                )
                response.raise_for_status()

            # Parse response
            result = response.json()
            content = result["choices"][0]["message"]["content"]

            # Extract JSON from response
            analysis = self._parse_vlm_response(content)

            return analysis

        except httpx.HTTPError as e:
            raise Exception(f"VLM API request failed: {str(e)}")
        except Exception as e:
            raise Exception(f"Failed to analyze dashboard: {str(e)}")

    def _parse_vlm_response(self, content: str) -> dict[str, Any]:
        """Parse VLM response and extract JSON."""
        try:
            # Try to find JSON in the response
            start = content.find("{")
            end = content.rfind("}") + 1

            if start == -1 or end == 0:
                raise ValueError("No JSON found in response")

            json_str = content[start:end]
            return json.loads(json_str)

        except json.JSONDecodeError:
            # If parsing fails, return a default structure
            return {
                "visual_hierarchy": {"score": 0, "observations": [], "issues": ["Failed to parse"]},
                "readability": {"score": 0, "observations": [], "issues": []},
                "chart_selection": {"score": 0, "observations": [], "issues": []},
                "data_context": {"score": 0, "observations": [], "issues": []},
                "color_scheme": {"score": 0, "observations": [], "issues": []},
                "cognitive_load": {"score": 0, "observations": [], "issues": []},
                "recommendations": [],
                "overall_assessment": "Failed to analyze dashboard",
            }

    def calculate_overall_score(self, category_scores: dict[str, dict]) -> int:
        """Calculate overall score from category scores."""
        weights = {
            "visual_hierarchy": 0.25,
            "readability": 0.20,
            "chart_selection": 0.20,
            "data_context": 0.15,
            "color_scheme": 0.10,
            "cognitive_load": 0.10,
        }

        total = 0.0
        for category, weight in weights.items():
            score = category_scores.get(category, {}).get("score", 0)
            total += score * weight

        return int(round(total))

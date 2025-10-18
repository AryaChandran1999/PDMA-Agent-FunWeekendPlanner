import json
from typing import Dict, List, Any, Optional
from datetime import datetime
from pydantic import BaseModel, ValidationError, Field
from llm_utils import call_llm
from rich.console import Console
import logging

console = Console()
logger = logging.getLogger("perception")

class PerceptionOutput(BaseModel):
    location: str
    budget: Optional[Dict[str, Any]] = None
    activity_preferences: List[str] = Field(default_factory=list)
    time_constraints: Optional[Dict[str, Optional[str]]] = None
    group_size: Optional[int] = None
    special_requirements: List[str] = Field(default_factory=list)
    raw_input: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)

async def extract_facts(user_input: str) -> PerceptionOutput:
    prompt = f"""You are an expert at extracting structured information from user input. Extract relevant details and format them as JSON.

Input: {user_input}

Instructions:
Return a JSON response that EXACTLY matches this structure (replace the example values with extracted information):
{{
    "location": "Bangalore",
    "budget": {{
        "amount": 3000,
        "currency": "inr"
    }},
    "activity_preferences": ["adventure"],
    "time_constraints": {{
        "day": "weekend",
        "time": "any",
        "duration": "full day"
    }},
    "group_size": null,
    "special_requirements": [],
    "raw_input": "{user_input}"
}}

Rules:
- The JSON structure must match EXACTLY
- Use null for missing information, except for location which must be present
- All amounts should be numbers, not strings
- Lists can be empty but must exist
- Ensure all JSON is properly formatted and quoted
- Currency should be in lowercase (e.g., "inr", "usd")
- Include the raw input exactly as provided

Return ONLY the JSON, no other text or explanations."""
    try:
        result = await call_llm(prompt)
        console.print(f"[blue]LLM Response:[/blue]\n{result}")
        logger.info(f"LLM Response: {result}")
        try:
            json_data = json.loads(result)
            console.print(f"[blue]Parsed JSON:[/blue]\n{json_data}")
        except json.JSONDecodeError as e:
            logger.error(f"JSON Parse Error: {str(e)}")
            return PerceptionOutput(location="", raw_input=user_input)
        try:
            perception_output = PerceptionOutput.model_validate(json_data)
            console.print(f"[green]Perception extracted successfully:[/green]\n{perception_output}")
            return perception_output
        except ValidationError as e:
            logger.error(f"Validation Error: {str(e)}")
            return PerceptionOutput(location="", raw_input=user_input)
    except Exception as e:
        logger.error(f"Perception extraction failed: {str(e)}")
        return PerceptionOutput(location="", raw_input=user_input)

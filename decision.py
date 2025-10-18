from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, ValidationError
from llm_utils import call_llm
from rich.console import Console
import logging

# Configure logging to only show WARNING and CRITICAL
logging.basicConfig(level=logging.WARNING)
console = Console()
logger = logging.getLogger("decision")

class Decision(BaseModel):
    activity_name: str
    location: str
    details: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.now)

async def decide(facts: Dict[str, Any], memory: Dict[str, Any]) -> Decision:
    prompt = f"""You are an expert activity planner. Based on the provided facts and memory, select the best activity and provide details on location, provider and other relevant information.

Facts: {facts}
Memory: {memory}

Return your answer as JSON ONLY in this format:
{{
    "activity_name": "name of the activity",
    "location": "activity venue or place",
    "details": {{}}
}}
Rules:
- The JSON structure must match EXACTLY.
- Use null for provider if unknown.
- Put additional summary info (such as time, cost, notes) in the 'details' dictionary.
- Return ONLY the JSON. Do not return any explanation or extra text.
"""
    result = await call_llm(prompt)
    try:
        decision = Decision.model_validate_json(result)
        console.print(f"[yellow]Decision made:[/yellow] {decision}")
        return decision
    except ValidationError:
        console.print("[bold red]Decision failed, returning default[/bold red]")
        logger.warning("Decision failed: Could not validate LLM output")
        return Decision(activity_name="Unknown Activity", location="Unknown Location", details={"error": "Could not parse LLM output."})

import json
from pydantic import BaseModel, ValidationError
from llm_utils import call_llm
from decision import Decision
from rich.console import Console
import logging

# Configure logging to only show WARNING and CRITICAL
logging.basicConfig(level=logging.WARNING)
console = Console()
logger = logging.getLogger("action")

class PlanSummary(BaseModel):
    summary: str

async def act(decision: Decision) -> PlanSummary:
    prompt = """You are an expert activity planner. Write a full, clear, readable summary of the action plan for the following decision.

Decision: {decision}

Instructions:
- Include activity name, location/venue, provider (if any), schedule/timeline, weather conditions, requirements or checklist, any backup plans, estimated costs, and important notes or advice.
- Return a JSON object in EXACTLY this format:
{{
    "summary": "your complete summary here"
}}

Rules:
- The JSON object must be properly quoted and match exactly the format above.
- 'summary' should include all relevant info as readable text (do not use separate keys for details).
- Do not return any text except this JSON object.
"""
    try:
        decision_data = decision.model_dump() if hasattr(decision, "model_dump") else decision
        result = await call_llm(prompt.format(decision=json.dumps(decision_data, default=str)))
        plan_summary = PlanSummary.model_validate_json(result)
        return plan_summary
    except ValidationError:
        console.print("[bold red]Plan summary failed, returning default[/bold red]")
        return PlanSummary(summary="Unable to form a summary. Please review the decision structure.")

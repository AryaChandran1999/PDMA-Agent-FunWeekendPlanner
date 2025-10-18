import json
from pydantic import BaseModel, ValidationError
from llm_utils import call_llm
from rich.console import Console
import logging

console = Console()
logger = logging.getLogger("evaluate")

class Evaluation(BaseModel):
    valid: bool

async def evaluate(response_obj) -> Evaluation:
    if hasattr(response_obj, 'model_dump_json'):
        structured_json = response_obj.model_dump_json()
    elif hasattr(response_obj, 'model_dump'):
        structured_json = json.dumps(response_obj.model_dump(), default=str)
    elif isinstance(response_obj, dict):
        structured_json = json.dumps(response_obj, default=str)
    else:
        raise ValueError("Response object must be a Pydantic model or dict.")

    prompt = f"""You are an expert activity planner evaluator.
Given the following response JSON (it could be a decision or a full action plan):

Response: {structured_json}

Instructions:
- If the response is suitable for the user and complete, return ONLY: {{"valid": true}}
- If it is unsuitable, incomplete, or problematic, return ONLY: {{"valid": false}}

Rules:
- Only return valid JSON with the 'valid' field set to true or false, nothing else.
- Do not include explanation or extra fields.
"""
    result = await call_llm(prompt)
    try:
        evaluation = Evaluation.model_validate_json(result)
        console.print(f"[magenta]Evaluation result:[/magenta] {evaluation}")
        logger.info(f"Evaluation result: {evaluation}")
        return evaluation
    except ValidationError:
        console.print("[bold red]Evaluation failed, returning invalid[/bold red]")
        logger.error("Evaluation failed, returning invalid")
        return Evaluation(valid=False)

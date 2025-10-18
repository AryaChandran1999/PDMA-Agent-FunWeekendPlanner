import os
import logging
from dotenv import load_dotenv
from google import genai

import asyncio

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY environment variable not set")

client = genai.Client(api_key=api_key)

# Configure logging to only show WARNING and CRITICAL
logging.basicConfig(
    level=logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("llm_utils")

async def call_llm(prompt: str, model_name="gemini-2.0-flash", timeout=20) -> str:
    if not prompt or not isinstance(prompt, str):
        raise ValueError("Prompt must be a non-empty string")
    try:
        loop = asyncio.get_event_loop()
        response = await asyncio.wait_for(
            loop.run_in_executor(
                None,
                lambda: client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
            ),
            timeout=timeout
        )
        logger.info(f"LLM response: {response}")
        output = getattr(response, "text", None)
        if output is None and hasattr(response, "candidates") and len(response.candidates) > 0:
            output = getattr(response.candidates[0], "text", "")
        if not output or not output.strip():
            return "Error: Empty response from Gemini"
            
        # Clean up markdown formatting if present
        output = output.strip()
        if output.startswith("```") and output.endswith("```"):
            # Extract content between triple backticks
            lines = output.split('\n')
            if len(lines) > 2:  # Has at least opening, content, and closing
                # Remove first and last lines (```json and ```)
                output = '\n'.join(lines[1:-1])
        
        # Remove any "json" language identifier if present
        if output.startswith("json"):
            output = output[4:].strip()
            
        return output
    except Exception as e:
        logger.error(f"LLM ERROR: {e}")
        return f"Error: {e}"

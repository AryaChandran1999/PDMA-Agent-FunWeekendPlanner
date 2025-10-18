import os
import json
import asyncio
import logging
from dotenv import load_dotenv
from llm_utils import call_llm
from perception import extract_facts
from memory import Memory
from decision import decide
from action import act
from evaluate import evaluate
from rich.console import Console
from rich.panel import Panel
from pydantic import BaseModel

console = Console()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("main")

# --- Utility to extract first JSON block from LLM output ---
def extract_first_json_block(text):
    stack = []
    start_idx = None
    for i, ch in enumerate(text):
        if ch == '{':
            if not stack:
                start_idx = i
            stack.append(ch)
        elif ch == '}':
            if stack:
                stack.pop()
                if not stack and start_idx is not None:
                    return text[start_idx:i + 1]
    return None

# --- Memory facts example ---
built_in_facts = [
    "I cannot run because of a physical injury.",
    "I am allergic to seafood.",
    # Add more static personal facts as needed
]

# --- LLM-driven orchestrator ---
async def llm_agent_planner():
    console.print("\n[bold cyan]Ready for an awesome weekend? Just tell me where you are, how much you want to spend, and what kind of fun you're after — I'll handle everything else![/bold cyan]\n")
    user_in = input("→ ")

    # Build up static memory format for the agent (as a dict)
    memory = Memory()
    for fact in built_in_facts:
        memory.store_fact(fact)

    # The LLM will use this system prompt to reason which function to call
    system_prompt = f"""
    You are an expert weekend planning agent. You use structured reasoning and call tools to plan the perfect weekend for the user.

    # Function Calling Protocol (STRICT)

    - Each response MUST be one of:
        1. FUNCTION_CALL: {{"name": "<function_name>", "args": {{...}}}}
        2. FINAL_ANSWER: {{"answer": "<string>"}}
    - FUNCTION_CALL is used ONLY to invoke a tool for the next step, NEVER for your final answer.
    - FINAL_ANSWER is used ONLY when the plan is complete—never call more tools after it.
    - The response must start with FUNCTION_CALL: or FINAL_ANSWER:. No code blocks, markdown, explanations, or preambles.
    - The output must be valid, parsable JSON. Never use Python object notation, never use MemoryItem(…), datetime.datetime(…), or any class/type names.
    - For the "memory" argument in any FUNCTION_CALL, ALWAYS pass a JSON list of plaintext facts, e.g. ["fact1", "fact2"]. Do not output Python objects, do not use {memory.facts} or any curly braces/objects/arrays except standard JSON.
    - DO NOT include 'User:' or 'Assistant:' or any human A.I. role.

    # Available Tools
    - extract_facts(user_input: str): Extract structured facts from the user input.
    - decide(facts: dict, memory: list): Decide on the best activity, using facts and memory as context. "memory" must always be a JSON array of plain strings.
    - act(decision: dict): Write a detailed, user-ready plan.
    - evaluate(obj: dict): Validate suitability, always returning a JSON with {{ "valid": true/false }}.

    # Reasoning and Execution Flow
    - Start with extract_facts.
    - Use outputs from each tool in the next step.
    - Use memory when needed and always as a JSON list of strings.
    - Validate outputs before proceeding; call evaluate if appropriate.
    - Stop and provide FINAL_ANSWER only when the plan is complete.
    - If a field is not known, use null, never nonstandard tokens.

    # DO NOT
    - DO NOT output code blocks (no ``````)
    - DO NOT output any object like MemoryItem(…), datetime.datetime(…), or any non-JSON Python notation.
    - DO NOT output explanations or markdown.
    - DO NOT output role prefixes or commentary.

    # Process Example
    FUNCTION_CALL: {{"name": "extract_facts", "args": {{"user_input": "Plan a relaxing weekend in Goa with a budget of 6000"}}}}
    FUNCTION_CALL: {{"name": "decide", "args": {{"facts": {{"location": "Goa", ...}}, "memory": ["I cannot run because of a physical injury."]}}}}
    FUNCTION_CALL: {{"name": "evaluate", "args": {{"obj": {{...}}}}}}
    FUNCTION_CALL: {{"name": "act", "args": {{"decision": {{...}}}}}}
    FUNCTION_CALL: {{"name": "evaluate", "args": {{"obj": {{...}}}}}}
    FINAL_ANSWER: {{"answer": "Your complete weekend plan is..."}}

    # Now solve for:
    User Input: "{user_in}"
    """

    prompt = system_prompt
    last_outputs = {}

    while True:
        # Use LLM to reason next step, get output
        llm_text = await call_llm(prompt)
        console.print(f"[yellow]LLM Agent Output:[/yellow] {llm_text}")

        if llm_text.startswith("FINAL_ANSWER"):
            json_str = extract_first_json_block(llm_text[len("FINAL_ANSWER:"):])
            if not json_str:
                console.print("[red]No valid JSON in FINAL_ANSWER.[/red]")
                return
            data = json.loads(json_str)
            answer = data.get("answer", "No answer found")
            console.print(Panel(f"Your Plan:\n{answer}", border_style="green"))
            return

        elif llm_text.startswith("FUNCTION_CALL"):
            json_str = extract_first_json_block(llm_text[len("FUNCTION_CALL:"):])
            if not json_str:
                console.print("[red]No valid JSON in FUNCTION_CALL.[/red]")
                prompt += "\nUser: Please respond with valid JSON."
                continue
            call = json.loads(json_str)
            function_name = call["name"]
            args = call.get("args", {})

            # Call the tool
            if function_name == "extract_facts":
                result = await extract_facts(args["user_input"])
                out = result.model_dump() if isinstance(result, BaseModel) else dict(result)

            elif function_name == "decide":
                facts = args.get("facts") or last_outputs.get("facts")
                mem = [f.content for f in memory.facts]
                decision_result = await decide(facts, mem)
                out = decision_result.model_dump() if isinstance(decision_result, BaseModel) else dict(decision_result)

            elif function_name == "evaluate":
                obj = args.get("obj") or last_outputs.get("decision") or last_outputs.get("plan")
                eval_result = await evaluate(obj)
                out = eval_result.model_dump() if isinstance(eval_result, BaseModel) else dict(eval_result)

            elif function_name == "act":
                dec = args.get("decision") or last_outputs.get("decision")
                # Make sure act always gets a dict, not a model
                if isinstance(dec, BaseModel):
                    dec = dec.model_dump()
                act_result = await act(dec)
                out = act_result.model_dump() if isinstance(act_result, BaseModel) else dict(act_result)

            else:
                console.print(f"[red]Unknown function requested: {function_name}[/red]")
                prompt += "\nUser: That function is not available."
                continue

            # Store output by last function called for use in future steps
            last_outputs[function_name.replace("extract_facts","facts")] = out
            console.print(f"[cyan]Tool '{function_name}' called. Result:[/cyan]\n{json.dumps(out, indent=2, default=str)}")
            # Feed back to agent prompt for continuity (simulate the observed Python tool-calling pattern)
            prompt += f"\nFunction {function_name} returned: {json.dumps(out,default=str)}\n"

        else:
            console.print("[red]Invalid LLM agent output. Must start with FUNCTION_CALL or FINAL_ANSWER.[/red]")
            prompt += "\nUser: Please respond with FUNCTION_CALL or FINAL_ANSWER JSON only."

if __name__ == '__main__':
    asyncio.run(llm_agent_planner())

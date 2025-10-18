import json
from typing import List
from datetime import datetime
from pydantic import BaseModel, Field, ValidationError
from llm_utils import call_llm
from rich.console import Console
import logging

console = Console()
logger = logging.getLogger("memory")

class MemoryItem(BaseModel):
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    type: str = "fact"

class MemoryRecall(BaseModel):
    relevant_facts: List[str] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=datetime.now)

class Memory:
    def __init__(self):
        self.facts: List[MemoryItem] = []

    def store_fact(self, fact: str):
        self.facts.append(MemoryItem(content=fact))
        console.print(f"[blue]Stored new fact:[/blue] {fact}")
        logger.info(f"Stored fact: {fact}")

    async def recall(self, query: str) -> MemoryRecall:
        prompt = f"""You are an expert memory system. Analyze the following query and memory to extract relevant information.

Query: {query}

Memory Contents:
{[f.content for f in self.facts]}

Instructions:
1. Analyze the memory contents
2. Return a JSON response in the EXACT following format:
{{
    "relevant_facts": [
        "specific fact string"
    ]
}}

Rules:
- The JSON structure must match EXACTLY
- Do not add any additional fields
- Each fact must be relevant to the query
- Ensure all JSON is properly formatted and quoted

Return ONLY the JSON, no other text."""
        try:
            result = await call_llm(prompt)
            memory_recall = MemoryRecall.model_validate_json(result)
            console.print(f"[cyan]Memory recall:[/cyan] {memory_recall}")
            logger.info(f"Memory recall: {memory_recall}")
            return memory_recall
        except ValidationError:
            console.print("[bold red]Memory recall failed, returning default[/bold red]")
            logger.error("Memory recall failed, returning default")
            return MemoryRecall()

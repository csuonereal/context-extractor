"""
it does the same job as regex_rules.py but uses the AI for things without a fixed shape
"""

import os
import ollama
from backend.schemas import Entity, Entities

SUPER_MEGA_HYPER_INTELLIGENT_MODEL_XXX = os.getenv("OLLAMA_MODEL", "qwen3.5:9b")

SYSTEM_PROMPT = (
    "You extract personal and sensitive information from text. "
    "Find names, addresses, company names and other private details. "
    "Return each value exactly as it appears in the text, character for character. "
    "Do not invent values. If nothing is found, return an empty list."
)


def find_llm_entities(text: str) -> list[Entity]:
    res = ollama.chat(
        model=SUPER_MEGA_HYPER_INTELLIGENT_MODEL_XXX,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
        format=Entities.model_json_schema(),
        think=False,  # no need for reasoning
        options={"temperature": 0},  # always picks the most likely token
    )
    to_be_returned = Entities.model_validate_json(res.message.content).entities
    return to_be_returned

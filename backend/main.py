from fastapi import FastAPI, HTTPException
from backend.schemas import (
    TextRequest,
    ExtractResponse,
    ImproveResponse,
)
from backend.extractor.regex_rules import find_regex_entities
from backend.extractor.llm import find_llm_entities, improve_prompt
from backend.extractor.redactor import redact
import re

app = FastAPI(title="Context Extractor")


PLACEHOLDER = re.compile(r"\{\w+_\d+\}")


@app.post("/extract", response_model=ExtractResponse)
def extract(req: TextRequest) -> ExtractResponse:
    entities = find_regex_entities(req.text) + find_llm_entities(req.text)
    redacted_text, mapping = redact(text=req.text, entities=entities)
    return ExtractResponse(redacted_text=redacted_text, mapping=mapping)


@app.post("/improve", response_model=ImproveResponse)
def improve(req: TextRequest) -> ImproveResponse:
    # still don't trust to ai ;o
    improved_prompt = improve_prompt(req.text)
    before_placeholders = set(PLACEHOLDER.findall(req.text))
    after_placeholders = set(PLACEHOLDER.findall(improved_prompt))
    missing_placeholders = before_placeholders - after_placeholders
    hallucinated_placeholders = after_placeholders - before_placeholders

    if missing_placeholders or hallucinated_placeholders:
        raise HTTPException(
            status_code=502,
            detail=f"Model broke placeholders. Missing: {sorted(missing_placeholders)}, added: {sorted(hallucinated_placeholders)}",
        )
    return ImproveResponse(improved_text=improved_prompt)

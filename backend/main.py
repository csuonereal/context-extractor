from fastapi import FastAPI
from backend.schemas import (
    TextRequest,
    ExtractResponse,
    ImproveResponse,
)
from backend.extractor.regex_rules import find_regex_entities
from backend.extractor.llm import find_llm_entities
from backend.extractor.redactor import redact

app = FastAPI(title="Context Extractor")


@app.post("/extract", response_model=ExtractResponse)
def extract(req: TextRequest) -> ExtractResponse:
    entities = find_regex_entities(req.text) + find_llm_entities(req.text)
    redacted_text, mapping = redact(text=req.text, entities=entities)
    return ExtractResponse(redacted_text=redacted_text, mapping=mapping)


@app.post("/improve", response_model=ImproveResponse)
def improve(req: TextRequest) -> ImproveResponse:
    return ImproveResponse(improved_text=req.text)

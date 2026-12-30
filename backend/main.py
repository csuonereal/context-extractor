from fastapi import FastAPI, HTTPException
from backend.schemas import (
    TextRequest,
    ExtractResponse,
    ImproveResponse,
    RestoreRequest,
    RestoreResponse,
)
from backend.extractor.regex_rules import find_regex_entities
from backend.extractor.llm import (
    find_llm_entities,
    improve_prompt,
    compare_placeholders,
)
from backend.extractor.redactor import redact, restore

app = FastAPI(title="Context Extractor")


@app.post("/extract", response_model=ExtractResponse)
def extract(req: TextRequest) -> ExtractResponse:
    entities = find_regex_entities(req.text) + find_llm_entities(req.text)
    redacted_text, mapping = redact(text=req.text, entities=entities)
    return ExtractResponse(redacted_text=redacted_text, mapping=mapping)


@app.post("/improve", response_model=ImproveResponse)
def improve(req: TextRequest) -> ImproveResponse:
    # still don't trust to ai ;o
    improved_prompt = improve_prompt(req.text)
    missing_placeholders, hallucinated_placeholders = compare_placeholders(
        req.text, improved_prompt
    )
    if missing_placeholders or hallucinated_placeholders:
        raise HTTPException(
            status_code=502,
            detail=f"Model broke placeholders. Missing: {sorted(missing_placeholders)}, added: {sorted(hallucinated_placeholders)}",
        )
    return ImproveResponse(improved_text=improved_prompt)


@app.post("/restore", response_model=RestoreResponse)
def restore_values(req: RestoreRequest) -> RestoreResponse:
    return RestoreResponse(restored_text=restore(req.text, req.mapping))

from fastapi import FastAPI
from backend.schemas import (
    TextRequest,
    ExtractResponse,
    ImproveResponse,
    Entities,
    Entity,
)

app = FastAPI(title="Context Extractor")


@app.post("/extract", response_model=ExtractResponse)
def extract(req: TextRequest) -> ExtractResponse:
    return ExtractResponse(redacted_text=req.text, mapping={})


@app.post("/improve", response_model=ImproveResponse)
def improve(req: TextRequest) -> ImproveResponse:
    return ImproveResponse(improved_text=req.text)

from typing import Literal
from pydantic import BaseModel


class TextRequest(BaseModel):
    text: str


class ExtractResponse(BaseModel):
    redacted_text: str
    mapping: dict[str, str]


class ImproveResponse(BaseModel):
    improved_text: str


class RestoreRequest(BaseModel):
    text: str
    mapping: dict[str, str]


class RestoreResponse(BaseModel):
    restored_text: str


class Entity(BaseModel):
    type: Literal["name", "address", "email", "phone", "company", "other"]
    value: str


class Entities(BaseModel):
    entities: list[Entity]

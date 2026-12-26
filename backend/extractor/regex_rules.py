import re
from backend.schemas import Entity

PATTERNS = {
    "email": re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+"),
    "phone": re.compile(r"(?<![\w+])(?:\+|0)\d[\d -]{7,}\d"),
}


def find_regex_entities(text: str) -> list[Entity]:
    entities = []
    for entity_type, pattern in PATTERNS.items():
        for match in pattern.finditer(text):
            entities.append(Entity(type=entity_type, value=match.group()))
    return entities

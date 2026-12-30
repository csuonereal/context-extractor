import re
from backend.schemas import Entity

PATTERNS = {
    "email": re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+"),
    "other": re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){2,7}(?: ?[A-Z0-9]{1,3})?\b"),
    "phone": re.compile(r"(?<![\w+])(?:\+|0)\d[\d -]{7,}\d"),
}


def find_regex_entities(text: str) -> list[Entity]:
    entities = []
    taken = []
    for entity_type, pattern in PATTERNS.items():
        for match in pattern.finditer(text):
            start, end = match.start(), match.end()
            if any(start < t_end and t_start < end for t_start, t_end in taken):
                continue
            entities.append(Entity(type=entity_type, value=match.group()))
            taken.append((start, end))
    return entities

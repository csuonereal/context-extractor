import re
from backend.schemas import Entity

PLACEHOLDER = re.compile(r"\{\w+_\d+\}")


def redact(text: str, entities: list[Entity]) -> tuple[str, dict[str, str]]:
    placeholders = {}
    counters = {}

    for entity in entities:
        if entity.value not in text:
            continue
        if entity.value in placeholders:
            continue

        if entity.type in counters:
            counters[entity.type] += 1
        else:
            counters[entity.type] = 1

        placeholders[entity.value] = f"{{{entity.type}_{counters[entity.type]}}}"

    if placeholders:
        sorted_values = sorted(placeholders, key=len, reverse=True)
        pattern = re.compile("|".join(re.escape(v) for v in sorted_values))
        text = pattern.sub(lambda m: placeholders[m.group()], text)

    mapping = {placeholder: value for value, placeholder in placeholders.items()}
    return (text, mapping)


def restore(text: str, mapping: dict[str, str]) -> str:
    return PLACEHOLDER.sub(
        lambda match: mapping.get(match.group(), match.group()), text
    )

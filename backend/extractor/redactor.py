from backend.schemas import Entity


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

    for value in sorted(placeholders, key=len, reverse=True):
        text = text.replace(value, placeholders[value])

    mapping = {placeholder: value for value, placeholder in placeholders.items()}
    return (text, mapping)

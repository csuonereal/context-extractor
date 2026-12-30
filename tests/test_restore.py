from backend.extractor.redactor import redact, restore
from backend.schemas import Entity


def test_restores_known_placeholders():
    mapping = {"{name_1}": "Daniel", "{company_1}": "Acme GmbH"}
    text = "Dear {name_1}, welcome to {company_1}."
    assert restore(text, mapping) == "Dear Daniel, welcome to Acme GmbH."


def test_same_placeholder_twice():
    mapping = {"{name_1}": "Daniel", "{company_1}": "Acme GmbH"}
    text = "Dear {name_1}, hello {name_1}."
    assert restore(text, mapping) == "Dear Daniel, hello Daniel."


def test_unknown_placeholder_left_as_is():
    mapping = {"{name_1}": "Daniel", "{company_1}": "Acme GmbH"}
    text = "Dear {unknown_123}, hello {company_1}."
    assert restore(text, mapping) == "Dear {unknown_123}, hello Acme GmbH."


def test_no_placeholders():
    mapping = {"{name_1}": "Daniel", "{company_1}": "Acme GmbH"}
    text = "csu was here"
    assert restore(text, mapping) == "csu was here"


def test_value_looks_like_placeholders():
    mapping = {"{other_1}": "{name_1}", "{name_1}": "Eva Klein"}
    text = "user {other_1}, name {name_1}"
    assert restore(text, mapping) == "user {name_1}, name Eva Klein"


def test_round_trip():
    text = "Hello Daniel, welcome to MAS GmbH"
    entities = [
        Entity(type="name", value="Daniel"),
        Entity(type="company", value="MAS GmbH"),
    ]
    redacted_text, mapping = redact(text, entities)
    assert restore(redacted_text, mapping) == text

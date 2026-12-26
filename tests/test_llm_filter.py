from backend.extractor.llm import filter_entities
from backend.schemas import Entity


def test_drops_email_without_at():
    entities = [Entity(type="email", value="email"), Entity(type="name", value="Olsen")]
    assert filter_entities(entities) == [Entity(type="name", value="Olsen")]


def test_drops_short_phone():
    entities = [Entity(type="phone", value="666")]
    assert filter_entities(entities) == []


def test_keeps_real_phone():
    entities = [Entity(type="phone", value="+49 151 1234567")]
    assert filter_entities(entities) == [Entity(type="phone", value="+49 151 1234567")]


def test_drops_empty_value():
    entities = [Entity(type="name", value="      ")]  # so much emptiness
    assert filter_entities(entities) == []

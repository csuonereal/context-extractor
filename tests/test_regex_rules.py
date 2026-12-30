from backend.extractor.regex_rules import find_regex_entities
from backend.schemas import Entity


def test_finds_email():
    txt = "mail csu csu0 csu@csu.com"
    res = find_regex_entities(txt)
    assert res == [Entity(type="email", value="csu@csu.com")]


def test_finds_phone():
    txt = "mail all +49 151 1234567, born 1995"
    res = find_regex_entities(txt)
    assert res == [Entity(type="phone", value="+49 151 1234567")]


def test_finds_phone_and_email():
    txt = "mail csu@test.com, call +49 151 1234567, born 1995"
    res = find_regex_entities(txt)
    assert res == [
        Entity(type="email", value="csu@test.com"),
        Entity(type="phone", value="+49 151 1234567"),
    ]


def test_iban_not_split_into_phone():
    res = find_regex_entities("Transfer to DE89 3704 0044 0532 0130 00.")
    assert res == [Entity(type="other", value="DE89 3704 0044 0532 0130 00")]

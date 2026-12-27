from backend.extractor.redactor import redact
from backend.schemas import Entity


def test_single_name():
    text, mapping = redact("My name is v01d.", [Entity(type="name", value="v01d")])
    assert text == "My name is {name_1}."
    assert mapping == {"{name_1}": "v01d"}


def test_same_value_gets_same_placeholder():
    text, mapping = redact(
        "v01d said hi.v01d left.",
        [Entity(type="name", value="v01d"), Entity(type="name", value="v01d")],
    )
    assert text == "{name_1} said hi.{name_1} left."
    assert mapping == {"{name_1}": "v01d"}


def test_counter_per_type():
    text, mapping = redact(
        "v01d und csu, mail csu@test.com",
        [
            Entity(type="name", value="v01d"),
            Entity(type="name", value="csu"),
            Entity(type="email", value="csu@test.com"),
        ],
    )
    assert text == "{name_1} und {name_2}, mail {email_1}"
    assert mapping == {
        "{name_1}": "v01d",
        "{name_2}": "csu",
        "{email_1}": "csu@test.com",
    }


def test_value_not_in_text_is_skipped():
    text, mapping = redact("Hello world", [Entity(type="name", value="v01d")])
    assert text == "Hello world"
    assert mapping == {}


def test_longer_value_replaced_first():
    text, mapping = redact(
        "John Smith called John",
        [Entity(type="name", value="John"), Entity(type="name", value="John Smith")],
    )
    assert text == "{name_2} called {name_1}"
    assert mapping == {"{name_2}": "John Smith", "{name_1}": "John"}


def test_does_not_touch_inserted_placeholders():
    text, mapping = redact(
        "My username is {name_1} and my real name is Eva Klein.",
        [
            Entity(type="other", value="{name_1}"),
            Entity(type="name", value="Eva Klein"),
        ],
    )
    assert text == "My username is {other_1} and my real name is {name_1}."
    assert mapping == {"{other_1}": "{name_1}", "{name_1}": "Eva Klein"}

from backend.extractor.llm import compare_placeholders


def test_all_kept():
    missing, extra = compare_placeholders("Hi {name_1}", "Hello {name_1}")
    assert missing == set()
    assert extra == set()


def test_detects_missing():
    missing, extra = compare_placeholders("Hi {name_1}, mail {email_1}", "Hi {name_1}")
    assert missing == {"{email_1}"}
    assert extra == set()


def test_detects_invented_numeric_placeholder():
    missing, extra = compare_placeholders("I have 3 kids", "I have {0} kids")
    assert missing == set()
    assert extra == {"{0}"}


def test_detects_invented_placeholder():
    missing, extra = compare_placeholders("Hey man!", "Hey {name_1}!")
    assert missing == set()
    assert extra == {"{name_1}"}


def test_existing_braces_not_extra():
    missing, extra = compare_placeholders(
        "In Python, use f'{value}' formatting.",
        "In Python, format strings with f'{value}'.",
    )
    assert missing == set()
    assert extra == set()


def test_changed_placeholder():
    missing, extra = compare_placeholders("Hey {name_1}!", "Hey {Name_1}!")
    assert missing == {"{name_1}"}
    assert extra == {"{Name_1}"}

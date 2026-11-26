import pytest

from agent.environment import NORMAL_FORMS, NOT_FOUND, lookup_normal_form


def test_existing_form():
    assert lookup_normal_form("3nf").startswith("3nf:")


@pytest.mark.parametrize("name, key", [
    ("  3NF ", "3nf"),
    ("2НФ", "2nf"),
    ("НФБК", "bcnf"),
    ("Boyce-Codd", "bcnf"),
    ("first normal form", "1nf"),
])
def test_name_is_normalized(name, key):
    assert lookup_normal_form(name).startswith(f"{key}:")


def test_unknown_form():
    assert lookup_normal_form("6nf").startswith(NOT_FOUND)


def test_environment_size_and_ids():
    assert 5 <= len(NORMAL_FORMS) <= 10
    assert all(key == key.lower() and key.isascii() for key in NORMAL_FORMS)

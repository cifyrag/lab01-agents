import pytest

from agent.errors import DecisionError
from agent.reasoning import parse_decision
from agent.validator import validate_decision


def test_valid_lookup():
    validate_decision({"action": "lookup_normal_form", "arguments": {"name": "3nf"}})


def test_valid_finish():
    validate_decision({"action": "finish", "arguments": {"answer": "Готово."}})


@pytest.mark.parametrize("decision", [
    {"action": "delete_files", "arguments": {}},                    # дії немає у whitelist
    {"action": "lookup_normal_form", "arguments": {}},              # бракує аргументу
    {"action": "lookup_normal_form", "arguments": {"name": 42}},    # хибний тип
    {"action": "lookup_normal_form", "arguments": {"name": "  "}},  # порожній рядок
    {"action": "lookup_normal_form",
     "arguments": {"name": "3nf", "sql": "DROP TABLE"}},            # зайвий аргумент
    {"action": "finish"},                                           # немає arguments
])
def test_invalid_decisions(decision):
    with pytest.raises(DecisionError):
        validate_decision(decision)


def test_invalid_json_is_rejected():
    with pytest.raises(DecisionError):
        parse_decision("Мабуть, варто пошукати 3НФ")

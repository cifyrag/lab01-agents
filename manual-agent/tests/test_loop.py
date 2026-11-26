"""Тести циклу агента без API: модель замінено сценарієм рішень."""

from agent.loop import run_agent


def scripted(*decisions: dict):
    """Повертає функцію рішень, яка видає рішення по черзі, як модель."""
    queue = list(decisions)

    def decide(goal, observations, step, max_steps):
        return queue.pop(0)

    return decide


def test_lookup_then_finish():
    decide = scripted(
        {"action": "lookup_normal_form", "arguments": {"name": "3nf"}},
        {"action": "finish", "arguments": {"answer": "3НФ забороняє транзитивні залежності."}},
    )

    state = run_agent("Що таке 3НФ?", decide=decide, verbose=False)

    assert state.stop_reason == "finish"
    assert state.step == 2
    assert state.llm_calls == 2
    assert state.observations[0].startswith("3nf:")
    assert state.final_answer == "3НФ забороняє транзитивні залежності."


def test_stops_at_max_steps():
    lookup = {"action": "lookup_normal_form", "arguments": {"name": "1nf"}}
    decide = scripted(*[lookup] * 10)

    state = run_agent("Що таке 1НФ?", decide=decide, max_steps=3, verbose=False)

    assert state.stop_reason == "max_steps"
    assert state.step == 3
    assert state.llm_calls == 3
    assert "ліміт кроків (3)" in state.final_answer


def test_unknown_action_becomes_error_observation():
    decide = scripted(
        {"action": "delete_files", "arguments": {}},
        {"action": "finish", "arguments": {"answer": "Готово."}},
    )

    state = run_agent("Що таке нормалізація?", decide=decide, verbose=False)

    assert state.trace[0]["action"] == "rejected"
    assert state.observations[0].startswith("ERROR:")
    assert state.stop_reason == "finish"
    assert state.step == 2

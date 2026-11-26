# manual-agent

Мінімальний AI-агент із власним циклом Observe, Reason, Act, Evaluate для
нормальних форм реляційних БД (ЛР 1, варіант 9).

    cp .env.example .env        # вставити GEMINI_API_KEY
    uv run python main.py "Порівняй 1НФ і 2НФ"
    uv run python main.py "Порівняй 1НФ і 2НФ" --mode oneshot
    uv run pytest -q

"""Середовище агента: перевірені відомості про нормальні форми реляційних БД.

Детермінований код без LLM. Джерела фактів:
- E. F. Codd. A Relational Model of Data for Large Shared Data Banks.
  Communications of the ACM, 13(6), 1970 (1НФ).
- E. F. Codd. Further Normalization of the Data Base Relational Model.
  Courant Computer Science Symposia 6, 1971 (2НФ, 3НФ).
- E. F. Codd. Recent Investigations in Relational Data Base Systems.
  IFIP Congress, 1974 (НФБК).
- R. Fagin. Multivalued Dependencies and a New Normal Form for Relational
  Databases. ACM TODS, 2(3), 1977 (4НФ).
- R. Fagin. Normal Forms and Relational Database Operators. ACM SIGMOD, 1979 (5НФ).
- R. Elmasri, S. Navathe. Fundamentals of Database Systems, 7th ed., 2016,
  розділи 14-15 (усі визначення).
"""

NORMAL_FORMS: dict[str, str] = {
    "1nf": (
        "Перша нормальна форма (Е. Кодд, 1970): домен кожного атрибута містить "
        "лише атомарні (неподільні) значення, і кожне значення атрибута в кортежі "
        "є одним значенням із цього домену. Повторювані групи і вкладені "
        "відношення заборонені."
    ),
    "2nf": (
        "Друга нормальна форма (Е. Кодд, 1971): відношення перебуває в 1НФ, і "
        "кожен неключовий атрибут повністю функціонально залежить від кожного "
        "потенційного ключа. Часткова залежність від частини складеного ключа "
        "заборонена."
    ),
    "3nf": (
        "Третя нормальна форма (Е. Кодд, 1971): відношення перебуває в 2НФ, і "
        "жоден неключовий атрибут не залежить від потенційного ключа транзитивно. "
        "Еквівалентно: для кожної нетривіальної функціональної залежності X -> A "
        "X є суперключем або A є ключовим атрибутом."
    ),
    "bcnf": (
        "Нормальна форма Бойса-Кодда, НФБК (Е. Кодд, 1974): для кожної "
        "нетривіальної функціональної залежності X -> A ліва частина X є "
        "суперключем. НФБК строгіша за 3НФ: кожне відношення в НФБК є в 3НФ, "
        "але не навпаки, і розклад до НФБК не завжди зберігає залежності."
    ),
    "4nf": (
        "Четверта нормальна форма (Р. Фейгін, 1977): відношення перебуває в НФБК, "
        "і для кожної нетривіальної багатозначної залежності X ->> Y ліва "
        "частина X є суперключем. Усуває надлишковість від незалежних "
        "багатозначних фактів в одному відношенні."
    ),
    "5nf": (
        "П'ята нормальна форма, або нормальна форма проєкції-з'єднання PJ/NF "
        "(Р. Фейгін, 1979): кожна нетривіальна залежність з'єднання у відношенні "
        "випливає з його потенційних ключів. Такі відношення не можна далі "
        "розкласти без втрат на менші проєкції, крім розкладів за ключами."
    ),
}

NOT_FOUND = "NOT_FOUND"

ALIASES: dict[str, str] = {
    "bc": "bcnf",
    "boycecodd": "bcnf",
    "boycecoddnf": "bcnf",
    "boycecoddnormalform": "bcnf",
    "нфбк": "bcnf",
    "бкнф": "bcnf",
    "3.5nf": "bcnf",
    "pjnf": "5nf",
    "pj/nf": "5nf",
    "firstnormalform": "1nf",
    "secondnormalform": "2nf",
    "thirdnormalform": "3nf",
    "fourthnormalform": "4nf",
    "fifthnormalform": "5nf",
}


def normalize_name(name: str) -> str:
    """Зводить '1НФ', '1 NF', ' bcnf ', 'Boyce-Codd' до ключа середовища."""
    key = name.strip().lower()
    for separator in (" ", "-", "_"):
        key = key.replace(separator, "")
    if key in ALIASES:
        return ALIASES[key]
    key = key.replace("нф", "nf")
    return ALIASES.get(key, key)


def lookup_normal_form(name: str) -> str:
    """Return verified information about one normal form of relational databases.

    Use it when the user asks about a specific normal form: 1NF, 2NF, 3NF,
    BCNF (Boyce-Codd), 4NF or 5NF. Call it once for every normal form you need.

    Args:
        name: identifier of the normal form, for example "1nf", "3nf" or "bcnf".
            Ukrainian names such as "2НФ" or "НФБК" are accepted too.

    Returns:
        "<id>: <description>" or a line starting with NOT_FOUND.
    """
    key = normalize_name(name)
    if key not in NORMAL_FORMS:
        return f"{NOT_FOUND}: no verified information about '{name}'."
    return f"{key}: {NORMAL_FORMS[key]}"


def list_normal_forms() -> str:
    """Return identifiers of all normal forms known to the environment."""
    return ", ".join(sorted(NORMAL_FORMS))

import json
from math import isfinite
from typing import Any, NoReturn


MAX_DECISION_CHARS = 65_536


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    if len({key for key, _ in pairs}) != len(pairs):
        raise ValueError("Repeated decision key")
    return dict(pairs)


def _reject_constant(_value: str) -> NoReturn:
    raise ValueError("Invalid decision number")


def _finite_float(value: str) -> float:
    number = float(value)
    if not isfinite(number):
        raise ValueError("Invalid decision number")
    return number


def decode_decision_object(response: str) -> dict[str, Any]:
    """Decode one bounded JSON object with unique keys and finite numbers."""
    if type(response) is not str or len(response) > MAX_DECISION_CHARS:
        raise ValueError("Invalid tool decision")

    decision = json.loads(
        response,
        object_pairs_hook=_unique_object,
        parse_constant=_reject_constant,
        parse_float=_finite_float,
    )
    if type(decision) is not dict:
        raise ValueError("Invalid tool decision")
    return decision

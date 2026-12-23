from datetime import datetime
from typing import Any

from .ast import And, Compare, Expr, Key, Membership, Not, Or
from .errors import QueryError
from .translate import RESERVED_FIELDS


def validate(expr: Expr) -> None:
    match expr:
        case Or(left, right) | And(left, right):
            validate(left)
            validate(right)
        case Not(operand):
            validate(operand)
        case Compare(key, _, value):
            _check_key(key)
            if key.parts[0] in RESERVED_FIELDS:
                _check_reserved_value(key.parts[0], value.value)
        case Membership(_, _, key):
            _check_key(key)
            if key.parts[0] in RESERVED_FIELDS:
                raise QueryError(
                    f"{key.parts[0]} is not an array field, so IN cannot be used with it."
                )
        case _:
            raise TypeError(f"Unknown node {expr!r}")


def _check_key(key: Key) -> None:
    first = key.parts[0]
    if first in RESERVED_FIELDS and len(key.parts) > 1:
        raise QueryError(f"{first} has no nested fields.")
    if first == "metadata" and len(key.parts) == 1:
        raise QueryError("metadata needs a key after it, e.g. metadata.genre.")


def _check_reserved_value(field: str, value: Any) -> None:
    if not isinstance(value, str):
        raise QueryError(f"{field} must be compared with a string, got {_describe(value)}.")
    if field == "last_modified":
        try:
            datetime.fromisoformat(value)
        except ValueError:
            raise QueryError(
                f'last_modified expects an ISO date like "2026-11-24", got "{value}".'
            ) from None


def _describe(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "a boolean"
    if isinstance(value, tuple):
        return "an array"
    return "a number"

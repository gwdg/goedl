from typing import Any, TypeVar

from .ast import And, Compare, Expr, Key, Membership, Not, Or

AndOr = TypeVar("AndOr", And, Or)

RESERVED_FIELDS = ("filename", "checksum", "last_modified")

_RANGE_OPS = {
    ">": "gt",
    ">=": "gte",
    "<": "lt",
    "<=": "lte",
}


def translate(expr: Expr) -> dict[str, Any]:
    match expr:
        case Or():
            operands = [translate(e) for e in _flatten(expr, Or)]
            return {"bool": {"should": operands, "minimum_should_match": 1}}
        case And():
            operands = [translate(e) for e in _flatten(expr, And)]
            return {"bool": {"must": operands}}
        case Not(operand):
            return _negate(translate(operand))
        case Compare():
            return _compare(expr)
        case Membership():
            return _membership(expr)
    raise TypeError(f"Unknown node {expr!r}")


def _compare(node: Compare) -> dict[str, Any]:
    field = _field(node.key)
    value = node.value.value
    if node.op in _RANGE_OPS:
        return {"range": {field: {_RANGE_OPS[node.op]: value}}}
    if value is None:
        exists = {"exists": {"field": field}}
        return _negate(exists) if node.op == "=" else exists
    if isinstance(value, tuple):
        query = {"bool": {"must": [{"term": {field: v}} for v in value]}}
    else:
        query = {"term": {field: value}}
    return query if node.op == "=" else _negate(query)


def _membership(node: Membership) -> dict[str, Any]:
    field = _field(node.key)
    value = node.value.value
    if isinstance(value, tuple):
        query = {"terms": {field: list(value)}}
    else:
        query = {"term": {field: value}}
    return _negate(query) if node.negated else query


def _negate(query: dict[str, Any]) -> dict[str, Any]:
    return {"bool": {"must_not": [query]}}


def _flatten(node: Expr, cls: type[AndOr]) -> list[Expr]:
    if isinstance(node, cls):
        return _flatten(node.left, cls) + _flatten(node.right, cls)
    return [node]


def _field(key: Key) -> str:
    if key.parts[0] in RESERVED_FIELDS or key.parts[0] == "metadata":
        return ".".join(key.parts)
    return ".".join(("metadata",) + key.parts)

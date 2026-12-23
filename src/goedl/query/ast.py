from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Key:
    parts: tuple[str, ...]


@dataclass(frozen=True)
class Literal:
    value: Any


@dataclass(frozen=True)
class Compare:
    key: Key
    op: str
    value: Literal


@dataclass(frozen=True)
class Membership:
    value: Literal
    negated: bool
    key: Key


@dataclass(frozen=True)
class Not:
    operand: "Expr"


@dataclass(frozen=True)
class And:
    left: "Expr"
    right: "Expr"


@dataclass(frozen=True)
class Or:
    left: "Expr"
    right: "Expr"


Expr = Or | And | Not | Compare | Membership

from typing import Any

from .errors import QueryError
from .lexer import tokenize
from .parser import parse
from .translate import translate
from .validate import validate

__all__ = ["QueryError", "compile_query"]


def compile_query(text: str) -> dict[str, Any]:
    tree = parse(tokenize(text))
    validate(tree)
    return translate(tree)

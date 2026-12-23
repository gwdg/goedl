from typing import Any

from .ast import And, Compare, Expr, Key, Literal, Membership, Not, Or
from .errors import QueryError
from .tokens import EQUALITY_OPS, ORDERING_OPS, Token, TokenType

_ORDERABLE = (
    TokenType.STRING,
    TokenType.NUMBER,
)

_SCALAR = _ORDERABLE + (
    TokenType.TRUE,
    TokenType.FALSE,
)

_EQUATABLE = _SCALAR + (
    TokenType.NULL,
    TokenType.LEFT_BRACKET,
)

_MEMBER_STARTS = _SCALAR + (TokenType.LEFT_BRACKET,)


class Parser:
    def __init__(self, tokens: list[Token]):
        self._tokens = tokens
        self._current = 0

    def parse(self) -> Expr:
        expr = self._expression()
        if not self._is_at_end():
            raise self._error(
                self._peek(),
                f"Expected AND, OR or end of query, got {self._describe(self._peek())}.",
            )
        return expr

    def _expression(self) -> Expr:
        return self._or()

    def _or(self) -> Expr:
        expr = self._and()
        while self._match(TokenType.OR):
            expr = Or(expr, self._and())
        return expr

    def _and(self) -> Expr:
        expr = self._not()
        while self._match(TokenType.AND):
            expr = And(expr, self._not())
        return expr

    def _not(self) -> Expr:
        if self._match(TokenType.NOT):
            return Not(self._not())
        return self._predicate()

    def _predicate(self) -> Expr:
        if self._match(TokenType.LEFT_PAREN):
            expr = self._expression()
            self._consume(TokenType.RIGHT_PAREN, "Expected ')' after expression.")
            return expr
        if self._check(TokenType.IDENTIFIER):
            return self._comparison()
        if self._peek().type in _MEMBER_STARTS:
            return self._membership()
        raise self._error(
            self._peek(),
            f"Expected a condition, got {self._describe(self._peek())}.",
        )

    def _comparison(self) -> Expr:
        key = self._key()
        token = self._peek()
        if token.type in EQUALITY_OPS:
            self._advance()
            value = self._value(_EQUATABLE, "a string, number, true, false, null or array", token)
            return Compare(key, token.lexeme, value)
        if token.type in ORDERING_OPS:
            self._advance()
            value = self._value(_ORDERABLE, "a string or number", token)
            return Compare(key, token.lexeme, value)
        if token.type in (TokenType.IN, TokenType.NOT):
            raise self._error(
                token,
                f'For IN, put the value first, e.g. "horror" IN {key.parts[-1]}.',
            )
        raise self._error(
            token,
            f"Expected a comparison operator after key {key.parts[-1]!r}, "
            f"got {self._describe(token)}.",
        )

    def _membership(self) -> Expr:
        if self._match(TokenType.LEFT_BRACKET):
            value = self._array()
        else:
            value = Literal(self._advance().literal)
        negated = self._match(TokenType.NOT)
        self._consume(
            TokenType.IN,
            "Expected IN after a value (comparisons start with a key).",
        )
        return Membership(value, negated, self._key())

    def _key(self) -> Key:
        token = self._peek()
        if token.type != TokenType.IDENTIFIER:
            raise self._error(
                token,
                f"Expected a key (a name without quotes), got {self._describe(token)}.",
            )
        parts = [self._advance().literal]
        while self._match(TokenType.DOT):
            name = self._consume(TokenType.IDENTIFIER, "Expected a key name after '.'.")
            parts.append(name.literal)
        return Key(tuple(parts))

    def _value(self, allowed: tuple[TokenType, ...], expected: str, op: Token) -> Literal:
        token = self._peek()
        if token.type not in allowed:
            raise self._bad_value(token, f"{expected} after {op.lexeme!r}")
        self._advance()
        if token.type == TokenType.LEFT_BRACKET:
            return self._array()
        return Literal(token.literal)

    def _array(self) -> Literal:
        items = [self._element()]
        while self._match(TokenType.COMMA):
            items.append(self._element())
        self._consume(TokenType.RIGHT_BRACKET, "Expected ',' or ']' in array.")
        return Literal(tuple(items))

    def _element(self) -> Any:
        token = self._peek()
        if token.type not in _SCALAR:
            raise self._bad_value(token, "a string, number, true or false in array")
        self._advance()
        return token.literal

    def _match(self, *types: TokenType) -> bool:
        if self._peek().type in types:
            self._advance()
            return True
        return False

    def _check(self, type_: TokenType) -> bool:
        return self._peek().type == type_

    def _advance(self) -> Token:
        if not self._is_at_end():
            self._current += 1
        return self._tokens[self._current - 1]

    def _consume(self, type_: TokenType, message: str) -> Token:
        if self._check(type_):
            return self._advance()
        raise self._error(self._peek(), message)

    def _peek(self) -> Token:
        return self._tokens[self._current]

    def _is_at_end(self) -> bool:
        return self._peek().type == TokenType.EOF

    def _describe(self, token: Token) -> str:
        if token.type == TokenType.EOF:
            return "end of query"
        return repr(token.lexeme)

    def _bad_value(self, token: Token, expected: str) -> QueryError:
        if token.type == TokenType.IDENTIFIER:
            return self._error(
                token,
                f'Expected a value, got key {token.lexeme!r}. Did you mean "{token.lexeme}"?',
            )
        return self._error(token, f"Expected {expected}, got {self._describe(token)}.")

    def _error(self, token: Token, message: str) -> QueryError:
        return QueryError(message, token.column)


def parse(tokens: list[Token]) -> Expr:
    return Parser(tokens).parse()

from .errors import QueryError
from .tokens import KEYWORDS, Token, TokenType

_SINGLE_CHAR = {
    "(": TokenType.LEFT_PAREN,
    ")": TokenType.RIGHT_PAREN,
    "[": TokenType.LEFT_BRACKET,
    "]": TokenType.RIGHT_BRACKET,
    ",": TokenType.COMMA,
    ".": TokenType.DOT,
}

_KEYWORD_LITERALS = {
    TokenType.TRUE: True,
    TokenType.FALSE: False,
    TokenType.NULL: None,
}


class _LexemeSentinel:
    pass


_LEXEME = _LexemeSentinel()


def _is_alpha(c: str) -> bool:
    return "a" <= c <= "z" or "A" <= c <= "Z" or c == "_"


def _is_digit(c: str) -> bool:
    return "0" <= c <= "9"


class Lexer:
    def __init__(self, source: str):
        self._source = source
        self._tokens: list[Token] = []
        self._start = 0
        self._current = 0

    def scan_tokens(self) -> list[Token]:
        while not self._is_at_end():
            self._start = self._current
            self._scan_token()
        self._tokens.append(Token(TokenType.EOF, "", "", len(self._source)))
        return self._tokens

    def _scan_token(self) -> None:
        c = self._advance()
        if c in " \t\r\n":
            return
        if c in _SINGLE_CHAR:
            self._add(_SINGLE_CHAR[c])
        elif c == "=":
            if self._match("="):
                raise self._error("Unexpected '=='; use '=' for equality.")
            self._add(TokenType.EQUAL)
        elif c == "!":
            if not self._match("="):
                raise self._error("Unexpected '!'; use NOT, or '!=' for not equal.")
            self._add(TokenType.BANG_EQUAL)
        elif c == ">":
            self._add(TokenType.GREATER_EQUAL if self._match("=") else TokenType.GREATER)
        elif c == "<":
            self._add(TokenType.LESS_EQUAL if self._match("=") else TokenType.LESS)
        elif c == '"':
            self._string()
        elif _is_digit(c) or (c == "-" and _is_digit(self._peek())):
            self._number()
        elif _is_alpha(c):
            self._identifier()
        else:
            raise self._error(f"Unexpected character {c!r}.")

    def _string(self) -> None:
        chars: list[str] = []
        while not self._is_at_end() and self._peek() != '"':
            c = self._advance()
            if c == "\\":
                if self._is_at_end():
                    break
                escaped = self._advance()
                if escaped not in ('"', "\\"):
                    raise QueryError(
                        f"Invalid escape '\\{escaped}'; only \\\" and \\\\ are allowed.",
                        self._current - 2,
                    )
                chars.append(escaped)
            else:
                chars.append(c)
        if self._is_at_end():
            raise self._error("Unterminated string.")
        self._advance()
        self._add(TokenType.STRING, "".join(chars))

    def _number(self) -> None:
        while _is_digit(self._peek()):
            self._advance()
        is_float = False
        if self._peek() == "." and _is_digit(self._peek_next()):
            is_float = True
            self._advance()
            while _is_digit(self._peek()):
                self._advance()
        text = self._source[self._start : self._current]
        self._add(TokenType.NUMBER, float(text) if is_float else int(text))

    def _identifier(self) -> None:
        while _is_alpha(self._peek()) or _is_digit(self._peek()) or self._peek() == "-":
            self._advance()
        text = self._source[self._start : self._current]
        type_ = KEYWORDS.get(text.lower(), TokenType.IDENTIFIER)
        literal = _KEYWORD_LITERALS.get(type_, text)
        self._add(type_, literal)

    def _is_at_end(self) -> bool:
        return self._current >= len(self._source)

    def _advance(self) -> str:
        c = self._source[self._current]
        self._current += 1
        return c

    def _peek(self) -> str:
        return "\0" if self._is_at_end() else self._source[self._current]

    def _peek_next(self) -> str:
        if self._current + 1 >= len(self._source):
            return "\0"
        return self._source[self._current + 1]

    def _match(self, expected: str) -> bool:
        if self._is_at_end() or self._source[self._current] != expected:
            return False
        self._current += 1
        return True

    def _add(
        self,
        type_: TokenType,
        literal: str | int | float | bool | None | _LexemeSentinel = _LEXEME,
    ) -> None:
        lexeme = self._source[self._start : self._current]
        if literal is _LEXEME:
            literal = lexeme
        self._tokens.append(Token(type_, lexeme, literal, self._start))

    def _error(self, message: str) -> QueryError:
        return QueryError(message, self._start)


def tokenize(source: str) -> list[Token]:
    return Lexer(source).scan_tokens()

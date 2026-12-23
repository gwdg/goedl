class QueryError(Exception):
    def __init__(self, message: str, column: int | None = None):
        super().__init__(message)
        self.message = message
        self.column = column

    def render(self, source: str) -> str:
        if self.column is None:
            return f"Error: {self.message}"
        return f"Error: {self.message}\n  {source}\n  {' ' * self.column}^"

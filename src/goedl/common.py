from goedl import opensearch
from goedl.opensearch import Hit

from .query import QueryError, compile_query


def print_progress(current: int, total: int, message: str) -> None:
    print(f"\r[{current}/{total}] {message}", end="", flush=True)
    if current == total:
        print()


def perform_opensearch_query(query_string: str) -> list[Hit]:
    try:
        opensearch_query = compile_query(query_string)
    except QueryError as e:
        print(e.render(query_string))
        raise SystemExit(1) from None
    return opensearch.search_opensearch(opensearch_query)

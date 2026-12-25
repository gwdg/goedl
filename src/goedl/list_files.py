from itertools import islice

from goedl.common import perform_opensearch_query
from goedl.opensearch import Hit


def list_files(query_string: str, size: int | None = None) -> None:
    hits: list[Hit] = perform_opensearch_query(query_string)
    for h in islice(hits, size):
        print(h.filename)
    limit = len(hits) if size is None else min(size, len(hits))
    print(f"{limit}/{len(hits)} Files Listed")

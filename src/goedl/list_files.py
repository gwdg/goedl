from itertools import islice

from goedl import common


def list_files(query_string: str, size: int | None = None) -> None:
    filename_checksum_pairs = common.perform_opensearch_query(query_string)
    for _, filename in islice(filename_checksum_pairs, size):
        print(filename)
    if size is not None:
        total = len(filename_checksum_pairs)
        print(f"{len(filename_checksum_pairs)}/{total} Files Listed")

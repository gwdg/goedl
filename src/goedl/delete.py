from collections import Counter

from goedl.common import perform_opensearch_query, print_progress
from goedl.config import config
from goedl.opensearch import Hit, count_checksum, delete_opensearch


def collect_valid_checksums(hits: list[Hit]) -> list[str]:
    matched: Counter[str] = Counter(h.checksum for h in hits)
    return sorted(c for c, n in matched.items() if count_checksum(c) == n and (config.data_lake / c).is_file())


def delete_files(query_string: str, yes: bool = False) -> None:
    hits: list[Hit] = perform_opensearch_query(query_string)
    if not hits:
        print("No files matched.")
        return
    valid_checksums = collect_valid_checksums(hits)
    total_checksums = len(valid_checksums)
    if not yes:
        answer = input(f"Delete {len(hits)} catalog entries and {total_checksums} files? [y/N] ")
        if answer.strip().lower() != "y":
            print("Aborted.")
            return
    delete_opensearch([h.doc_id for h in hits])
    print_progress(0, total_checksums, "Files Deleted")
    for i, v in enumerate(valid_checksums, start=1):
        (config.data_lake / v).unlink(missing_ok=True)
        print_progress(i, total_checksums, "Files Deleted")

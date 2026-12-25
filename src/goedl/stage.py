import shutil
import sys
from pathlib import Path

from goedl.common import perform_opensearch_query, print_progress
from goedl.config import config
from goedl.opensearch import Hit


def collect_valid_hits(hits: list[Hit]) -> list[Hit]:
    occurrences: dict[str, int] = {}
    valid = []
    for h in hits:
        if not (config.data_lake / h.checksum).is_file():
            print(f"ERROR: {h.filename} is missing from the data lake", file=sys.stderr)
            continue
        occurrences[h.filename] = occurrences.get(h.filename, 0) + 1
        if occurrences[h.filename] > 1:
            name = f"{h.filename}_{occurrences[h.filename] - 1}"
            print(f"WARNING: Duplicate filename. Saving {h.filename} as {name}")
            h = h._replace(filename=name)
        valid.append(h)
    return valid


def stage_files(query_string: str, target_path: Path) -> None:
    hits: list[Hit] = perform_opensearch_query(query_string)
    if not hits:
        print("No files matched.")
        return
    valid_hits = collect_valid_hits(hits)
    target_path.mkdir(parents=True, exist_ok=True)
    total_files = len(valid_hits)
    print_progress(0, total_files, "Files Staged")
    for i, h in enumerate(valid_hits, start=1):
        temp = target_path / f".{h.filename}.part"
        shutil.copy2(config.data_lake / h.checksum, temp)
        temp.replace(target_path / h.filename)
        print_progress(i, total_files, "Files Staged")

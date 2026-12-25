import hashlib
import json
import shutil
import sys
from collections import Counter
from datetime import datetime
from itertools import islice
from pathlib import Path
from typing import Any

from goedl import config, opensearch, query
from goedl.opensearch import Hit
from goedl.query import QueryError


def _ensure_opensearch_available() -> None:
    if not opensearch.is_available():
        raise SystemExit("ERROR: OpenSearch is not available")


def _print_progress(current: int, total: int, message: str) -> None:
    print(f"\r[{current}/{total}] {message}", end="", flush=True)
    if current == total:
        print()


def _perform_opensearch_query(query_string: str) -> list[Hit]:
    try:
        opensearch_query = query.compile_(query_string)
    except QueryError as e:
        print(e.render(query_string))
        raise SystemExit(1) from None
    return opensearch.search(opensearch_query)


def _calculate_sha256(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def _report(reason: str, files: list[Path]) -> None:
    if not files:
        return
    print(f"WARNING: {reason}: {len(files)}")
    for file in files[:10]:
        print(file)
    if len(files) > 10:
        print("...and more")


def _collect_valid_ingest_files(folder_path: Path) -> list[tuple[Path, dict[str, Any]]]:
    valid: list[tuple[Path, dict[str, Any]]] = []
    missing_target: list[Path] = []
    invalid_metadata: list[Path] = []
    for file_goedl in folder_path.rglob("*.goedl"):
        if not file_goedl.is_file():
            continue
        target_file = file_goedl.with_suffix("")
        if not target_file.is_file():
            missing_target.append(file_goedl)
            continue
        try:
            with file_goedl.open("r", encoding="utf-8") as f:
                metadata = json.load(f)
        except (json.JSONDecodeError, UnicodeDecodeError):
            invalid_metadata.append(file_goedl)
            continue
        if not isinstance(metadata, dict):
            invalid_metadata.append(file_goedl)
            continue
        valid.append((target_file, metadata))
    _report("Metadata files without a target file (nothing to ingest)", missing_target)
    _report("Metadata files with invalid JSON (target files not ingested)", invalid_metadata)
    return valid


def ingest(folder_path: Path) -> None:
    _ensure_opensearch_available()
    files = _collect_valid_ingest_files(folder_path)
    total_files = len(files)
    config.settings.data_lake.mkdir(parents=True, exist_ok=True)
    _print_progress(0, total_files, "Files Ingested")
    for i, (target_file, metadata) in enumerate(files, start=1):
        checksum = _calculate_sha256(target_file)
        blob = config.settings.data_lake / checksum
        if not blob.exists():
            temp = config.settings.data_lake / f".{checksum}.part"
            shutil.copy2(target_file, temp)
            temp.replace(blob)
        document = {
            "filename": target_file.name,
            "checksum": checksum,
            "last_modified": datetime.fromtimestamp(target_file.stat().st_mtime).strftime("%Y-%m-%d"),
            "metadata": metadata,
        }
        opensearch.ingest(document, checksum + target_file.name)
        _print_progress(i, total_files, "Files Ingested")


def list_(query_string: str, size: int | None = None) -> None:
    _ensure_opensearch_available()
    hits: list[Hit] = _perform_opensearch_query(query_string)
    for h in islice(hits, size):
        print(h.filename)
    limit = len(hits) if size is None else min(size, len(hits))
    print(f"[{limit}/{len(hits)}] Files Listed")


def _collect_valid_stage_hits(hits: list[Hit]) -> list[Hit]:
    occurrences: dict[str, int] = {}
    valid = []
    for h in hits:
        if not (config.settings.data_lake / h.checksum).is_file():
            print(f"ERROR: {h.filename} is missing from the data lake", file=sys.stderr)
            continue
        occurrences[h.filename] = occurrences.get(h.filename, 0) + 1
        if occurrences[h.filename] > 1:
            name = f"{h.filename}_{occurrences[h.filename] - 1}"
            print(f"WARNING: Duplicate filename. Saving {h.filename} as {name}")
            h = h._replace(filename=name)
        valid.append(h)
    return valid


def stage(query_string: str, target_path: Path) -> None:
    _ensure_opensearch_available()
    hits: list[Hit] = _perform_opensearch_query(query_string)
    if not hits:
        print("No files matched.")
        return
    valid_hits = _collect_valid_stage_hits(hits)
    target_path.mkdir(parents=True, exist_ok=True)
    total_files = len(valid_hits)
    _print_progress(0, total_files, "Files Staged")
    for i, h in enumerate(valid_hits, start=1):
        temp = target_path / f".{h.filename}.part"
        shutil.copy2(config.settings.data_lake / h.checksum, temp)
        temp.replace(target_path / h.filename)
        _print_progress(i, total_files, "Files Staged")


def _collect_valid_delete_checksums(hits: list[Hit]) -> list[str]:
    matched: Counter[str] = Counter(h.checksum for h in hits)
    return sorted(
        c for c, n in matched.items() if opensearch.count_checksum(c) == n and (config.settings.data_lake / c).is_file()
    )


def delete(query_string: str, yes: bool = False) -> None:
    _ensure_opensearch_available()
    hits: list[Hit] = _perform_opensearch_query(query_string)
    if not hits:
        print("No files matched.")
        return
    valid_checksums = _collect_valid_delete_checksums(hits)
    total_checksums = len(valid_checksums)
    if not yes:
        answer = input(f"Delete {len(hits)} catalog entries and {total_checksums} files? [y/N] ")
        if answer.strip().lower() != "y":
            print("Aborted.")
            return
    opensearch.delete([h.doc_id for h in hits])
    print(f"[{len(hits)}/{len(hits)}] Records Deleted")
    _print_progress(0, total_checksums, "Files Deleted")
    for i, v in enumerate(valid_checksums, start=1):
        (config.settings.data_lake / v).unlink(missing_ok=True)
        _print_progress(i, total_checksums, "Files Deleted")

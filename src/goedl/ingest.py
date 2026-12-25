import hashlib
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

from goedl.common import print_progress
from goedl.config import config
from goedl.opensearch import ingest_opensearch


def calculate_sha256(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def collect_valid_files(folder_path: Path) -> list[tuple[Path, dict[str, Any]]]:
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
        valid.append((target_file, metadata))
    _report("Metadata files without a target file (nothing to ingest)", missing_target)
    _report("Metadata files with invalid JSON (target files not ingested)", invalid_metadata)
    return valid


def _report(reason: str, files: list[Path]) -> None:
    if not files:
        return
    print(f"WARNING: {reason}: {len(files)}")
    for file in files[:10]:
        print(file)
    if len(files) > 10:
        print("...and more")


def ingest_files(folder_path: Path) -> None:
    files = collect_valid_files(folder_path)
    total_files = len(files)
    config.data_lake.mkdir(parents=True, exist_ok=True)
    print_progress(0, total_files, "Files Ingested")
    for i, (target_file, metadata) in enumerate(files, start=1):
        checksum = calculate_sha256(target_file)
        shutil.copy2(target_file, config.data_lake / checksum)
        document = {
            "filename": target_file.name,
            "checksum": checksum,
            "last_modified": datetime.fromtimestamp(target_file.stat().st_mtime).strftime("%Y-%m-%d"),
            "metadata": metadata,
        }
        ingest_opensearch(document, checksum + target_file.name)
        print_progress(i, total_files, "Files Ingested")

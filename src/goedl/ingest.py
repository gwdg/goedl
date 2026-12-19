import hashlib
import json
import shutil
from datetime import datetime
from pathlib import Path

from goedl import common, config, opensearch


def calculate_sha256(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def ingest_files(folder_path: Path) -> None:
    files_goedl = [file for file in folder_path.rglob("*.goedl") if file.is_file()]
    files_not_exist = []
    for f in files_goedl:
        target_file = f.with_suffix("")
        if not target_file.exists():
            files_not_exist.append(f)
            files_goedl.remove(f)
    if files_not_exist:
        print("WARNING: The following goedl files had no target files and were not ingested:")
        for file in files_not_exist[:10]:
            print(file)
        if len(files_not_exist) > 10:
            print("...and more")
    total_files = len(files_goedl)
    config.config.data_lake.mkdir(parents=True, exist_ok=True)
    for i, file_goedl in enumerate(files_goedl, start=1):
        target_file = file_goedl.with_suffix("")
        checksum = calculate_sha256(target_file)
        destination_file = config.config.data_lake / checksum
        try:
            with file_goedl.open("r", encoding="utf-8") as file_goedl_opened:
                metadata = json.load(file_goedl_opened)
        except json.JSONDecodeError:
            print(f"Invalid JSON in {file_goedl}, skipping file.")
            continue
        shutil.copy2(target_file, destination_file)
        document = {
            "filename": target_file.name,
            "checksum": checksum,
            "last_modified": datetime.fromtimestamp(target_file.stat().st_mtime).strftime(
                "%Y-%m-%d"
            ),
            "metadata": metadata,
        }
        opensearch_id = checksum + target_file.name
        opensearch.ingest_opensearch(document, opensearch_id)
        common.print_progress(i, total_files, "Files Ingested")

import hashlib
import json
import shutil
from datetime import datetime
from pathlib import Path

from goedl import common, opensearch


def calculate_sha256(file_path: Path) -> str:
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as file_path_opened:
        for chunk in iter(lambda: file_path_opened.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def ingest_files(folder_path_string: str) -> None:
    folder_path = Path(folder_path_string)
    files_goedl = [file for file in folder_path.rglob("*.goedl") if file.is_file()]
    files_not_exist = []
    for file_goedl in files_goedl:
        target_file = file_goedl.with_suffix("")
        if not target_file.exists():
            files_not_exist.append(file_goedl)
            file_goedl.unlink()
    files_not_exist_len = len(files_not_exist)
    if files_not_exist_len > 0:
        print("WARNING: The following goedl files had no target files and were deleted:")
        for file in files_not_exist[:10]:
            print(str(file))
        if files_not_exist_len > 10:
            print("...and more")
    total_files = len(files_goedl)
    current_index = 1
    for file_goedl in files_goedl:
        target_file = file_goedl.with_suffix("")
        checksum = calculate_sha256(target_file)
        config_path = "/tmp/goedl/"
        destination_file = f"{config_path}{checksum}"
        shutil.copy2(target_file, destination_file)
        with file_goedl.open("r", encoding="utf-8") as file_goedl_opened:
            metadata = json.load(file_goedl_opened)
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
        common.print_progress(current_index, total_files, "Files Ingested")
        current_index += 1

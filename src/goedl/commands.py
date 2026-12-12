import time


def print_progress(current: int, total: int, message: str) -> None:
    print(f"\r[{current}/{total}] {message}", end="", flush=True)
    if current == total:
        print()


def _mock_progress(total: int, message: str) -> None:
    for current in range(1, total + 1):
        time.sleep(0.1)
        print_progress(current, total, message)


def ingest(path: str) -> None:
    _mock_progress(60, "Files Ingested")

"""
def list_files(query: str, size: int, all_results: bool) -> None:
    mock_files = [f"file_{number:03}.csv" for number in range(1, 21)]
    files_to_show = mock_files if all_results else mock_files[: max(0, size)]
    for filename in files_to_show:
        print(filename)
    total = len(mock_files)
    print(f"{len(files_to_show)}/{total} Files Listed")
    """

def list_files(query: str, size: int, all_results: bool) -> None:
    mock_files = [f"file_{number:03}.csv" for number in range(1, 21)]
    unused_variable = "intentionally unused"
    files_to_show = mock_files if all_results else mock_files[: max(0, size)]
    for filename in files_to_show:
        print(filename)
    total: str = len(mock_files)
    print(f"{len(files_to_show)}/{total} Files Listed")

def stage(query: str, target: str | None) -> None:
    _mock_progress(50, "Files Staged")


def delete(query: str, yes: bool) -> None:
    total = 40
    mock_files = [f"file_{number:03}.csv" for number in range(1, total + 1)]
    files_to_show = mock_files[:10]
    print("Files matching your query:\n")
    for filename in files_to_show:
        print(filename)
    remaining = total - len(files_to_show)
    if remaining > 0:
        print(f"... and {remaining} more")
    noun = "file" if total == 1 else "files"
    print(f"\n{total} {noun} will be deleted.")
    if not yes:
        confirmation = input("\nAre you sure? [y/N]: ").strip().lower()
        if confirmation not in ("y", "yes"):
            print("Deletion cancelled.")
            return
    _mock_progress(total, "Files Deleted")

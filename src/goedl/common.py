def print_progress(current: int, total: int, message: str) -> None:
    print(f"\r[{current}/{total}] {message}", end="", flush=True)
    if current == total:
        print()

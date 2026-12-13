#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
if [[ -n "${IN_NIX_SHELL:-}" ]]; then
    ruff check .
    ruff format --check .
else
    uv run --locked ruff check .
    uv run --locked ruff format --check .
fi
uv run --locked mypy src/ tests/
uv run --locked pytest

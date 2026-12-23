#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
if [[ -n "${IN_NIX_SHELL:-}" ]]; then
    ruff check --fix .
    ruff format .
else
    uv run --locked ruff check --fix .
    uv run --locked ruff format .
fi
uv run --locked mypy src/ tests/
uv run --locked pytest

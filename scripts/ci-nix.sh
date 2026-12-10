#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
nix --extra-experimental-features 'nix-command flakes' develop --command bash -c 'ruff check . && ruff format --check . && mypy && pytest -q'

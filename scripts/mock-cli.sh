#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
if [[ -x "$ROOT_DIR/.venv/bin/goedl" ]]; then
    GOEDL="$ROOT_DIR/.venv/bin/goedl"
elif [[ -x "$ROOT_DIR/result/bin/goedl" ]]; then
    GOEDL="$ROOT_DIR/result/bin/goedl"
elif command -v goedl >/dev/null 2>&1; then
    GOEDL="$(command -v goedl)"
else
    echo "No GOEDL installation found. Run a build script first." >&2
    exit 1
fi
run() {
    printf '\n$'
    printf ' %q' "$@"
    printf '\n'
    "$@"
}
run "$GOEDL" --help
run "$GOEDL" ingest --path ./tests
run "$GOEDL" list 'test=true' --size 5
run "$GOEDL" list 'test=true' --all
run "$GOEDL" stage 'test=true' --target /tmp/goedl-stage-test
run "$GOEDL" delete 'test=true' --yes

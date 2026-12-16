#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
run() {
    printf '\n$ uv run --locked goedl'
    printf ' %q' "$@"
    printf '\n'

    uv run --locked goedl "$@"
}
run --help
#run ingest --path ./tests
run list 'test=true' --size 5
run list 'test=true' --all
run stage 'test=true' --target /tmp/goedl-stage-test
run delete 'test=true' --yes

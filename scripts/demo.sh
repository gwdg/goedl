#!/usr/bin/env bash
set -euo pipefail

T=$(mktemp -d /tmp/goedl-demo.XXXXXX)
SUITE="readme-demo"
INPUT="$T/input"
OUTPUT="$T/output"

cleanup() {
    uv run goedl delete "suite=\"$SUITE\"" -y >/dev/null 2>&1 || true
    rm -rf "$T"
}
trap cleanup EXIT

mkdir -p "$INPUT/one" "$INPUT/two"

printf 'Shared content\n' > "$INPUT/one/a.txt"
printf 'Shared content\n' > "$INPUT/one/b.txt"
printf 'First document\n' > "$INPUT/one/doc.txt"
printf 'Second document\n' > "$INPUT/two/doc.txt"

printf '{"suite":"%s","genre":"horror","year":2001}\n' "$SUITE" > "$INPUT/one/a.txt.goedl"
printf '{"suite":"%s","genre":"comedy","year":1999}\n' "$SUITE" > "$INPUT/one/b.txt.goedl"
printf '{"suite":"%s","genre":"horror","year":2010}\n' "$SUITE" > "$INPUT/one/doc.txt.goedl"
printf '{"suite":"%s","genre":"drama","year":2020}\n' "$SUITE" > "$INPUT/two/doc.txt.goedl"

printf '\n$ uv run goedl ingest -p %s\n' "$INPUT"
uv run goedl ingest -p "$INPUT"

QUERY="suite=\"$SUITE\""
printf "\n\$ uv run goedl list '%s'\n" "$QUERY"
uv run goedl list "$QUERY"

QUERY="suite=\"$SUITE\" AND genre=\"horror\""
printf "\n\$ uv run goedl list '%s'\n" "$QUERY"
uv run goedl list "$QUERY"

QUERY="suite=$SUITE AND genre=horror"
printf '\nExpected query error (intentional):\n'
printf "\$ uv run goedl list '%s'\n" "$QUERY"
STATUS=0
uv run goedl list "$QUERY" || STATUS=$?
printf '(Expected failure, exit code %s)\n' "$STATUS"

QUERY="suite=\"$SUITE\""
printf "\n\$ uv run goedl stage '%s' -p %s\n" "$QUERY" "$OUTPUT"
uv run goedl stage "$QUERY" -p "$OUTPUT"

QUERY="suite=\"$SUITE\" AND filename=\"a.txt\""
printf "\n\$ uv run goedl delete '%s' -y\n" "$QUERY"
uv run goedl delete "$QUERY" -y

QUERY="suite=\"$SUITE\""
printf "\n\$ uv run goedl list '%s'\n" "$QUERY"
uv run goedl list "$QUERY"

printf "\n\$ uv run goedl delete '%s' -y\n" "$QUERY"
uv run goedl delete "$QUERY" -y

printf "\n\$ uv run goedl list '%s'\n" "$QUERY"
uv run goedl list "$QUERY"

echo
echo "Demo completed."

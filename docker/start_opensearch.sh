#!/usr/bin/env bash

set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
if [ "$(sysctl -n vm.max_map_count)" -lt 262144 ]; then
    sudo sysctl -w vm.max_map_count=262144
fi
docker compose up -d
until curl -fs http://localhost:9200/_cluster/health >/dev/null; do
    sleep 2
done
curl -fsS -X PUT \
    http://localhost:9200/_index_template/goedl \
    -H 'Content-Type: application/json' \
    --data-binary @goedl-index-template.json
echo
curl -s http://localhost:9200

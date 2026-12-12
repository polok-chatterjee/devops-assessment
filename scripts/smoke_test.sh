#!/usr/bin/env bash
# Usage: scripts/smoke_test.sh http://localhost:8000
set -euo pipefail
BASE="${1:-http://localhost:8000}"
curl -fsS "$BASE/health" >/dev/null
ID=$(curl -fsS -X POST "$BASE/api/tasks" -H 'Content-Type: application/json' -d '{"title":"smoke"}' | python3 -c 'import sys,json;print(json.load(sys.stdin)["id"])')
curl -fsS "$BASE/api/tasks/$ID" >/dev/null
curl -fsS "$BASE/metrics" | grep -q http_requests_total
echo "smoke OK"

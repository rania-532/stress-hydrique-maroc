#!/usr/bin/env sh
set -eu
base_url="${1:-http://localhost:8080}"
health="$(curl --fail --silent "$base_url/api/health")"
printf '%s\n' "$health" | grep -q '"status":"ok"'
curl --fail --silent "$base_url/api/zones" >/dev/null
printf '%s\n' 'smoke_test: OK'

#!/usr/bin/env sh
set -eu
base_url="${1:-http://localhost:8080}"
home_code="$(curl --silent --output /dev/null --write-out '%{http_code}' "$base_url/")"
[ "$home_code" = "200" ]
health="$(curl --fail --silent "$base_url/api/health")"
printf '%s\n' "$health" | grep -q '"status":"ok"'
zones="$(curl --fail --silent "$base_url/api/zones")"
printf '%s\n' "$zones" | grep -q 'souss_massa'
curl --fail --silent "$base_url/api/zones/souss_massa/timeseries" >/dev/null
curl --fail --silent "$base_url/api/zones/souss_massa/forecast?scenario=A" >/dev/null
curl --fail --silent "$base_url/api/quality" >/dev/null
unknown_code="$(curl --silent --output /dev/null --write-out '%{http_code}' "$base_url/api/zones/inconnue/timeseries")"
[ "$unknown_code" = "404" ]
printf '%s\n' 'smoke_test: OK'

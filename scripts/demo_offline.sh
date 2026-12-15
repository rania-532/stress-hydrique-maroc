#!/usr/bin/env bash
set -euo pipefail

python -m stress_hydrique demo --fixtures tests/fixtures
printf '%s\n' 'demo_offline: OK'

#!/usr/bin/env sh
set -eu

cd "$(dirname "$0")/.."

docker compose -f docker-compose.prod.yml run --rm backend \
  python /app/scripts/import-mainline-data.py --output /app/data/mainline_signals.json

docker compose -f docker-compose.prod.yml restart backend

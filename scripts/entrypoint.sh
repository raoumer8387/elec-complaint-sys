#!/usr/bin/env bash
set -euo pipefail

if [ "${RUN_MIGRATIONS:-true}" = "true" ]; then
    echo "Running Alembic migrations..."
    alembic upgrade head
fi

if [ "${RUN_SEED:-true}" = "true" ]; then
    echo "Running idempotent database seed..."
    python -m app.db.seed
fi

exec "$@"

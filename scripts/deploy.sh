#!/usr/bin/env bash
set -euo pipefail

COMPOSE_FILE="${COMPOSE_FILE:-docker-compose.yaml}"
HEALTH_URL="${HEALTH_URL:-http://127.0.0.1:8000/health}"
MAX_ATTEMPTS="${MAX_ATTEMPTS:-20}"
SLEEP_SECONDS="${SLEEP_SECONDS:-2}"

echo "[deploy] Starting stack using ${COMPOSE_FILE}..."
docker compose -f "${COMPOSE_FILE}" up -d --build

echo "[deploy] Waiting for API healthcheck at ${HEALTH_URL}..."
for attempt in $(seq 1 "${MAX_ATTEMPTS}"); do
  if curl -fsS "${HEALTH_URL}" > /dev/null 2>&1; then
    echo "[deploy] Service is healthy (attempt ${attempt}/${MAX_ATTEMPTS})."
    docker compose -f "${COMPOSE_FILE}" ps
    exit 0
  fi
  echo "[deploy] Attempt ${attempt}/${MAX_ATTEMPTS}: not ready yet, retrying in ${SLEEP_SECONDS}s..."
  sleep "${SLEEP_SECONDS}"
done

echo "[deploy] ERROR: Healthcheck failed after ${MAX_ATTEMPTS} attempts." >&2
docker compose -f "${COMPOSE_FILE}" ps
docker compose -f "${COMPOSE_FILE}" logs --tail=50 api
exit 1
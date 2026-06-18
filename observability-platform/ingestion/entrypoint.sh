#!/bin/sh
# ingestion/entrypoint.sh
# Pipes the generator stdout directly into the ingestion consumer stdin.
# Scenario and rate are controlled via environment variables.

set -e

SCENARIO="${GENERATOR_SCENARIO:-normal}"
RATE="${GENERATOR_RATE:-5}"
DURATION="${GENERATOR_DURATION:-0}"

echo "[entrypoint] Starting pipeline: generator(${SCENARIO}@${RATE}/s) | ingestion"

python generator/run.py \
    --scenario "${SCENARIO}" \
    --rate "${RATE}" \
    --duration "${DURATION}" \
    --output stdout \
  | python ingestion/run.py

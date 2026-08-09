#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# Health Coach API - acceptance harness.
# Single source of truth for "done". Every agent measures against this script.
# Red harness = work is not finished.
# ---------------------------------------------------------------------------
set -euo pipefail

COV_MIN="${COV_MIN:-80}"

# Detect a working Python interpreter (name differs across Windows/bash setups).
if command -v python  >/dev/null 2>&1; then PY="python"
elif command -v python3 >/dev/null 2>&1; then PY="python3"
elif command -v py     >/dev/null 2>&1; then PY="py -3"
else
  echo "ERROR: no Python interpreter found on PATH (tried python, python3, py)." >&2
  exit 1
fi
echo "Using interpreter: ${PY}"

echo "==> [1/3] Lint (ruff)"
${PY} -m ruff check src tests

echo "==> [2/3] Tests (pytest)"
# A harness with zero tests must be RED, not green. pytest returns exit code 5
# when no tests are collected; treat that as a hard failure.
set +e
${PY} -m pytest -q \
  --cov=src \
  --cov-report=term-missing \
  --cov-fail-under="${COV_MIN}"
PYTEST_RC=$?
set -e
if [ "${PYTEST_RC}" -eq 5 ]; then
  echo "HARNESS RED ❌  no tests were collected — write tests before proceeding."
  exit 1
elif [ "${PYTEST_RC}" -ne 0 ]; then
  exit "${PYTEST_RC}"
fi

echo "==> [3/3] Contract check"
# test_contract.py already asserts responses match openapi.yaml; this is a
# placeholder for an optional standalone schema validation step.
${PY} -c "import yaml, pathlib; yaml.safe_load(pathlib.Path('openapi.yaml').read_text()); print('openapi.yaml parses OK')"

echo ""
echo "HARNESS GREEN ✅  (coverage >= ${COV_MIN}%)"
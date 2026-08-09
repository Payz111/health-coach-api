# ---------------------------------------------------------------------------
# Health Coach API - acceptance harness (PowerShell / Windows-native).
# Single source of truth for "done". Every agent measures against this script.
# Red harness = work is not finished.
# ---------------------------------------------------------------------------
$ErrorActionPreference = "Stop"
$CovMin = if ($env:COV_MIN) { $env:COV_MIN } else { 80 }

# Detect a working Python interpreter that HAS the project deps installed.
if (Get-Command python -ErrorAction SilentlyContinue) { $PY = "python" }
elseif (Get-Command py -ErrorAction SilentlyContinue) { $PY = "py -3" }
else { Write-Error "No Python interpreter found on PATH (tried python, py)."; exit 1 }
Write-Host "Using interpreter: $PY"

Write-Host "==> [1/3] Lint (ruff)"
cmd /c "$PY -m ruff check src tests"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "==> [2/3] Tests (pytest)"
# A harness with zero tests must be RED, not green. pytest returns exit code 5
# when no tests are collected; treat that as a hard failure.
cmd /c "$PY -m pytest -q --cov=src --cov-report=term-missing --cov-fail-under=$CovMin"
$rc = $LASTEXITCODE
if ($rc -eq 5) {
    Write-Host "HARNESS RED - no tests were collected; write tests before proceeding."
    exit 1
} elseif ($rc -ne 0) {
    exit $rc
}

Write-Host "==> [3/3] Contract check"
cmd /c "$PY -c ""import yaml, pathlib; yaml.safe_load(pathlib.Path('openapi.yaml').read_text()); print('openapi.yaml parses OK')"""
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host ""
Write-Host "HARNESS GREEN (coverage >= $CovMin%)"
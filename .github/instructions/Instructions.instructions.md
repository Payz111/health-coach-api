Project: Health Coach API. Methodology: harness-first (contract-first + TDD).

Global rules for ALL agents:
- openapi.yaml is the single source of truth for the API. Only the Architect role may change it.
- One acceptance command for everyone: ./run_harness.sh  (ruff + pytest + coverage >= 80%).
- Work is NOT done while the harness is red. Iterate on failing output until green.
- Each agent edits ONLY its own folder and must not break other agents' tests.
- Layering contracts:
    * src/ml/  = pure functions, no DB and no HTTP.
    * src/api/ calls ml only through public functions (metrics.compute_acwr, recommend.decide, risk.predict).
    * src/frontend/ talks to the API over HTTP only; it never imports src/ml or the DB.
- If you need a new endpoint or field, request a contract change from the Architect. Do not edit openapi.yaml yourself.

Product idea: Health Coach API. Users log workouts (duration + RPE) and subjective
metrics. The service computes ACWR (acute:chronic workload ratio) and returns a
push/hold/rest recommendation plus an overtraining risk score. Core value = a
data-driven recommendation, not just a logbook. Full spec: see DEVELOPMENT_PLAN.md.
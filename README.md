# Health Coach API

Health Coach API is a contract-first workout analytics service that computes acute:chronic workload ratio (ACWR), predicts overtraining risk, and provides push/hold/rest recommendations based on logged workouts.

## Architecture

- `src/api/` - FastAPI backend exposing the public API defined in `openapi.yaml`.
- `src/ml/` - Pure functions for ML/business logic: workload calculation, ACWR computation, recommendation rules, and risk prediction. This layer has no HTTP or database dependencies.
- `src/frontend/` - Streamlit dashboard that communicates with the API over HTTP only. It never imports `src.ml` or accesses the database directly.
- `tests/` - Harness tests and contract checks that validate behavior, end-to-end API semantics, and frontend integration.

## Workflow

This repository uses a harness-first development workflow:

1. Write tests and contract expectations before implementing feature logic.
2. Implement behavior to make the harness green.
3. Keep the API contract (`openapi.yaml`) as the single source of truth for endpoints and schemas.
4. Maintain clear layer separation:
   - API calls ML only through public functions in `src/ml/`.
   - Frontend talks to the API only over HTTP.

The project also uses a multi-agent workflow around this harness: one agent focuses on API/backend tasks, one on ML logic, one on frontend behavior, and one on DevOps/CI integration.

## Run instructions

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the API:

```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```

Run the frontend dashboard:

```bash
streamlit run src/frontend/app.py
```

Run the harness:

```powershell
pwsh -ExecutionPolicy Bypass -File run_harness.ps1
```

## Docker

Build the API image with the included `Dockerfile`.

## Screenshots

*Add screenshots here.*

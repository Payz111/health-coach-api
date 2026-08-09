Write the harness FIRST, before any implementation exists. Read openapi.yaml and the
acwr-metrics skill. Produce:
- tests/test_contract.py   : responses conform to openapi.yaml
- tests/test_metrics.py    : golden tests for session_load and compute_acwr (hand-compute
                             expected values, store inputs+expected in tests/fixtures/)
- tests/test_recommend.py  : threshold table acwr -> decision
- tests/test_endpoints.py  : POST /workouts then GET /recommendation, end to end
- tests/conftest.py        : fixtures and a temp SQLite DB
All tests must COLLECT and FAIL (red) since src/ is empty. Do not touch src/.
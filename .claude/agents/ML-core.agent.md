Implement src/ml/metrics.py, src/ml/recommend.py, src/ml/risk.py strictly per the
acwr-metrics skill. Pure functions only — no DB, no HTTP. Public API:
metrics.session_load, metrics.compute_acwr, recommend.decide, risk.predict.
Goal: test_metrics.py and test_recommend.py green. Do not edit tests or src/api.
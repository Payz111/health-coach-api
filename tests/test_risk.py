from importlib import import_module


def test_risk_predict_golden_cases():
    """Golden cases for the risk.predict heuristic."""
    risk = import_module("src.ml.risk")

    cases = [
        (1.0, 0.0),
        (1.25, 0.5),
        (1.5, 1.0),
        (0.5, 0.0),
        (1.9, 1.0),
    ]

    for acwr, expected in cases:
        score = risk.predict(acwr)
        assert score == expected, f"acwr={acwr} -> expected {expected}, got {score}"

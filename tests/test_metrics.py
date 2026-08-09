from datetime import datetime
from importlib import import_module


def test_compute_acwr_matches_golden(fixtures_dir, metrics_fixture):
    """Golden test for session_load and compute_acwr.

    Imports from src.ml.metrics are done inside the test so collection succeeds
    even when src/ is not implemented; the import will fail at runtime and the
    test will error (harness starts red as required).
    """
    # prepare inputs
    as_of = metrics_fixture["as_of"]
    workouts = metrics_fixture["workouts"]
    expected = metrics_fixture["expected"]

    # runtime import to allow collection without the implementation
    metrics = import_module("src.ml.metrics")  # expected to exist in implementation

    # compute session loads and assert
    session_loads = [metrics.session_load(w["duration_min"], w["rpe"]) for w in workouts]
    assert session_loads == expected["session_loads"]

    # compute acwr as of the given date
    res = metrics.compute_acwr(workouts, as_of=datetime.fromisoformat(as_of).date())

    # expect a dict with acute_load, chronic_load, acwr
    assert round(res["acute_load"], 2) == expected["acute_load"]
    assert round(res["chronic_load"], 2) == expected["chronic_load"]
    assert round(res["acwr"], 2) == round(expected["acwr"], 2)

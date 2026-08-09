from pathlib import Path

import yaml


def test_openapi_has_expected_paths():
    """Sanity-check the openapi contract contains the key paths we depend on.

    This test reads openapi.yaml directly (no backend needed) and asserts the
    paths required by the harness are present. This test should pass even
    before implementation; other tests (metrics/endpoints) will remain red
    because implementation is missing.
    """
    p = Path(__file__).parents[1] / "openapi.yaml"
    data = yaml.safe_load(p.read_text())
    paths = data.get("paths", {})
    assert "/workouts" in paths
    assert "/metrics" in paths
    assert "/metrics/history" in paths
    assert "/recommendation" in paths
    assert "/health" in paths


def test_contract_response_schemas_present():
    p = Path(__file__).parents[1] / "openapi.yaml"
    data = yaml.safe_load(p.read_text())
    comps = data.get("components", {}).get("schemas", {})
    assert "WorkoutIn" in comps
    assert "Workout" in comps
    assert "Metrics" in comps
    assert "Recommendation" in comps

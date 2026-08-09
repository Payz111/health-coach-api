import json
from importlib import import_module


def test_post_workout_then_get_recommendation(fixtures_dir):
    """End-to-end test: POST /workouts then GET /recommendation via TestClient.

    Import of the FastAPI app is done at runtime so collection succeeds while
    the actual backend implementation is still missing. This test will error
    (harness red) until backend is implemented.
    """
    # runtime import of app
    api = import_module("src.api.main")
    app = api.app

    from fastapi.testclient import TestClient
    client = TestClient(app)

    post_payload = (fixtures_dir / "workout_post.json").read_text()
    r = client.post("/workouts", json=json.loads(post_payload))
    assert r.status_code == 201

    r_metrics = client.get("/metrics")
    assert r_metrics.status_code == 200
    metrics_body = r_metrics.json()
    assert isinstance(metrics_body.get("acute_load"), (int, float))
    assert isinstance(metrics_body.get("chronic_load"), (int, float))
    assert isinstance(metrics_body.get("acwr"), (int, float))

    r_history = client.get("/metrics/history")
    assert r_history.status_code == 200
    history_body = r_history.json()
    assert isinstance(history_body, list)
    assert history_body, "metrics history should include at least one date"
    point = history_body[0]
    assert point["date"]
    assert isinstance(point.get("session_load"), (int, float))
    assert isinstance(point.get("acute_load"), (int, float))
    assert isinstance(point.get("chronic_load"), (int, float))
    assert isinstance(point.get("acwr"), (int, float))

    r2 = client.get("/recommendation")
    assert r2.status_code == 200
    body = r2.json()
    assert body.get("decision") in {"push", "hold", "rest"}
    assert isinstance(body.get("acwr"), (int, float))
    assert isinstance(body.get("risk_score"), (int, float))
    assert isinstance(body.get("explanation"), str) and body["explanation"].strip()


def test_metrics_history_golden(fixtures_dir):
    api = import_module("src.api.main")
    app = api.app
    from fastapi.testclient import TestClient

    client = TestClient(app)

    workouts = [
        {"date": "2026-08-01", "duration_min": 30, "rpe": 5, "type": "run"},
        {"date": "2026-08-03", "duration_min": 45, "rpe": 6, "type": "bike"},
        {"date": "2026-08-04", "duration_min": 60, "rpe": 7, "type": "swim"},
        {"date": "2026-08-10", "duration_min": 30, "rpe": 7, "type": "run"},
    ]

    for workout in workouts:
        r = client.post("/workouts", json=workout)
        assert r.status_code == 201

    expected = [
        {
            "date": "2026-08-01",
            "session_load": 150.0,
            "acute_load": 150.0,
            "chronic_load": 37.5,
            "acwr": 4.0,
        },
        {
            "date": "2026-08-03",
            "session_load": 270.0,
            "acute_load": 420.0,
            "chronic_load": 105.0,
            "acwr": 4.0,
        },
        {
            "date": "2026-08-04",
            "session_load": 420.0,
            "acute_load": 840.0,
            "chronic_load": 210.0,
            "acwr": 4.0,
        },
        {
            "date": "2026-08-10",
            "session_load": 210.0,
            "acute_load": 630.0,
            "chronic_load": 262.5,
            "acwr": 2.4,
        },
    ]

    r_history = client.get("/metrics/history")
    assert r_history.status_code == 200
    assert r_history.json() == expected

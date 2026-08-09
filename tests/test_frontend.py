from importlib import import_module


def test_frontend_helpers():
    app = import_module("src.frontend.app")
    assert app.BASE_URL_DEFAULT == "http://localhost:8000"
    assert app.recommendation_color("push") == "#4CAF50"
    assert app.recommendation_color("hold") == "#FFC107"
    assert app.recommendation_color("rest") == "#F44336"
    assert app.recommendation_color("unknown") == "#90A4AE"


def test_dashboard_uses_metrics_history(monkeypatch):
    app = import_module("src.frontend.app")
    history_payload = [
        {
            "date": "2026-08-01",
            "session_load": 150.0,
            "acute_load": 150.0,
            "chronic_load": 37.5,
            "acwr": 4.0,
        }
    ]
    chart_args = {}

    def fake_fetch_json(base_url: str, path: str):
        if path == "/workouts":
            return []
        if path == "/metrics":
            return {"acute_load": 150.0, "chronic_load": 37.5, "acwr": 4.0}
        if path == "/recommendation":
            return {
                "decision": "push",
                "acwr": 4.0,
                "risk_score": 0.0,
                "explanation": "ACWR below 0.8 indicates undertraining; consider pushing harder.",
            }
        if path == "/metrics/history":
            chart_args["history"] = history_payload
            return history_payload
        raise ValueError(f"Unexpected path: {path}")

    def fake_line_chart(data, x=None, y=None):
        chart_args["data"] = data
        chart_args["x"] = x
        chart_args["y"] = y

    monkeypatch.setattr(app, "fetch_json", fake_fetch_json)
    monkeypatch.setattr(app, "post_workout", lambda base_url, payload: payload)
    monkeypatch.setattr(app.st, "line_chart", fake_line_chart)

    app.main()

    assert "history" in chart_args, "Frontend should call /metrics/history"
    assert chart_args["data"] == history_payload
    assert chart_args["x"] == "date"
    assert chart_args["y"] == ["session_load", "acwr"]


def test_main_loads_with_mocked_api(monkeypatch):
    app = import_module("src.frontend.app")

    def fake_fetch_json(base_url: str, path: str):
        if path == "/workouts":
            return [
                {"date": "2026-08-04", "duration_min": 60, "rpe": 7, "session_load": 420},
            ]
        if path == "/metrics":
            return {"acute_load": 420.0, "chronic_load": 105.0, "acwr": 4.0}
        if path == "/recommendation":
            return {
                "decision": "rest",
                "acwr": 4.0,
                "risk_score": 1.0,
                "explanation": "ACWR above 1.3 indicates elevated risk of overtraining; consider resting.",
            }
        if path == "/metrics/history":
            return []
        raise ValueError(f"Unexpected path: {path}")

    monkeypatch.setattr(app, "fetch_json", fake_fetch_json)
    monkeypatch.setattr(app, "post_workout", lambda base_url, payload: payload)

    app.main()

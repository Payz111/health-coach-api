from datetime import datetime, timezone

import httpx
import streamlit as st

BASE_URL_DEFAULT = "http://localhost:8000"


def fetch_json(base_url: str, path: str):
    with httpx.Client(base_url=base_url, timeout=5.0) as client:
        r = client.get(path)
        r.raise_for_status()
        return r.json()


def post_workout(base_url: str, payload: dict[str, str | int]) -> dict:
    with httpx.Client(base_url=base_url, timeout=5.0) as client:
        r = client.post("/workouts", json=payload)
        r.raise_for_status()
        return r.json()


def recommendation_color(decision: str) -> str:
    return {
        "push": "#4CAF50",
        "hold": "#FFC107",
        "rest": "#F44336",
    }.get(decision, "#90A4AE")


def render_recommendation_card(recommendation: dict) -> None:
    color = recommendation_color(recommendation.get("decision", ""))
    st.markdown(
        f"<div style='padding: 18px; border-radius: 12px; background: {color}; color: black;'>"
        f"<h3 style='margin:0'>Recommendation: {recommendation.get('decision', 'N/A').upper()}</h3>"
        f"<p style='margin:0.3em 0 0 0'>ACWR: {recommendation.get('acwr', 'N/A')}</p>"
        f"<p style='margin:0.3em 0 0 0'>Risk score: {recommendation.get('risk_score', 'N/A')}</p>"
        f"<p style='margin:0.3em 0 0 0'>{recommendation.get('explanation', '')}</p>"
        f"</div>",
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(page_title="Health Coach Dashboard", layout="wide")
    st.title("Health Coach Dashboard")
    st.write("Log workouts, view training load history, and get a recommendation from the API.")

    base_url = st.text_input("API base URL", value=BASE_URL_DEFAULT)
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("Log a new workout")
        with st.form("workout_form"):
            workout_date = st.date_input("Date", value=datetime.now(timezone.utc).date())
            duration_min = st.number_input("Duration (minutes)", min_value=1, max_value=600, value=60)
            rpe = st.number_input("RPE", min_value=1, max_value=10, value=7)
            workout_type = st.text_input("Type", value="run")
            submitted = st.form_submit_button("Submit workout")

        if submitted:
            payload = {
                "date": workout_date.isoformat(),
                "duration_min": duration_min,
                "rpe": rpe,
                "type": workout_type or "other",
            }
            try:
                created = post_workout(base_url, payload)
                st.success(f"Workout logged: {created.get('date')} ({created.get('session_load')} load)")
            except httpx.HTTPStatusError as exc:
                st.error(f"Failed to log workout: {exc.response.status_code} {exc.response.text}")
            except httpx.HTTPError as exc:
                st.error(f"Could not connect to API: {exc}")

    with col2:
        st.subheader("Quick help")
        st.markdown(
            "- Use the same API base URL as your backend (default is http://localhost:8000).<br>"
            "- Add workouts one at a time and refresh the page to see updated metrics.<br>"
            "- The chart below reflects load and ACWR history computed from workouts returned by the API.",
            unsafe_allow_html=True,
        )

    st.markdown("---")

    try:
        workouts = fetch_json(base_url, "/workouts")
        metrics = fetch_json(base_url, "/metrics")
        recommendation = fetch_json(base_url, "/recommendation")
        history = fetch_json(base_url, "/metrics/history")
    except httpx.HTTPError as exc:
        st.error(f"Unable to load data from API: {exc}")
        return

    st.subheader("Current recommendation")
    render_recommendation_card(recommendation)

    st.subheader("Recent workouts")
    if workouts:
        st.table(workouts)
    else:
        st.info("No workouts yet. Add one above.")

    if history:
        st.subheader("Training load and ACWR over time")
        st.line_chart(history, x="date", y=["session_load", "acwr"])
        st.markdown(
            "*ACWR is calculated from the workout timeline using the same window boundaries as the API.*"
        )
    else:
        st.info("Workout history will appear here after you log your first workout.")

    st.subheader("Current metrics")
    st.metric("Acute load", metrics.get("acute_load", 0))
    st.metric("Chronic load", metrics.get("chronic_load", 0))
    st.metric("ACWR", metrics.get("acwr", 0))


if __name__ == "__main__":
    main()

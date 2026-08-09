from datetime import date, datetime, timezone

from fastapi import APIRouter

from src.ml import metrics as ml_metrics
from src.ml import recommend as ml_recommend
from src.ml import risk as ml_risk

from . import db
from .schemas import Metrics, MetricsPoint, Recommendation, Workout, WorkoutIn

router = APIRouter()


def _round_two(value: float) -> float:
    return round(value, 2)


def _build_explanation(decision: str, acwr: float) -> str:
    if acwr == 0.0:
        return "Not enough history to compute a reliable recommendation."
    if decision == "push":
        return "ACWR below 0.8 indicates undertraining; consider pushing harder."
    if decision == "hold":
        return "ACWR in the optimal zone (0.8–1.3). Continue with your current training load."
    return "ACWR above 1.3 indicates elevated risk of overtraining; consider resting."


@router.get("/health")
def get_health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/workouts", response_model=Workout, status_code=201)
def create_workout(workout_in: WorkoutIn) -> Workout:
    session_load = ml_metrics.session_load(workout_in.duration_min, workout_in.rpe)
    workout_id = db.insert_workout(
        workout_in.date.isoformat(),
        workout_in.duration_min,
        workout_in.rpe,
        workout_in.type,
        float(session_load),
    )
    data = workout_in.model_dump() if hasattr(workout_in, "model_dump") else workout_in.dict()
    return Workout(
        id=workout_id,
        session_load=float(session_load),
        **data,
    )


@router.get("/workouts", response_model=list[Workout])
def list_workouts() -> list[Workout]:
    rows = db.list_workouts()
    return [Workout(**row) for row in rows]


def _today_date() -> date:
    return datetime.now(timezone.utc).date()


@router.get("/metrics", response_model=Metrics)
def get_metrics() -> Metrics:
    workouts = db.list_workouts()
    result = ml_metrics.compute_acwr(workouts, as_of=_today_date())
    return Metrics(
        acute_load=result["acute_load"],
        chronic_load=result["chronic_load"],
        acwr=_round_two(result["acwr"]),
    )


def _aggregate_daily_load(workouts: list[dict]) -> list[dict[str, float | str]]:
    daily_totals: dict[str, float] = {}
    for workout in workouts:
        day = workout["date"]
        daily_totals[day] = daily_totals.get(day, 0.0) + float(workout["session_load"])
    return [{"date": date_str, "session_load": load} for date_str, load in sorted(daily_totals.items())]


@router.get("/metrics/history", response_model=list[MetricsPoint])
def get_metrics_history() -> list[MetricsPoint]:
    workouts = db.list_workouts()
    daily_loads = _aggregate_daily_load(workouts)
    history: list[MetricsPoint] = []

    for point in daily_loads:
        as_of = date.fromisoformat(point["date"])
        result = ml_metrics.compute_acwr(daily_loads, as_of=as_of)
        history.append(
            MetricsPoint(
                date=as_of,
                session_load=point["session_load"],
                acute_load=result["acute_load"],
                chronic_load=result["chronic_load"],
                acwr=_round_two(result["acwr"]),
            )
        )

    return history


@router.get("/recommendation", response_model=Recommendation)
def get_recommendation() -> Recommendation:
    workouts = db.list_workouts()
    result = ml_metrics.compute_acwr(workouts, as_of=_today_date())
    acwr = _round_two(result["acwr"])
    risk_score = _round_two(ml_risk.predict(acwr))
    decision = ml_recommend.decide(acwr)
    explanation = _build_explanation(decision, acwr)
    return Recommendation(
        decision=decision,
        acwr=acwr,
        risk_score=risk_score,
        explanation=explanation,
    )

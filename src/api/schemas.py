from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class WorkoutIn(BaseModel):
    date: date
    duration_min: int = Field(..., ge=1, le=600)
    rpe: int = Field(..., ge=1, le=10)
    type: str = Field("other")


class Workout(WorkoutIn):
    id: int
    session_load: float


class Metrics(BaseModel):
    acute_load: float
    chronic_load: float
    acwr: float


class MetricsPoint(BaseModel):
    date: date
    session_load: float
    acute_load: float
    chronic_load: float
    acwr: float


class Recommendation(BaseModel):
    decision: Literal["push", "hold", "rest"]
    acwr: float
    risk_score: float = Field(..., ge=0, le=1)
    explanation: str

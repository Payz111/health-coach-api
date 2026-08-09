from datetime import date, datetime, timedelta
from typing import Any


def session_load(duration_min: int, rpe: int) -> int:
    """Compute session load as duration_min * rpe.

    Pure function, no side effects.
    """
    return int(duration_min) * int(rpe)


def _parse_date(d: Any) -> date:
    if isinstance(d, date):
        return d
    if isinstance(d, datetime):
        return d.date()
    if isinstance(d, str):
        return datetime.fromisoformat(d).date()
    raise TypeError(f"Unsupported date type: {type(d)!r}")


def compute_acwr(workouts: list[dict[str, Any]], as_of: date) -> dict[str, float]:
    """Compute acute load (7d sum), chronic load (mean weekly over 28d), and ACWR.

    Workouts is an iterable of dict-like objects containing at least:
      - date (ISO string or date)
      - duration_min (int)
      - rpe (int)

    as_of is a date object representing the endpoint of the windows (inclusive).

    Window boundaries: last 7 days = [as_of - 6 days, as_of]; last 28 days = [as_of - 27 days, as_of].
    chronic_load = (sum of session_load over last 28 days) / 4.0
    acwr = acute_load / chronic_load  (if chronic_load == 0 -> acwr == 0.0)
    """
    if not isinstance(as_of, date):
        raise TypeError("as_of must be a date")

    acute_start = as_of - timedelta(days=6)
    chronic_start = as_of - timedelta(days=27)

    acute_total = 0
    chronic_total = 0

    for w in workouts:
        d = _parse_date(w.get("date"))
        load_val = w.get("session_load")
        if load_val is None:
            load_val = session_load(w.get("duration_min", 0), w.get("rpe", 0))
        load = float(load_val)
        if chronic_start <= d <= as_of:
            chronic_total += load
        if acute_start <= d <= as_of:
            acute_total += load

    chronic_load = chronic_total / 4.0
    if chronic_load == 0:
        acwr = 0.0
    else:
        acwr = acute_total / chronic_load

    return {
        "acute_load": float(acute_total),
        "chronic_load": float(chronic_load),
        "acwr": float(acwr),
    }

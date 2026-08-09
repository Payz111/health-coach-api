# acwr-metrics — training-load formulas (authoritative)

session_load = duration_min * rpe

acute_load   = sum of session_load over the last 7 days (including today)
chronic_load = (sum of session_load over the last 28 days) / 4   # mean weekly load
acwr         = acute_load / chronic_load        # if chronic_load == 0 -> acwr = 0.0

Recommendation thresholds (decision from acwr):
    acwr  < 0.8            -> "push"   (undertraining)
    0.8 <= acwr <= 1.3     -> "hold"   (optimal zone)
    acwr  > 1.3            -> "rest"   (injury-risk zone)
    acwr == 0.0            -> "hold"   (not enough history; explain this)

risk_score in [0, 1]: monotonically increasing with distance of acwr above 1.0.
MVP heuristic: risk_score = clamp((acwr - 1.0) / 0.5, 0, 1). Replace with a model later.

Rounding: round acwr and risk_score to 2 decimals in API responses.

Window boundaries (inclusive of today, day-based):
- acute  = workouts where 0 <= (as_of - date_in_days) <= 6   (i.e. today + 6 prior days)
- chronic = workouts where 0 <= (as_of - date_in_days) <= 27  (last 28 days), summed then / 4
- A workout exactly 7 days old is NOT in acute; a workout exactly 28 days old is NOT in chronic.

Metrics history semantics:
- /metrics/history returns one MetricsPoint per unique workout date, ascending by date.
- session_load is the total load for that date.
- acute_load, chronic_load, and acwr are computed as-of that date using the same windows as /metrics.

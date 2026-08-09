def predict(acwr: float) -> float:
    """Heuristic risk score in [0,1].

    MVP heuristic from acwr-metrics skill:
      risk_score = clamp((acwr - 1.0) / 0.5, 0, 1)

    Returns a float between 0 and 1.
    """
    try:
        a = float(acwr)
    except (TypeError, ValueError):
        raise TypeError("acwr must be numeric")

    score = (a - 1.0) / 0.5
    if score < 0:
        score = 0.0
    if score > 1:
        score = 1.0
    return float(score)



def decide(acwr: float) -> str:
    """Return recommendation decision from ACWR per acwr-metrics skill.

    Rules:
      - acwr == 0.0 -> "hold" (not enough history)
      - acwr < 0.8 -> "push"
      - 0.8 <= acwr <= 1.3 -> "hold"
      - acwr > 1.3 -> "rest"
    """
    try:
        a = float(acwr)
    except (TypeError, ValueError):
        raise TypeError("acwr must be numeric")

    # explicit acwr == 0 rule
    if a == 0.0:
        return "hold"
    if a < 0.8:
        return "push"
    if a <= 1.3:
        return "hold"
    return "rest"

"""
Calibration helpers for mapping similarity/score to calibrated percentages.
"""
from math import exp
from typing import Union


def calibrate_sigmoid(x: float, k: float = 10.0, t: float = 0.5) -> float:
    """
    Map a normalized score x in [0,1] to a percentage [0,100] using a sigmoid:

    pct = 100 * (1 / (1 + exp(-k*(x - t))))

    Args:
        x: input normalized score (0..1). Values outside will be clipped.
        k: steepness
        t: threshold (center)

    Returns:
        percentage in range [0, 100]
    """
    try:
        # Clip input
        x = max(0.0, min(1.0, float(x)))
        val = 1.0 / (1.0 + exp(-k * (x - t)))
        return float(val * 100.0)
    except Exception:
        return 0.0


def calibrate_from_cosine(sim: float, k: float = 10.0, t: float = 0.5) -> float:
    """
    Convenience helper: map cosine similarity in [-1,1] to calibrated percent.
    """
    # convert to 0..1
    x = (sim + 1.0) / 2.0
    return calibrate_sigmoid(x, k=k, t=t)

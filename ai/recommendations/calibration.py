"""
Calibration helper for sigmoid-based score mapping.
Maps raw similarity scores to natural percentages (0-100).
"""

import numpy as np
from math import exp


class ScoreCalibrator:
    """Calibrate raw similarity scores to natural percentages using sigmoid"""
    
    def __init__(self, k: float = 5.0, threshold: float = 0.5):
        """
        Args:
            k: steepness of sigmoid curve (higher = steeper transition)
            threshold: midpoint where sigmoid crosses 50%
        """
        self.k = k
        self.threshold = threshold
    
    def calibrate(self, raw_score: float) -> float:
        """
        Map raw similarity (typically 0-1 or 0-100) to calibrated percentage (0-100).
        
        Uses sigmoid: pct = 100 / (1 + exp(-k * (raw - threshold)))
        
        Args:
            raw_score: raw similarity or combined score (0-100 range assumed)
        
        Returns:
            calibrated percentage (0-100)
        """
        # Normalize to [0, 1] if in [0, 100]
        if raw_score > 1.0:
            normalized = raw_score / 100.0
        else:
            normalized = raw_score
        
        # Apply sigmoid
        try:
            sigmoid_val = 1.0 / (1.0 + exp(-self.k * (normalized - self.threshold)))
        except OverflowError:
            # Handle extreme values
            sigmoid_val = 1.0 if normalized > self.threshold else 0.0
        
        # Scale back to [0, 100]
        calibrated = sigmoid_val * 100.0
        
        return min(100.0, max(0.0, calibrated))
    
    def batch_calibrate(self, raw_scores: list) -> list:
        """Calibrate multiple scores at once"""
        return [self.calibrate(s) for s in raw_scores]


# Default calibrator instance
_default_calibrator = ScoreCalibrator(k=5.0, threshold=0.5)


def calibrate_score(raw_score: float, k: float = 5.0, threshold: float = 0.5) -> float:
    """
    Convenience function to calibrate a single score.
    
    Args:
        raw_score: raw similarity (0-1 or 0-100)
        k: sigmoid steepness (default 5.0)
        threshold: sigmoid midpoint (default 0.5)
    
    Returns:
        calibrated percentage (0-100)
    
    Examples:
        >>> calibrate_score(0.9, k=5.0, threshold=0.5)  # Strong match
        92.1
        >>> calibrate_score(0.7, k=5.0, threshold=0.5)  # Good match
        73.1
        >>> calibrate_score(0.5, k=5.0, threshold=0.5)  # Moderate (50%)
        50.0
    """
    calibrator = ScoreCalibrator(k=k, threshold=threshold)
    return calibrator.calibrate(raw_score)

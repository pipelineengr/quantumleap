"""
CUSUM-based drift detection for T1 sweep.
"""

from typing import Dict, Any, List
import numpy as np

def cusum_drift_detect(data: List[float], target: float, std: float, h: float = 5.0) -> Dict[str, Any]:
    """
    Basic two-sided CUSUM drift detector.

    Args:
        data: Sequence of T1 values in seconds.
        target: Baseline T1 in seconds.
        std: Estimated standard deviation.
        h: Threshold factor.

    Returns:
        dict with drift metadata.
    """
    if len(data) < 2:
        return {"drift_index": None, "direction": None}

    if std <= 0:
        std = 1e-12

    k = 0.5 * std
    h_abs = h * std

    s_pos = 0.0
    s_neg = 0.0

    for i, x in enumerate(data):
        s_pos = max(0.0, s_pos + (x - target - k))
        s_neg = max(0.0, s_neg + (target - x - k))

        if s_pos > h_abs:
            return {"drift_index": i, "direction": "positive"}

        if s_neg > h_abs:
            return {"drift_index": i, "direction": "negative"}

    return {"drift_index": None, "direction": None}

class T1DriftDetector:
    def __init__(
        self,
        baseline_t1: float,
        std: float = None,
        h: float = 5.0,
        calibrate_threshold_microseconds: float = 40.0,
        hardware_fail_threshold_microseconds: float = 30.0,
    ):
        """
        Args:
            threshold: decision threshold for CUSUM alarm
            drift_scale: expected shift size in std-dev units
        """
        self.baseline_t1 = baseline_t1
        self.std = std
        self.h = h
        self.t1_history = []

        self.calibrate_threshold = calibrate_threshold_microseconds * 1e-6
        self.hardware_fail_threshold = hardware_fail_threshold_microseconds * 1e-6

    def add_t1(self, value: float):
        print(f"Adding fitted T1 value: {value * 1e6:.2f} microseconds")
        self.t1_history.append(value)

    def detect_drift(self) -> Dict[str, Any]:
        if not self.t1_history:
            return {
                "drift_detected": False,
                "index": None,
                "direction": None,
                "action": "continue_monitoring",
                "current_t1": None,
            }

        current_t1 = self.t1_history[-1]

        if current_t1 <= self.hardware_fail_threshold:
            return {
                "drift_detected": True,
                "index": len(self.t1_history) - 1,
                "direction": "negative",
                "action": "hardware_failed",
                "current_t1": current_t1,
                "current_t1_microseconds": current_t1 * 1e6,
                "baseline_t1_microseconds": self.baseline_t1 * 1e6,
                "reason": "hard_threshold_breach",
            }

        if current_t1 <= self.calibrate_threshold:
            return {
                "drift_detected": True,
                "index": len(self.t1_history) - 1,
                "direction": "negative",
                "action": "calibrate",
                "current_t1": current_t1,
                "current_t1_microseconds": current_t1 * 1e6,
                "baseline_t1_microseconds": self.baseline_t1 * 1e6,
                "reason": "hard_threshold_breach",
            }

        if len(self.t1_history) < 5:  #Assumes there's no history for drift until 5 iterations has passed
            return {
                "drift_detected": False,
                "index": None,
                "direction": None,
                "action": "continue_monitoring",
                "current_t1": current_t1,
                "current_t1_microseconds": current_t1 * 1e6,
            }

        if self.std is None:
            baseline_slice = self.t1_history[: min(5, len(self.t1_history))]
            self.std = float(np.std(baseline_slice))
            if self.std <= 0:
                self.std = 1e-12

        result = cusum_drift_detect(
            data=self.t1_history,
            target=self.baseline_t1,
            std=self.std,
            h=self.h,
        )

        if result["drift_index"] is None:
            return {
                "drift_detected": False,
                "index": None,
                "direction": None,
                "action": "continue_monitoring",
                "current_t1": current_t1,
                "current_t1_microseconds": current_t1 * 1e6,
            }

        return {
            "drift_detected": True,
            "index": result["drift_index"],
            "direction": result["direction"],
            "action": "continue_monitoring",
            "current_t1": current_t1,
            "current_t1_microseconds": current_t1 * 1e6,
            "baseline_t1_microseconds": self.baseline_t1 * 1e6,
            "reason": "cusum_detected",
        }
from typing import Dict, Any, List
import numpy as np

from quantumleap.experiments.base import Experiment


class PerQubitT1Experiment(Experiment):
    def __init__(self, config: Dict[str, Any]):
        self.config = config

    def run(self, instrument) -> Dict[str, Any]:
        delay_min, delay_max = self.config["delay_bounds"]
        num_points = self.config["num_points"]
        shots = self.config["shots_per_point"]

        pulse_amplitude = self.config.get("pulse_amplitude", 1.0)
        pulse_duration = self.config.get("pulse_duration", 20e-9)

        delays = np.linspace(delay_min, delay_max, num_points)
        points: List[Dict[str, Any]] = []

        for delay in delays:
            instrument.send_pulse(
                amplitude=float(pulse_amplitude),
                duration=float(pulse_duration),
            )

            raw_measurement = instrument.read_state(
                delay=float(delay),
                shots=int(shots),
            )

            counts = raw_measurement["counts"]
            summary = instrument.summarize_counts(counts)

            points.append(
                {
                    "delay": float(delay),
                    "shots": int(shots),
                    "pulse_amplitude": float(pulse_amplitude),
                    "pulse_duration": float(pulse_duration),
                    "mean_p1": float(summary["mean_p1"]),
                    "counts": counts,
                }
            )

        return {
            "experiment_type": "t1_sweep_single_qubit",
            "delay_times": [float(d) for d in delays],
            "points": points,
        }

    def fit(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        delays = np.array(raw_data["delay_times"], dtype=float)
        probs = np.array([p["mean_p1"] for p in raw_data["points"]], dtype=float)

        probs = np.clip(probs, 1e-6, 1.0)

        if len(delays) < 2:
            return {"fit_status": "failed", "T1": None}

        try:
            y = np.log(probs)
            slope, intercept = np.polyfit(delays, y, 1)

            if slope >= 0:
                return {"fit_status": "failed", "T1": None}

            t1 = float(-1.0 / slope)

            return {
                "fit_status": "success",
                "T1": t1,
                "T1_microseconds": t1 * 1e6,
                "slope": float(slope),
                "intercept": float(intercept),
            }
        except Exception:
            return {"fit_status": "failed", "T1": None}
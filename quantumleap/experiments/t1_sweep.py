"""
T1 Calibration

It:
- Runs a T1 sweep on a SimulatedQubit instrument with 10 qubits.
- Sweeps a delay time (wait) between excited state preparation and measurement.
- Uses scipy.optimize.curve_fit to fit exponential decay and extract T1.
- Logs the raw data and result via your storage module.
"""

from typing import Dict, Any
import numpy as np
from scipy.optimize import curve_fit
from quantumleap.experiments.base import Experiment

def exp_decay(t, A, T1, C):
    """
    Exponential decay model for T1.

    y = A * exp(-t / T1) + C
    """
    return A * np.exp(-t / T1) + C

class T1Experiment(Experiment):
    def run(self, instrument) -> Dict[str, Any]:
        num_points = self.config["num_points"]
        delay_bounds = self.config["delay_bounds"]
        shots_per_point = self.config.get("shots_per_point", 256)

        pulse_amplitude = self.config.get("pulse_amplitude", 1.0)
        pulse_duration = self.config.get("pulse_duration", 20e-9)

        delay_times = np.linspace(delay_bounds[0], delay_bounds[1], num_points)

        mean_p1_values = []
        per_qubit_history = {q: [] for q in instrument.active_qubits}

        for idx, delay in enumerate(delay_times):
            print(f"\n[Experiment] Point {idx + 1}/{num_points}")
            print(f"[Experiment] Delay value: {delay * 1e6:.2f} microseconds")

            instrument.send_pulse(
                amplitude=float(pulse_amplitude),
                duration=float(pulse_duration),
            )

            measurement = instrument.read_state(
                delay=float(delay),
                shots=int(shots_per_point),
            )

            summary = instrument.summarize_counts(measurement["counts"])

            mean_p1_values.append(summary["mean_p1"])

            for q in instrument.active_qubits:
                per_qubit_history[q].append(summary["per_qubit_p1"][q])

        raw_data = {
            "delay_times": delay_times.tolist(),
            "mean_p1": mean_p1_values,
            "per_qubit_history": per_qubit_history,
            "active_qubits": instrument.active_qubits,
            "shots_per_point": shots_per_point,
            "pulse_amplitude": pulse_amplitude,
            "pulse_duration": pulse_duration,
        }

        print("\n[Experiment] Raw data collection complete.")
        print(f"[Experiment] Mean P(1) values: {mean_p1_values}")

        return raw_data

    def fit(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        print("\n[Fit] Fitting exponential decay to mean active-qubit survival...")

        t = np.array(raw_data["delay_times"], dtype=float)
        y = np.array(raw_data["mean_p1"], dtype=float)

        A0 = max(y) - min(y) if len(y) > 1 else 0.5
        tau0 = np.median(t) if len(t) > 0 else 100e-6
        C0 = min(y) if len(y) > 0 else 0.0

        print(f"[Fit] Initial guess A={A0:.4f}, tau={tau0:.8f}, C={C0:.4f}")

        try:
            popt, _ = curve_fit(
                exp_decay,
                t,
                y,
                p0=[A0, tau0, C0],
                bounds=([0.0, 1e-7, 0.0], [1.5, 1.0, 1.0]),
                maxfev=10000,
            )

            A_fit, tau_fit, C_fit = popt

            print(f"[Fit] Success: tau = {tau_fit * 1e6:.2f} microseconds")

            return {
                "fit_status": "success",
                "A": float(A_fit),
                "T1": float(tau_fit),
                "C": float(C_fit),
            }

        except Exception as e:
            print(f"[Fit] Fit failed: {e}")

            return {
                "fit_status": "fail",
                "A": None,
                "T1": None,
                "C": None,
            }
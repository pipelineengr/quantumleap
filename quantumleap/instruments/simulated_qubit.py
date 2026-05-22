"""
Create a simulated 10-qubit system

It uses Qiskit's thermal_relaxation_error to simulate the T1 relaxation of a real qubit.
The `t1` parameter slowly degrades over time, simulating physical hardware drift.
"""

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, thermal_relaxation_error
from quantumleap.instruments.base import Instrument
import time
import numpy as np

class SimulatedQubit(Instrument):
    """
    Simulated 10-qubit instrument.

    Active qubits:
        [0, 2, 4, 6, 8]

    Behavior:
    - connect() / disconnect() behave like a hardware driver.
    - read_counts() runs the 10-qubit circuit and returns counts.
    - read_state() returns a summarized health metric for convenience.
    """

    def __init__(
        self,
        initial_t1: float = 100e-6,
        t1_degradation_rate: float = 1e-8,
        num_qubits: int = 10,
        active_qubits=None,
    ):
        if active_qubits is None:
            active_qubits = [0, 2, 4, 6, 8]

        self.initial_t1 = initial_t1
        self.current_t1 = initial_t1
        self.t1_degradation_rate = t1_degradation_rate

        self.calibration_count = 0
        self.last_calibration_time = None

        self.control_gain = 1.0
        self.max_control_gain = 1.35
        self.control_history = []

        self.num_qubits = num_qubits
        self.num_clbits = num_qubits
        self.active_qubits = active_qubits

        self.is_connected = False
        self._simulator = None
        self._t2 = 50e-6
        self._gate_time = 10e-6
        self._last_read_time = time.time()

        self.last_pulse_amplitude = 0.0
        self.last_pulse_duration = 0.0

    def connect(self):          # Simulate opening a hardware connection.
        print("\n[Instrument] Connecting to simulated 10-qubit hardware...")
        self.is_connected = True
        self._simulator = AerSimulator()
        print("[Instrument] Connected.")

    def disconnect(self):       # Simulate closing a hardware connection.
        print("\n[Instrument] Disconnecting simulated hardware...")
        self.is_connected = False
        self._simulator = None
        print("[Instrument] Disconnected.")

    def send_pulse(self, amplitude: float, duration: float):
        """
        Simulate sending a control pulse to the hardware.

        Args:
            amplitude: Pulse amplitude.
            duration: Pulse duration in seconds.
        """
        if not self.is_connected:
            raise RuntimeError("Instrument is not connected.")

        self.last_pulse_amplitude = float(amplitude)
        self.last_pulse_duration = float(duration)

        print(
            f"[Instrument] Sending pulse: amplitude={amplitude:.4f}, "
            f"duration={duration:.8f} s"
        )

    def calibrate(self):
        """
        Calibrate the simulated hardware.

        What calibration means in this project:
        - restore T1 to a healthy baseline,
        - By measure the device, sweep control settings,
        - choosing the best setting, apply it, and verify improvement.

        Returns:
            dict with calibration metadata
        """
        if not self.is_connected:
            raise RuntimeError("Cannot calibrate because instrument is not connected.")

        calibration_start_time = time.time()
        raw_t1_before = self.current_t1
        control_gain_before = self.control_gain
        effective_t1_before = min(self.current_t1 * self.control_gain, self.initial_t1)

        print("[Calibration] Step 1/6: Snapshot current hardware state")
        print(f"[Calibration] - Raw hardware T1: {raw_t1_before * 1e6:.2f} microseconds")
        print(f"[Calibration] - Current control_gain: {control_gain_before:.3f}")
        print(f"[Calibration] - Effective T1 before calibration: {effective_t1_before * 1e6:.2f} microseconds")
        print(f"[Calibration] - Healthy target ceiling: {self.initial_t1 * 1e6:.2f} microseconds")

        print("\n[Calibration] Step 2/6: Measure pre-calibration device performance")
        pre_checks = []
        for i in range(3):
            print(f"[Calibration]   Pre-check {i + 1}/3")
            counts = self.read_counts(shots=128)
            summary = self.summarize_counts(counts)
            pre_checks.append(summary["mean_p1"])
            print(f"[Calibration]   Mean P(1): {summary['mean_p1']:.4f}")

        avg_pre_p1 = sum(pre_checks) / len(pre_checks)
        print(f"[Calibration] - Average pre-calibration mean P(1): {avg_pre_p1:.4f}")

        print("\n[Calibration] Step 3/6: Sweep candidate control settings")
        print("[Calibration] - Simulating pulse-amplitude / timing / readout retuning")

        candidate_gains = [1.00, 1.05, 1.10, 1.15, 1.20, 1.25, 1.30, 1.35]
        candidate_results = []

        for gain in candidate_gains:
            candidate_effective_t1 = min(self.current_t1 * gain, self.initial_t1)

            # Proxy score:
            # Larger effective T1 is better, but we lightly penalize aggressive control gain
            # so the calibration doesn't always pick the absolute max unless it helps enough.
            penalty = 0.02 * (gain - 1.0)
            score = candidate_effective_t1 / self.initial_t1 - penalty

            print(
                f"[Calibration]   Candidate gain={gain:.2f} -> "
                f"effective T1={candidate_effective_t1 * 1e6:.2f} us | "
                f"score={score:.4f}"
            )

            candidate_results.append({
                "gain": gain,
                "effective_t1": candidate_effective_t1,
                "score": score,
            })

            time.sleep(0.1)

        print("\n[Calibration] Step 4/6: Select best control setting")
        best = max(candidate_results, key=lambda x: x["score"])
        best_gain = min(best["gain"], self.max_control_gain)
        best_effective_t1 = best["effective_t1"]

        print(f"[Calibration] - Selected gain: {best_gain:.2f}")
        print(f"[Calibration] - Predicted effective T1 after tuning: {best_effective_t1 * 1e6:.2f} microseconds")

        print("\n[Calibration] Step 5/6: Apply tuned setting gradually")
        restore_steps = 5
        gain_step = (best_gain - self.control_gain) / restore_steps

        for step in range(restore_steps):
            self.control_gain += gain_step
            self.control_gain = min(self.control_gain, self.max_control_gain)

            current_effective_t1 = min(self.current_t1 * self.control_gain, self.initial_t1)

            print(
                f"[Calibration]   Apply step {step + 1}/{restore_steps} -> "
                f"control_gain={self.control_gain:.3f}, "
                f"effective T1={current_effective_t1 * 1e6:.2f} us"
            )

            time.sleep(0.15)

        self._last_read_time = time.time()

        print("\n[Calibration] Step 6/6: Verify post-calibration performance")
        post_checks = []
        for i in range(3):
            print(f"[Calibration]   Post-check {i + 1}/3")
            counts = self.read_counts(shots=128)
            summary = self.summarize_counts(counts)
            post_checks.append(summary["mean_p1"])
            print(f"[Calibration]   Mean P(1): {summary['mean_p1']:.4f}")

        avg_post_p1 = sum(post_checks) / len(post_checks)

        self.calibration_count += 1
        self.last_calibration_time = time.time()

        raw_t1_after = self.current_t1
        effective_t1_after = min(self.current_t1 * self.control_gain, self.initial_t1)

        self.control_history.append({
            "timestamp": self.last_calibration_time,
            "gain_before": control_gain_before,
            "gain_after": self.control_gain,
            "raw_t1_before": raw_t1_before,
            "raw_t1_after": raw_t1_after,
            "effective_t1_before": effective_t1_before,
            "effective_t1_after": effective_t1_after,
            "avg_pre_p1": avg_pre_p1,
            "avg_post_p1": avg_post_p1,
        })

        elapsed = self.last_calibration_time - calibration_start_time

        print("\n[Calibration] COMPLETE")
        print(f"[Calibration] - Raw T1 before:        {raw_t1_before * 1e6:.2f} microseconds")
        print(f"[Calibration] - Raw T1 after:         {raw_t1_after * 1e6:.2f} microseconds")
        print(f"[Calibration] - Effective T1 before:  {effective_t1_before * 1e6:.2f} microseconds")
        print(f"[Calibration] - Effective T1 after:   {effective_t1_after * 1e6:.2f} microseconds")
        print(f"[Calibration] - Mean P(1) before:     {avg_pre_p1:.4f}")
        print(f"[Calibration] - Mean P(1) after:      {avg_post_p1:.4f}")
        print(f"[Calibration] - control_gain before:  {control_gain_before:.3f}")
        print(f"[Calibration] - control_gain after:   {self.control_gain:.3f}")
        print(f"[Calibration] - Total calibrations:   {self.calibration_count}")
        print(f"[Calibration] - Duration:             {elapsed:.2f} seconds")
        print("=" * 70)

        return {
            "status": "success",
            "raw_t1_before": raw_t1_before,
            "raw_t1_before_microseconds": raw_t1_before * 1e6,
            "raw_t1_after": raw_t1_after,
            "raw_t1_after_microseconds": raw_t1_after * 1e6,
            "effective_t1_before": effective_t1_before,
            "effective_t1_before_microseconds": effective_t1_before * 1e6,
            "effective_t1_after": effective_t1_after,
            "effective_t1_after_microseconds": effective_t1_after * 1e6,
            "control_gain_before": control_gain_before,
            "control_gain_after": self.control_gain,
            "avg_pre_p1": avg_pre_p1,
            "avg_post_p1": avg_post_p1,
            "calibration_count": self.calibration_count,
            "timestamp": self.last_calibration_time,
            "duration_seconds": elapsed,
            "best_candidate_gain": best_gain,
        }

    def _degrade_t1(self):
        """
        Slowly degrade T1 over elapsed time, using this so the hardware 
        appears to age naturally as the monitor runs.
        """
        current_time = time.time()
        elapsed = current_time - self._last_read_time
        self._last_read_time = current_time

        reduction = self.t1_degradation_rate * elapsed
        min_t1 = 15e-6

        self.current_t1 = max(self.current_t1 - reduction, min_t1)

        print(
            f"[Degradation] Current T1 = {self.current_t1 * 1e6:.2f} microseconds"
        )

    def _build_noise_model(self) -> NoiseModel:
        """
        Build a thermal relaxation noise model supported by Qiskit Aer
        for all qubits in the 10-qubit device.

        - current_t1 is the underlying hardware state.
        - control_gain is the quality of calibration / pulse tuning.
        - effective_t1 is what the experiment actually experiences.
        """
        noise_model = NoiseModel()

        # Make sure T2 is physically valid for the current T1.
        effective_t1 = min(self.current_t1 * self.control_gain, self.initial_t1)
        effective_t2 = min(self._t2, 2 * self.current_t1)

        print(
            f"[NoiseModel] Raw T1 = {self.current_t1 * 1e6:.2f} us | "
            f"control_gain = {self.control_gain:.3f} | "
            f"effective T1 = {effective_t1 * 1e6:.2f} us"
        )

        error_1q = thermal_relaxation_error(
            t1=self.current_t1,
            t2=effective_t2,
            time=self._gate_time,
            excited_state_population=0
        )

        # Apply this error to common 1-qubit basis operations.
        noise_model.add_all_qubit_quantum_error(
            error_1q,
            ["id", "x", "sx", "u1", "u2", "u3"]
        )

        return noise_model

    def _build_circuit(self) -> QuantumCircuit:
        """
        Build the exact working circuit you specified.

        Circuit:
            qc = QuantumCircuit(10, 10)
            x on [0, 2, 4, 6, 8]
            measure those same qubits to matching classical bits
        """
        qc = QuantumCircuit(self.num_qubits, self.num_clbits)

        print("[Circuit] Building 10-qubit circuit...")
        print(f"[Circuit] Active qubits: {self.active_qubits}")

        for i in self.active_qubits:
            qc.x(i)

        for i in self.active_qubits:
            qc.measure(i, i)

        print("[Circuit] Circuit diagram:")
        print(qc)

        return qc

    def read_counts(self, shots: int = 256):
        """
        Run the active 10-qubit circuit and return counts.

        Returns:
            dict like {'0101010000': 23, ...}

        Important note:
        Qiskit returns bitstrings corresponding to classical register state.
        Because we only measure selected classical bits, other bits stay 0.
        """
        if not self.is_connected:
            raise RuntimeError("Instrument is not connected.")

        self._degrade_t1()

        noise_model = self._build_noise_model()
        simulator = AerSimulator(noise_model=noise_model)

        qc = self._build_circuit()
        compiled = transpile(qc, simulator)

        print(f"[Read] Running simulator for {shots} shots...")
        job = simulator.run(compiled, shots=shots)
        result = job.result()
        counts = result.get_counts(qc)

        print(f"[Read] Raw counts: {counts}")
        return counts

    def summarize_counts(self, counts: dict):
        """
        Convert raw counts into per-qubit survival probabilities.

        For each active qubit:
        - Probability of 1 = fraction of shots where that classical bit is 1

        Also returns the mean survival across active qubits.
        """
        total_shots = sum(counts.values())

        per_qubit_p1 = {q: 0.0 for q in self.active_qubits}

        for bitstring, freq in counts.items():
            reversed_bits = bitstring[::-1]

            for q in self.active_qubits:
                if reversed_bits[q] == "1":
                    per_qubit_p1[q] += freq / total_shots

        mean_p1 = sum(per_qubit_p1.values()) / len(per_qubit_p1)

        print("[Summary] Per-qubit P(1):")
        for q, p in per_qubit_p1.items():
            print(f"   qubit {q}: {p:.4f}")

        print(f"[Summary] Mean active-qubit survival P(1): {mean_p1:.4f}")

        return {
            "per_qubit_p1": per_qubit_p1,
            "mean_p1": mean_p1,
            "shots": total_shots,
        }

    def read_state(self, delay: float, shots: int) -> float:
        """
        Measure the qubit state after a delay following the last excitation pulse.

        Args:
            delay: Relaxation delay in seconds.
            shots: Number of repeated measurements.

        Returns:
            dict with delay, shots, counts, effective_t1, and last pulse metadata.
        """
        if not self.is_connected:
            raise RuntimeError("Instrument is not connected.")

        delay = float(delay)
        shots = int(shots)

        effective_t1 = max(min(self.current_t1 * self.control_gain, self.initial_t1), 1e-12)

        excited_scale = min(max(self.last_pulse_amplitude, 0.0), 1.0)
        excited_prob = excited_scale * np.exp(-delay / effective_t1)
        excited_prob = min(max(float(excited_prob), 0.0), 1.0)

        counts = {}

        for _ in range(shots):
            bits = ["0"] * self.num_qubits
            for q in self.active_qubits:
                state = "1" if np.random.random() < excited_prob else "0"
                bits[self.num_qubits - 1 - q] = state
            bitstring = "".join(bits)
            counts[bitstring] = counts.get(bitstring, 0) + 1

        self.current_t1 = max(self.current_t1 - self.t1_degradation_rate, 15e-6)

        return {
            "delay": delay,
            "shots": shots,
            "counts": counts,
            "effective_t1": effective_t1,
            "pulse_amplitude": self.last_pulse_amplitude,
            "pulse_duration": self.last_pulse_duration,
        }
from quantumleap.instruments.simulated_qubit import SimulatedQubit
from quantumleap.calibration.monitoring import CalibrationMonitoring

instrument = SimulatedQubit(
    initial_t1=100e-6,
    t1_degradation_rate=5e-8,
    num_qubits=10,
    active_qubits=[0, 2, 4, 6, 8],
)

config = {
    "delay_bounds": [1e-6, 300e-6],
    "num_points": 6,
    "shots_per_point": 128,
}

monitor = CalibrationMonitoring(
    instrument=instrument,
    experiment_config=config,
    baseline_t1=100e-6,
    interval_seconds=0.2,
    output_dir="output",
    calibrate_threshold_microseconds=40.0,
    hardware_fail_threshold_microseconds=30.0,
    api_version="v1",
)

result = monitor.run(n_iterations=100)

print("\nFinal status:", result["status"])
print("Aggregate T1 history (us):", [round(v * 1e6, 2) for v in result["t1_history"]])
print("Last per-qubit T1:", result["last_per_qubit_t1"])
print("Event log:", result["event_log_path"])
print("Summary:", result["summary_path"])
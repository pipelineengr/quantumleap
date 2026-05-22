
"""
Testing device connection, run and disconnection
"""
from quantumleap.instruments.simulated_qubit import SimulatedQubit
from quantumleap.experiments.t1_sweep import T1Experiment

config = {
    "delay_bounds": [1e-6, 300e-6],
    "num_points": 6,
    "shots_per_point": 128,
}

instrument = SimulatedQubit(
    initial_t1=100e-6,
    t1_degradation_rate=1e-8,
    num_qubits=10,
    active_qubits=[0, 2, 4, 6, 8],
)

instrument.connect()

exp = T1Experiment(config)
raw_data = exp.run(instrument)
fit_result = exp.fit(raw_data)

instrument.disconnect()

print("\n[Test] Final fit result:")
print(fit_result)
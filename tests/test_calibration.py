from quantumleap.instruments.simulated_qubit import SimulatedQubit
import time

instrument = SimulatedQubit(
    initial_t1=100e-6,
    t1_degradation_rate=0.001,
    num_qubits=10,
    active_qubits=[0, 2, 4, 6, 8],
)

instrument.connect()

for i in range(5):
    print(f"\nIteration {i + 1}/5")
    mean_p1 = instrument.read_state()
    print(f"Mean P(1) = {mean_p1:.4f}")
    time.sleep(1.0)

print("\n--- First read ---")
instrument.read_state()

print("\n--- Calibration ---")
cal_result = instrument.calibrate()
print(cal_result)

print("\n--- Second read after calibration ---")
instrument.read_state()

instrument.disconnect()
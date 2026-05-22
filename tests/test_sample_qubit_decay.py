"""
Test file for qubit decay functions
"""
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, thermal_relaxation_error

print("The qubits are excited to '1' state. We will simulate it multiple times.")
print("Each time, the hardware's T1 health gets worse (the time it can hold energy drops).")
print("-" * 70)

# We want the qubit to be exactly '1' to start, not 50/50.
# An 'X' gate is the quantum equivalent of a NOT gate (flips 0 to 1).
print("\nCreating a 10-qubit circuit...")
qc = QuantumCircuit(10, 10)

print("\nFlipping the even qubits to 1")
for i in [0, 2, 4, 6, 8]:
    qc.x(i)

print("\nMeasuring the qubits...")
for i in [0, 2, 4, 6, 8]:
    qc.measure(i, i)

# Start with a very healthy T1 (100 microseconds), drop it down to terrible health (5 microseconds)
t1_health_values = [0.000100, 0.000090, 0.000080, 0.000070, 0.000060, 0.000050, 0.000040, 0.000030, 0.000020]
T2 = 0.00005   
TIME = 0.00001 # Gate time is 10 microseconds

for i, current_t1 in enumerate(t1_health_values):
    print(f"\nTest {i+1}: Hardware T1 is currently {current_t1 * 1e6} microseconds.")
    
    # Build noise model for current health
    noise_model = NoiseModel()
    
    # If T1 drops below the gate TIME, the error function will throw a math error 
    # (you can't decay faster than instantly), so we catch it gracefully.
    try:
        error_1qubit = thermal_relaxation_error(current_t1, T2, TIME, excited_state_population=0)
        error_2qubit = thermal_relaxation_error(current_t1, T2, TIME, excited_state_population=0)

        noise_model.add_all_qubit_quantum_error(error_1qubit, ["id", "u1", "u2", "u3", "h", "x"])

        error_gate2 = error_1qubit.tensor(error_2qubit)
        noise_model.add_all_qubit_quantum_error(error_gate2, ["cx"])
        
        # Run simulation
        simulator = AerSimulator(noise_model=noise_model)
        compiled_circuit = transpile(qc, simulator)
        job = simulator.run(compiled_circuit, shots=10000)
        
        counts = job.result().get_counts(qc)
        
        # Let's see how many '1's survived.
        survived = 0
        decayed = 0
        for bitstring, count in counts.items():
            # We only care about the even indices [0, 2, 4, 6, 8] that we excited
            # Note: Qiskit bitstrings are ordered from right-to-left (qubit 0 is on the far right)
            for qubit_index in [0, 2, 4, 6, 8]:
                string_position = 9 - qubit_index  # Invert index for Qiskit string format
                if bitstring[string_position] == '1':
                    survived += count
                else:
                    decayed += count
        
        print(f"   -> Result: {survived} survived as '1'. {decayed} decayed to '0'.")
        
    except Exception as e:
        print(f"   -> Result: T1 is so bad the qubit completely died before the gate finished.")

print("\n" + "-" * 70)
print("As hardware degrades (T1 drops), the data gets noisier and eventually is of no use.")

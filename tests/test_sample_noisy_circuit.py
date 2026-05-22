"""
Adding noise to the sample 10 qubit circuit

"""
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, thermal_relaxation_error

print("\nCreating a 10-qubit circuit...")
qc = QuantumCircuit(10, 10)
# print (qc)

print("\nApplying Hadamard (H) gate to put the even qubits in 50/50 superposition...")
for i in [0, 2, 4, 6, 8]:
    qc.h(i)

print("\nMeasuring the qubits...")
for i in [0, 2, 4, 6, 8]:
    qc.measure(i, i)

# Physics parameters (in seconds)
T1 = 0.0001     # 100 microseconds (Energy relaxation)
T2 = 0.00005    # 50 microseconds (Dephasing)
TIME = 0.00001  # 10 microseconds (Time it takes to run a gate)

print(f"\nBuilding noise model with T1 = {T1}s...")
noise_model = NoiseModel()

error_1qubit = thermal_relaxation_error(T1, T2, TIME, excited_state_population=0)
error_2qubit = thermal_relaxation_error(T1, T2, TIME, excited_state_population=0)

noise_model.add_all_qubit_quantum_error(error_1qubit, ["id", "u1", "u2", "u3", "h"])

error_gate2 = error_1qubit.tensor(error_2qubit)
noise_model.add_all_qubit_quantum_error(error_gate2, ["cx"])

"""
p0to1 = 0.05
p1to0 = 0.10
matrix = [[1 - p0to1, p0to1], 
          [p1to0, 1 - p1to0]]
readout_error = ReadoutError(matrix)

# Apply this readout error to all 10 qubits
for qubit in range(10):
    noise_model.add_readout_error(readout_error, [qubit])
"""

print("\nRunning the same circuit on a simulator with the thermal error added...")
simulator = AerSimulator(noise_model=noise_model)
compiled_circuit = transpile(qc, simulator)
#print(compiled_circuit.draw(output='text'))
job = simulator.run(compiled_circuit, shots=10000)

counts = job.result().get_counts(qc)

print(f"\nRESULT: {counts}")
print("\nThe counts should've shifted away from the even divide across the 32 possiblities.")
print("The thermal error would have  caused the qubit to lose energy, biasing the result toward") 
print("the bits having the value '0'")

"""
print("5. Plotting results...")
plot_histogram(counts)
plt.show()
"""
"""
Testing a sample 10-qubit system
"""
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

print("\nCreating a 10-qubit circuit...")
qc = QuantumCircuit(10, 10)
# print (qc)

print("\nApplying Hadamard (H) gate to put the even qubits in 50/50 superposition...")
for i in [0, 2, 4, 6, 8]:
    qc.h(i)

print("\nMeasuring the qubits...")
for i in [0, 2, 4, 6, 8]:
    qc.measure(i, i)

print("Running on an ideal simulator (10000 shots)...")
simulator = AerSimulator()
compiled_circuit = transpile(qc, simulator)
#print(compiled_circuit.draw(output='text'))
job = simulator.run(compiled_circuit, shots=10000)

counts = job.result().get_counts(qc)
print(f"\nRESULT: {counts}")
print("\nTAKEAWAY: A perfect superposition yields roughly equal number of values")
print("for all variations within the 32 possiblities")
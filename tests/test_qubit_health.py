"""
Testing qubit health through

1. Connecting to SimulatedQubit`, which behaves like a hardware device.
2. Testing `t1` parameter which degrades automatically (t1_degradation_rate).
3. The return from `read_state` changes as the T1 gets worse, just like qubit decay

"""
import numpy as np
import matplotlib.pyplot as plt

from quantumleap.instruments.simulated_qubit import SimulatedQubit

# 1. Create a SimulatedQubit driver.
# In this test, we set an artificially high degradation rate so
# we can see the change in 10 iterations.
driver = SimulatedQubit(initial_t1=0.0001, t1_degradation_rate=1e-6)

print("\n1. Creating simulated qubit hardware driver with healthy T1 (100 microseconds)...")
print("   This is the equivalent of a real instrument driver.")

# 2. Connect the driver.
print("\n2. Connecting the driver to the hardware...")
driver.connect()

# Arrays to store our data
max_iterations = 10000
ts = np.arange(max_iterations)  # 0, 1, 2, ..., 9999
t1_values = np.full(max_iterations, np.nan)
results = np.full(max_iterations, 0, dtype=int)  # -1 is invalid; we'll fill with 0/1

# 3. Run a loop that reads the state over time.
print("\n3. Running a health check loop. The hardware will degrade slowly.")
print("   Each iteration represents a measurement in an experiment.")

# Run 10 iterations.
for i in range(max_iterations):
    if i == 0 or i%50 == 49:            # Remove the conditions and set it to 1 == 1 if plot is needed
        #print(f"\n--- ITERATION {i+1} ---")   # If the output needs to be printed for study
    
    # In a real experiment, you would call:
    #   driver.send_pulse(amplitude=0.5, duration=0.00001)
    # Then immediately call:
        t1_values[i] = driver.current_t1 * 1e6
        result = driver.read_state()
        results[i] = result

        #print(f"   Hardware health check result: {result}")        # If the output needs to be printed for study
        #print(f"   Current T1: {driver.current_t1 * 1e6:.2f} microseconds")  

    # Sleep for a bit to simulate time between experiments.
    # In a real lab, this sleep is the time it takes to reconfigure the hardware.
        #import time
        #time.sleep(0.1)

# 4. Disconnect the driver.
print("\n4. Disconnecting the driver...")
driver.disconnect()

"""
#Currently commented out, but can be removed for visualization
# This is the same signal averaging done in 'pipesense', something similar
# what's done there to catch signal drifts.
window = max_iterations//2  # average over half the measurements, // is used to cast as int
rolling = np.convolve(results, np.ones(window)/window, mode='same')
rolling[:window] = rolling[window]   # Avoid the edge artifacts
rolling[-window:] = rolling[-window]

print("5. Plotting the results...")
fig, axs = plt.subplots(2, 1, figsize=(12, 8), sharex=True)

# Plot T1 vs iteration
ax = axs[0]
ax.plot(ts, t1_values, label="T1 (microseconds)", color="tab:blue")
ax.set_ylabel("T1 (microseconds)")
ax.set_title("Simulated Qubit Hardware Drift: T1 relaxation time degrades over time")
ax.set_ylim(70, 105)
ax.legend()
ax.grid(True)

# Plot the raw results and the rolling average
ax = axs[1]
ax.scatter(ts, results, s=1, alpha=0.3, color="tab:gray", label="raw 0/1 measurements")
ax.plot(ts, rolling, label="rolling average (window=500)", color="tab:red", linewidth=2)
ax.set_ylabel("Measurement result (0 or 1)")
ax.set_xlabel("Iteration (each = one experiment)")
ax.legend()
ax.set_ylim(-1, 1)
ax.grid(True)

# 5c. Save the plot and show it
plt.tight_layout()
plt.draw()
#plt.savefig("t1_drift_visualization.png", dpi=150, bbox_inches="tight")
plt.show()
"""
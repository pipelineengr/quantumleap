"""
Markdown (.md) report writer for Quantumleap.
"""
from typing import Dict, Any

def write_t1_report(raw_data: dict, fit_result: dict, output_path: str):
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("# Quantumleap T1 Report\n\n")
        f.write("## Device Layout\n\n")
        f.write("10 qubits, 10 classical bits.\n\n")
        f.write("Active/measured qubits: 0, 2, 4, 6, 8.\n\n")

        f.write("## Fit Result\n\n")
        f.write(f"- Fit status: {fit_result['fit_status']}\n")
        if fit_result["T1"] is not None:
            f.write(f"- Fitted T1: {fit_result['T1'] * 1e6:.2f} microseconds\n")
        else:
            f.write("- Fitted T1: unavailable\n")

        f.write("\n## Raw Mean Survival\n\n")
        for delay, p1 in zip(raw_data["delay_times"], raw_data["mean_p1"]):
            f.write(f"- Delay {delay * 1e6:.2f} us -> mean P(1) = {p1:.4f}\n")

    print(f"Markdown report written to {output_path}")

def write_loop_monitoring_report(result: Dict[str, Any], output_path: str):
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("# Quantumleap Monitoring Report\n\n")
        f.write(f"- Final status: {result['status']}\n")
        f.write(f"- Number of T1 fits: {len(result['t1_history'])}\n")
        f.write(f"- Number of events: {len(result['event_history'])}\n\n")

        f.write("## T1 History\n\n")
        for i, t1 in enumerate(result["t1_history"], start=1):
            f.write(f"- Iteration {i}: {t1 * 1e6:.2f} microseconds\n")

        f.write("\n## Event History\n\n")
        for event in result["event_history"]:
            f.write(f"- {event}\n")

def write_integration_report(result: Dict[str, Any], output_path: str) -> None:
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("# Phase 5 Monitor Report\n\n")
        f.write(f"- Final status: {result['status']}\n")
        f.write(f"- Number of T1 fits: {len(result['t1_history'])}\n")
        f.write(f"- Number of events: {len(result['event_history'])}\n")
        f.write(f"- Event log path: {result['event_log_path']}\n")
        f.write(f"- Summary path: {result['summary_path']}\n\n")

        f.write("## T1 History\n\n")
        for i, t1 in enumerate(result["t1_history"], start=1):
            f.write(f"- Iteration {i}: {t1 * 1e6:.2f} microseconds\n")

        f.write("\n## Event History\n\n")
        for event in result["event_history"]:
            f.write(f"- {event}\n")

def write_final_report(result: Dict[str, Any], output_path: str) -> None:
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("# Phase 8 Monitor Report\n\n")
        f.write(f"- Final status: {result['status']}\n")
        f.write(f"- Number of aggregate T1 fits: {len(result['t1_history'])}\n")
        f.write(f"- Number of events: {len(result['event_history'])}\n")
        f.write(f"- Event log path: {result['event_log_path']}\n")
        f.write(f"- Summary path: {result['summary_path']}\n\n")

        f.write("## Aggregate T1 History\n\n")
        for i, t1 in enumerate(result["t1_history"], start=1):
            f.write(f"- Iteration {i}: {t1 * 1e6:.2f} microseconds\n")

        f.write("\n## Last Per-Qubit T1\n\n")
        for item in result.get("last_per_qubit_t1", []):
            f.write(
                f"- Qubit {item['qubit']}: "
                f"{item['T1_microseconds'] if item['T1_microseconds'] is not None else 'N/A'} microseconds\n"
            )
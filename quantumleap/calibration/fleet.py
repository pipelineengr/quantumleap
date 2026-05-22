"""
If multiple instances of the equipment should be run, this file will be utilized
"""

from typing import Dict, Any, List

from quantumleap.calibration.monitoring import CalibrationMonitoring


class FleetCalibrationManager:
    def __init__(self, monitors: List[CalibrationMonitoring]):
        self.monitors = monitors

    def run_all(self, n_iterations: int = 10) -> Dict[str, Any]:
        results = []
        for monitor in self.monitors:
            results.append(monitor.run(n_iterations=n_iterations))

        hardware_failed = any(r["status"] == "hardware_failed" for r in results)

        return {
            "fleet_status": "hardware_failed" if hardware_failed else "completed",
            "num_monitors": len(results),
            "results": results,
        }
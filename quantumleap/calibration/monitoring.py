"""
Calibration monitoring for repeated T1-style experiments.

- Run T1 experiments repeatedly and fit each cycle.
- Detect drift and decide action.
- If action == calibrate, call instrument.calibrate().
- If action == hardware_failed, stop and escalate.
"""

from typing import Dict, Any, List
import os
import time
import logging

from quantumleap.experiments.t1_sweep import T1Experiment
from quantumleap.calibration.drift import T1DriftDetector
from quantumleap.storage.xarray_storage import save_t1_run

from quantumleap.ops.event_log import EventLogger
from quantumleap.ops.status import build_status_summary, write_status_summary


class CalibrationMonitoring:
    def __init__(
        self,
        instrument,
        experiment_config: Dict[str, Any],
        baseline_t1: float,
        interval_seconds: float = 1.0,
        output_dir: str = "output",
        calibrate_threshold_microseconds: float = 40.0,
        hardware_fail_threshold_microseconds: float = 30.0,
        api_version: str = "v1",
    ):
        self.instrument = instrument
        self.experiment_config = experiment_config
        self.baseline_t1 = baseline_t1
        self.interval_seconds = interval_seconds
        self.output_dir = output_dir
        self.api_version = api_version

        self.detector = T1DriftDetector(
            baseline_t1=baseline_t1,
            calibrate_threshold_microseconds=calibrate_threshold_microseconds,
            hardware_fail_threshold_microseconds=hardware_fail_threshold_microseconds,
        )

        self.t1_history: List[float] = []
        self.event_history: List[Dict[str, Any]] = []
        self.last_per_qubit_t1: List[Dict[str, Any]] = []

        os.makedirs(self.output_dir, exist_ok=True)

        self.event_log_path = os.path.join(self.output_dir, "final_events.jsonl")
        self.summary_path = os.path.join(self.output_dir, "final_status.json")
        self.event_logger = EventLogger(self.event_log_path)

        logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(message)s")

    def _record_event(self, event_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        event = self.event_logger.write_event(event_type, payload)
        self.event_history.append(event)
        logging.info("%s: %s", event_type, payload)
        return event

    def _write_status(self, final_status: str, last_action: str) -> None:
        summary = build_status_summary(
            final_status=final_status,
            t1_history=self.t1_history,
            event_history=self.event_history,
            active_qubits=list(self.instrument.active_qubits),
            per_qubit_last_t1=self.last_per_qubit_t1,
            last_action=last_action,
            api_version=self.api_version,
        )
        write_status_summary(self.summary_path, summary)

    def run(self, n_iterations: int = 10) -> Dict[str, Any]:
        self.instrument.connect()

        final_status = "completed"
        last_action = "continue_monitoring"

        try:
            for i in range(n_iterations):
                iteration = i + 1

                self._record_event("monitor_iteration_started", {"iteration": iteration})

                exp = T1Experiment(self.experiment_config)
                raw_data = exp.run(self.instrument)
                fit_result = exp.fit(raw_data)

                if fit_result.get("fit_status") != "success" or fit_result.get("T1") is None:
                    self._record_event("fit_failed", {"iteration": iteration})
                    self._write_status(final_status=final_status, last_action=last_action)
                    time.sleep(self.interval_seconds)
                    continue

                fitted_t1 = fit_result["T1"]
                self.last_per_qubit_t1 = fit_result.get("per_qubit_T1", [])
                self.t1_history.append(fitted_t1)
                self.detector.add_t1(fitted_t1)

                dataset_path = os.path.join(self.output_dir, f"final_run_{iteration:03d}.nc")
                save_t1_run(raw_data, fit_result, dataset_path)

                drift = self.detector.detect_drift()
                last_action = drift["action"]

                self._record_event(
                    "t1_measured",
                    {
                        "iteration": iteration,
                        "t1_seconds": fitted_t1,
                        "t1_microseconds": fitted_t1 * 1e6,
                        "per_qubit_t1_microseconds": [
                            {
                                "qubit": item["qubit"],
                                "t1_us": item["T1_microseconds"],
                            }
                            for item in self.last_per_qubit_t1
                        ],
                        "drift_detected": drift["drift_detected"],
                        "action": drift["action"],
                    },
                )

                if drift["action"] == "calibrate":
                    self._record_event(
                        "calibration_triggered",
                        {
                            "iteration": iteration,
                            "current_t1_microseconds": drift["current_t1_microseconds"],
                        },
                    )
                    calibration_result = self.instrument.calibrate()
                    self._record_event("calibration_completed", calibration_result)

                elif drift["action"] == "hardware_failed":
                    self._record_event(
                        "hardware_failed",
                        {
                            "iteration": iteration,
                            "current_t1_microseconds": drift["current_t1_microseconds"],
                        },
                    )
                    final_status = "hardware_failed"
                    self._write_status(final_status=final_status, last_action=last_action)
                    break

                self._write_status(final_status=final_status, last_action=last_action)
                time.sleep(self.interval_seconds)

        finally:
            self.instrument.disconnect()
            self._write_status(final_status=final_status, last_action=last_action)

        return {
            "status": final_status,
            "t1_history": self.t1_history,
            "last_per_qubit_t1": self.last_per_qubit_t1,
            "event_history": self.event_history,
            "event_log_path": self.event_log_path,
            "summary_path": self.summary_path,
        }
"""
CLI for Quantumleap.
"""

import argparse

from quantumleap.instruments.simulated_qubit import SimulatedQubit
from quantumleap.calibration.monitoring import CalibrationMonitoring
from quantumleap.calibration.fleet import FleetCalibrationManager
from quantumleap.reporting.writer import write_final_report


def build_default_config():
    return {
        "delay_bounds": [1e-6, 300e-6],
        "num_points": 8,
        "shots_per_point": 256,
        "pulse_duration": 20e-9,
    }


def build_monitor(output_dir: str, baseline_t1: float, degradation_rate: float):
    instrument = SimulatedQubit(
        initial_t1=baseline_t1,
        t1_degradation_rate=degradation_rate,
        num_qubits=10,
        active_qubits=[0, 2, 4, 6, 8],
    )

    return CalibrationMonitoring(
        instrument=instrument,
        experiment_config=build_default_config(),
        baseline_t1=baseline_t1,
        interval_seconds=0.5,
        output_dir=output_dir,
        calibrate_threshold_microseconds=40.0,
        hardware_fail_threshold_microseconds=30.0,
        api_version="v1",
    )


def run_monitor(args):
    monitor = build_monitor(
        output_dir=args.output_dir,
        baseline_t1=args.baseline_t1,
        degradation_rate=args.degradation_rate,
    )

    result = monitor.run(n_iterations=args.iterations)
    write_final_report(result, f"{args.output_dir}/final_report.md")


def run_fleet_monitor(args):
    monitors = [
        build_monitor(
            output_dir=f"{args.output_dir}/fleet_a",
            baseline_t1=args.baseline_t1,
            degradation_rate=args.degradation_rate,
        ),
        build_monitor(
            output_dir=f"{args.output_dir}/fleet_b",
            baseline_t1=args.secondary_baseline_t1,
            degradation_rate=args.secondary_degradation_rate,
        ),
    ]

    fleet = FleetCalibrationManager(monitors)
    result = fleet.run_all(n_iterations=args.iterations)
    print(result)


def serve_api(args):
    import uvicorn
    uvicorn.run(
        "quantumleap.api.app:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
    )


def build_parser():
    parser = argparse.ArgumentParser(description="Quantumleap CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    monitor_parser = subparsers.add_parser(
        "run-monitor",
        help="Run a single calibration monitor loop",
    )
    monitor_parser.add_argument("--output-dir", default="output")
    monitor_parser.add_argument("--baseline-t1", type=float, default=100e-6)
    monitor_parser.add_argument("--degradation-rate", type=float, default=5e-6)
    monitor_parser.add_argument("--iterations", type=int, default=12)
    monitor_parser.set_defaults(func=run_monitor)

    fleet_parser = subparsers.add_parser(
        "run-fleet-monitor",
        help="Run multiple calibration monitors and summarize the fleet",
    )
    fleet_parser.add_argument("--output-dir", default="output")
    fleet_parser.add_argument("--baseline-t1", type=float, default=100e-6)
    fleet_parser.add_argument("--degradation-rate", type=float, default=2e-7)
    fleet_parser.add_argument("--secondary-baseline-t1", type=float, default=90e-6)
    fleet_parser.add_argument("--secondary-degradation-rate", type=float, default=2e-7)
    fleet_parser.add_argument("--iterations", type=int, default=10)
    fleet_parser.set_defaults(func=run_fleet_monitor)

    api_parser = subparsers.add_parser(
        "serve-api",
        help="Serve the FastAPI status API",
    )
    api_parser.add_argument("--host", default="127.0.0.1")
    api_parser.add_argument("--port", type=int, default=8000)
    api_parser.add_argument("--reload", action="store_true")
    api_parser.set_defaults(func=serve_api)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
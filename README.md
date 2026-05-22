# Quantumleap

[![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)](https://www.python.org/)
[![Qiskit](https://img.shields.io/badge/Qiskit-Aer-purple)](https://qiskit.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![xarray](https://img.shields.io/badge/xarray-NetCDF-3B82F6)](https://docs.xarray.dev/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

Quantumleap is a small Python project that simulates a quantum-like device and runs a CUSUM
drift function with actions to detect equipment failure, run calibration

## What this project is for

This repo helped me learn how to build:
- a simple hardware-like interface,
- an experiment that measures a signal over time,
- a system that detects when performance drops,
- a calibration step that tries to recover performance,
- logging and status reporting,
- a small API for checking system health.

## Main libraries

- `qiskit` and `qiskit-aer` — simulate the device and noise.
- `numpy` — handle arrays and math.
- `scipy` — fit the decay curve.
- `xarray` — save experiment data in NetCDF format.
- `fastapi` — expose a simple status API.
- `pydantic` and `pydantic-settings` — manage settings and structured data.

## Project tree

```text
quantumleap/
├── quantumleap/
│   ├── api/
│   ├── calibration/
│   ├── experiments/
│   ├── instruments/
│   ├── models/
│   ├── ops/
│   ├── reporting/
│   ├── storage/
│   └── cli.py
├── docs/
├── tests/
├── pyproject.toml
└── README.md
```

## How it works

1. The simulator acts like a device.
2. The experiment runs a T1 sweep.
3. The code fits the results.
4. The monitor checks for drift.
5. If needed, calibration is triggered.
6. Results are saved and logged.

## Installation (cd to the quantumleap directory first)

```bash
pip install -e .
```

Or install the dependencies directly:

```bash
pip install qiskit qiskit-aer numpy scipy xarray fastapi pydantic pydantic-settings uvicorn plotly
```

## Usage

Setup a virtual environment (optional)

Then, Run the main monitor (with 100 iterations, default is 20)

```bash
python -m quantumleap.cli run-monitor --iterations 100
```

Run the fleet monitor (2 sites are setup, more can be added) (with 100 iterations, default is 20)

```bash
python -m quantumleap.cli run-fleet-monitor --iterations 100
```

Start the API

```bash
uvicorn quantumleap.api.app:app --reload
```

## Output files (Files from a sample run is available in the /output folder)

The project writes
- `.nc` files for experiment data,
- `.jsonl` files for event logs,
- `.json` files for status summaries.

## Learning goals

This project is here to show how python can be used:
- to simulate a device,
- measure a signal,
- notice when something changes,
- react automatically,
- and record of what happened.

## Notes

This is purely just my learning project, not a real quantum control system.
The project is still in progress, I'll add more functions as I keep learning.

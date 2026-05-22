#xarray storage for quantumleap.

import xarray as xr
import numpy as np

def save_t1_run(raw_data: dict, fit_result: dict, output_path: str):
    delay_times = np.array(
        raw_data.get("delay_times", raw_data.get("delays", [])),
        dtype=float,
    )

    if "mean_p1" in raw_data:
        mean_p1 = np.array(raw_data["mean_p1"], dtype=float)
    elif "points" in raw_data:
        mean_p1 = np.array([p["mean_p1"] for p in raw_data["points"]], dtype=float)
    else:
        raise KeyError("raw_data must contain 'mean_p1' or 'points'")

    data_vars = {
        "mean_p1": ("delay_index", mean_p1),
    }

    coords = {
        "delay_index": np.arange(len(delay_times)),
        "delay_time_seconds": ("delay_index", delay_times),
    }

    for q, values in raw_data["per_qubit_history"].items():
        data_vars[f"qubit_{q}_p1"] = ("delay_index", np.array(values, dtype=float))

    ds = xr.Dataset(
        data_vars=data_vars,
        coords=coords,
        attrs={
            "fit_status": fit_result["fit_status"],
            "fitted_t1_seconds": fit_result["T1"] if fit_result["T1"] is not None else -1.0,
            "active_qubits": ",".join(str(q) for q in raw_data["active_qubits"]),
            "shots_per_point": raw_data["shots_per_point"],
        },
    )

    print(f"[Storage] Writing xarray dataset to {output_path}")
    ds.to_netcdf(output_path)
    print("[Storage] Save complete.")
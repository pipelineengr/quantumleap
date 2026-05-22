"""
Run summary
"""

import json, os, time
from typing import Dict, Any, List, Optional

from quantumleap.status_models import RunStatus, QubitT1Point

def build_status_summary(
    final_status: str,
    t1_history: List[float],
    event_history: List[Dict[str, Any]],
    active_qubits: List[int],
    per_qubit_last_t1: Optional[List[Dict[str, Any]]] = None,
    last_action: Optional[str] = None,
    api_version: str = "v1",
) -> Dict[str, Any]:
    last_t1 = t1_history[-1] if t1_history else None

    points = []
    for item in per_qubit_last_t1 or []:
        if item.get("T1") is None:
            continue
        points.append(
            QubitT1Point(
                qubit=item["qubit"],
                t1_seconds=item["T1"],
                t1_microseconds=item["T1"] * 1e6,
            )
        )

    payload = RunStatus(
        timestamp=time.time(),
        api_version=api_version,
        final_status=final_status,
        last_action=last_action,
        num_t1_points=len(t1_history),
        num_events=len(event_history),
        active_qubits=active_qubits,
        aggregate_last_t1_seconds=last_t1,
        aggregate_last_t1_microseconds=last_t1 * 1e6 if last_t1 is not None else None,
        per_qubit_last_t1=points,
        aggregate_t1_history_microseconds=[x * 1e6 for x in t1_history],
    )

    return payload.model_dump()


def write_status_summary(path: str, summary: Dict[str, Any]) -> None:
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
from typing import List, Optional, Literal
from pydantic import BaseModel


class QubitT1Point(BaseModel):
    qubit: int
    t1_seconds: float
    t1_microseconds: float


class RunStatus(BaseModel):
    timestamp: float
    api_version: str
    final_status: Literal["completed", "hardware_failed"]
    last_action: Optional[str] = None
    num_t1_points: int
    num_events: int
    active_qubits: List[int]
    aggregate_last_t1_seconds: Optional[float] = None
    aggregate_last_t1_microseconds: Optional[float] = None
    per_qubit_last_t1: List[QubitT1Point] = []
    aggregate_t1_history_microseconds: List[float] = []
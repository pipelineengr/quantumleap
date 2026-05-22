"""
Writes JSON Lines (JSONL), which is easy to append and parse.
"""

import json
import os
import time
from typing import Dict, Any, List


class EventLogger:
    def __init__(self, path: str):
        self.path = path
        directory = os.path.dirname(path)
        if directory:
            os.makedirs(directory, exist_ok=True)

    def write_event(self, event_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        event = {
            "timestamp": time.time(),
            "event_type": event_type,
            **payload,
        }

        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(event) + "\n")

        return event

    def read_events(self) -> List[Dict[str, Any]]:
        if not os.path.exists(self.path):
            return []

        events: List[Dict[str, Any]] = []
        with open(self.path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    events.append(json.loads(line))
        return events
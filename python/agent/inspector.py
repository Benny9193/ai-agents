"""Collect an ordered, metadata-only trace for one agent run."""
import json
from typing import Any


class RunInspector:
    def __init__(self) -> None:
        self._events: list[dict[str, Any]] = []

    def reset(self) -> None:
        self._events.clear()

    def record(self, event: str, **metadata: Any) -> None:
        self._events.append({"event": event, **metadata})

    def to_json(self) -> str:
        return json.dumps(self._events, indent=2)

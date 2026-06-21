"""Tool: a name, a JSON-schema for parameters, and a callable handler."""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class Tool:
    name: str
    description: str
    parameters: dict[str, Any]
    handler: Callable[..., Any]

    def spec(self) -> dict[str, Any]:
        return {"name": self.name, "description": self.description, "parameters": self.parameters}

    def run(self, arguments: dict[str, Any]) -> str:
        try:
            result = self.handler(**arguments)
        except Exception as exc:
            return f"Error running {self.name}: {exc}"
        return result if isinstance(result, str) else json.dumps(result, default=str)

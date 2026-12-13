"""Provider abstraction: a thin, uniform interface over LLM chat APIs."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: dict[str, Any]


@dataclass
class ProviderResponse:
    text: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)

    usage: dict[str, int] | None = None

    @property
    def wants_tools(self) -> bool:
        return len(self.tool_calls) > 0


class Provider(Protocol):
    def complete(self, messages: list[dict[str, Any]], tools: list[dict[str, Any]],
                 system: str) -> ProviderResponse: ...
    def format_tool_result(self, call: ToolCall, result: str) -> dict[str, Any]: ...
    def format_assistant_turn(self, response: ProviderResponse) -> dict[str, Any]: ...


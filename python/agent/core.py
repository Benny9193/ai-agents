"""The agent loop: call the model, run any tools it requests, repeat."""
from __future__ import annotations

from typing import Any, Callable

from .providers import Provider, get_provider
from .tool import Tool

DEFAULT_SYSTEM = (
    "You are a helpful assistant. Use the provided tools when they help you "
    "answer accurately. Think step by step and call tools as needed.")


class Agent:
    def __init__(self, tools: list[Tool] | None = None, provider: Provider | None = None,
                 system: str = DEFAULT_SYSTEM, max_iterations: int = 8,
                 on_event: Callable[[str, dict[str, Any]], None] | None = None) -> None:
        self.provider = provider or get_provider()
        self.tools = {t.name: t for t in (tools or [])}
        self.system = system
        self.max_iterations = max_iterations
        self.on_event = on_event or (lambda *_: None)

    def register(self, tool: Tool) -> None:
        self.tools[tool.name] = tool

    def run(self, prompt: str) -> str:
        messages: list[dict[str, Any]] = [{"role": "user", "content": prompt}]
        specs = [t.spec() for t in self.tools.values()]
        for _ in range(self.max_iterations):
            response = self.provider.complete(messages, specs, self.system)
            messages.append(self.provider.format_assistant_turn(response))
            if not response.wants_tools:
                self.on_event("final", {"text": response.text})
                return response.text
            for call in response.tool_calls:
                self.on_event("tool_call", {"name": call.name, "args": call.arguments})
                tool = self.tools.get(call.name)
                result = tool.run(call.arguments) if tool else f"Error: unknown tool '{call.name}'"
                self.on_event("tool_result", {"name": call.name, "result": result})
                messages.append(self.provider.format_tool_result(call, result))
        return "Stopped: reached max iterations without a final answer."

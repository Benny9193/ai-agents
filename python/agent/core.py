"""The agent loop: call the model, run any tools it requests, repeat."""
from __future__ import annotations

from time import perf_counter
from typing import Any, Callable

from .inspector import RunInspector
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

    def run(self, prompt: str, *, inspector: RunInspector | None = None) -> str:
        if inspector is not None:
            inspector.reset()
        try:
            return self._run(prompt, inspector)
        except Exception:
            if inspector is not None:
                inspector.record("run_finished", reason="error")
            raise

    def _run(self, prompt: str, inspector: RunInspector | None) -> str:
        messages: list[dict[str, Any]] = [{"role": "user", "content": prompt}]
        specs = [t.spec() for t in self.tools.values()]
        for iteration in range(1, self.max_iterations + 1):
            started = perf_counter()
            if inspector is not None:
                inspector.record("provider_call", iteration=iteration)
            response = self.provider.complete(messages, specs, self.system)
            if inspector is not None:
                inspector.record("provider_result", iteration=iteration,
                                 duration_ms=round((perf_counter() - started) * 1000, 3),
                                 tool_count=len(response.tool_calls), **(response.usage or {}))
            messages.append(self.provider.format_assistant_turn(response))
            if not response.wants_tools:
                self.on_event("final", {"text": response.text})
                if inspector is not None:
                    inspector.record("run_finished", reason="final")
                return response.text
            for call in response.tool_calls:
                self.on_event("tool_call", {"name": call.name, "args": call.arguments})
                if inspector is not None:
                    inspector.record("tool_call", iteration=iteration, name=call.name)
                tool = self.tools.get(call.name)
                started = perf_counter()
                result = tool.run(call.arguments) if tool else f"Error: unknown tool '{call.name}'"
                if inspector is not None:
                    status = "ok" if tool and not result.startswith(f"Error running {call.name}:") else "error"
                    inspector.record("tool_result", iteration=iteration, name=call.name,
                                     duration_ms=round((perf_counter() - started) * 1000, 3),
                                     status=status)
                self.on_event("tool_result", {"name": call.name, "result": result})
                messages.append(self.provider.format_tool_result(call, result))
        if inspector is not None:
            inspector.record("run_finished", reason="max_iterations")
        return "Stopped: reached max iterations without a final answer."

"""Scripted provider for repeatable, offline agent runs."""
from copy import deepcopy

from .base import Provider, ProviderResponse


class MockProvider(Provider):
    def __init__(self, steps: list[ProviderResponse | Exception]) -> None:
        self._steps = tuple(steps)

    def complete(self, messages, tools, system):
        index = sum(message["role"] == "assistant" for message in messages)
        if index >= len(self._steps):
            raise RuntimeError(f"Mock script exhausted at step {index + 1}")
        step = self._steps[index]
        if isinstance(step, Exception):
            raise deepcopy(step)
        return deepcopy(step)

    def format_assistant_turn(self, response):
        return {"role": "assistant", "content": response.text, "tool_calls": response.tool_calls}

    def format_tool_result(self, call, result):
        return {"role": "tool", "tool_call_id": call.id, "content": result}

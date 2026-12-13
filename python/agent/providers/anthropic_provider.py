"""Anthropic (Claude) provider."""
from __future__ import annotations

import os
from typing import Any

from .base import Provider, ProviderResponse, ToolCall


class AnthropicProvider(Provider):
    def __init__(self, model: str | None = None) -> None:
        import anthropic
        self.client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        self.model = model or os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-5")

    def complete(self, messages, tools, system) -> ProviderResponse:
        resp = self.client.messages.create(
            model=self.model, max_tokens=1024, system=system,
            tools=[self._tool_spec(t) for t in tools], messages=messages,
        )
        text_parts, calls = [], []
        for block in resp.content:
            if block.type == "text":
                text_parts.append(block.text)
            elif block.type == "tool_use":
                calls.append(ToolCall(id=block.id, name=block.name, arguments=dict(block.input)))
        usage = None if resp.usage is None else {
            "input_tokens": resp.usage.input_tokens,
            "output_tokens": resp.usage.output_tokens,
        }
        return ProviderResponse(text="".join(text_parts), tool_calls=calls, usage=usage)

    def format_assistant_turn(self, response: ProviderResponse) -> dict[str, Any]:
        content: list[dict[str, Any]] = []
        if response.text:
            content.append({"type": "text", "text": response.text})
        for c in response.tool_calls:
            content.append({"type": "tool_use", "id": c.id, "name": c.name, "input": c.arguments})
        return {"role": "assistant", "content": content}

    def format_tool_result(self, call: ToolCall, result: str) -> dict[str, Any]:
        return {"role": "user",
                "content": [{"type": "tool_result", "tool_use_id": call.id, "content": result}]}

    @staticmethod
    def _tool_spec(tool: dict[str, Any]) -> dict[str, Any]:
        return {"name": tool["name"], "description": tool["description"],
                "input_schema": tool["parameters"]}


"""OpenAI provider (Chat Completions with tool calling)."""
from __future__ import annotations

import json
import os
from typing import Any

from .base import Provider, ProviderResponse, ToolCall


class OpenAIProvider(Provider):
    def __init__(self, model: str | None = None) -> None:
        from openai import OpenAI
        self.client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        self.model = model or os.environ.get("OPENAI_MODEL", "gpt-4o")

    def complete(self, messages, tools, system) -> ProviderResponse:
        full = [{"role": "system", "content": system}, *messages]
        resp = self.client.chat.completions.create(
            model=self.model, messages=full, tools=[self._tool_spec(t) for t in tools])
        msg = resp.choices[0].message
        calls = []
        for tc in msg.tool_calls or []:
            calls.append(ToolCall(id=tc.id, name=tc.function.name,
                                  arguments=json.loads(tc.function.arguments or "{}")))
        usage = None if resp.usage is None else {
            "input_tokens": resp.usage.prompt_tokens,
            "output_tokens": resp.usage.completion_tokens,
        }
        return ProviderResponse(text=msg.content or "", tool_calls=calls, usage=usage)

    def format_assistant_turn(self, response: ProviderResponse) -> dict[str, Any]:
        turn: dict[str, Any] = {"role": "assistant", "content": response.text or None}
        if response.tool_calls:
            turn["tool_calls"] = [
                {"id": c.id, "type": "function",
                 "function": {"name": c.name, "arguments": json.dumps(c.arguments)}}
                for c in response.tool_calls]
        return turn

    def format_tool_result(self, call: ToolCall, result: str) -> dict[str, Any]:
        return {"role": "tool", "tool_call_id": call.id, "content": result}

    @staticmethod
    def _tool_spec(tool: dict[str, Any]) -> dict[str, Any]:
        return {"type": "function",
                "function": {"name": tool["name"], "description": tool["description"],
                             "parameters": tool["parameters"]}}


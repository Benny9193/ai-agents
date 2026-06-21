# Architecture

Three pieces, deliberately small.

## Provider
A thin adapter over an LLM chat API. It does exactly three things:
1. `complete(messages, tools, system)` - send the conversation + tool specs, get back text or tool calls.
2. `formatAssistantTurn(response)` - turn the model's reply into a history message.
3. `formatToolResult(call, result)` - turn a tool's output into a history message.

Wire formats differ between vendors (Anthropic uses content blocks with
`tool_use`/`tool_result`; OpenAI uses `tool_calls` + `role: "tool"` messages).
The provider hides that difference so the agent loop stays identical. To add a
provider, implement the interface (`providers/base`) and register it in the
factory (`get_provider` / `getProvider`).

## Tool
`{ name, description, parameters (JSON Schema), handler }`. The agent exposes the
spec to the model and runs the handler when called. Handler errors are caught and
returned as text so a bad call doesn't crash the loop - the model can recover.

## Agent
```
messages = [user prompt]
repeat up to max_iterations:
    response = provider.complete(messages, tool_specs, system)
    append assistant turn
    if no tool calls:  return response.text
    for each tool call:
        result = tool.run(args)
        append tool result
```
`max_iterations` guards against runaway loops. `on_event` / `onEvent` is a hook
for logging, tracing, or streaming UI updates.

## Why provider-agnostic
The loop logic is identical regardless of vendor. Isolating vendor specifics to
~60 lines per provider makes switching a one-line `.env` change, and adding
GPT/Gemini/local models later doesn't touch the agent.

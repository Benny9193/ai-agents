import type { Message, Provider, ProviderResponse, ToolCall } from "./base.js";

/** Scripted provider for repeatable, offline agent runs. */
export class MockProvider implements Provider {
  private readonly steps: readonly (ProviderResponse | Error)[];

  constructor(steps: readonly (ProviderResponse | Error)[]) {
    this.steps = steps.slice();
  }

  async complete(messages: Message[]): Promise<ProviderResponse> {
    const index = messages.filter((message) => message.role === "assistant").length;
    const step = this.steps[index];
    if (!step) throw new Error(`Mock script exhausted at step ${index + 1}`);
    if (step instanceof Error) throw step;
    return structuredClone(step);
  }

  formatAssistantTurn(response: ProviderResponse): Message {
    return { role: "assistant", content: response.text, tool_calls: response.toolCalls };
  }

  formatToolResult(call: ToolCall, result: string): Message {
    return { role: "tool", tool_call_id: call.id, content: result };
  }
}

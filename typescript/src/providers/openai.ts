import OpenAI from "openai";
import type { Message, Provider, ProviderResponse, ToolCall, ToolSpec } from "./base.js";

export class OpenAIProvider implements Provider {
  private client: OpenAI;
  private model: string;

  constructor(model?: string) {
    this.client = new OpenAI({ apiKey: process.env.OPENAI_API_KEY });
    this.model = model ?? process.env.OPENAI_MODEL ?? "gpt-4o";
  }

  async complete(messages: Message[], tools: ToolSpec[], system: string): Promise<ProviderResponse> {
    const resp = await this.client.chat.completions.create({
      model: this.model,
      messages: [{ role: "system", content: system }, ...(messages as any[])],
      tools: tools.map((t) => ({
        type: "function" as const,
        function: { name: t.name, description: t.description, parameters: t.parameters },
      })),
    });
    const msg = resp.choices[0].message;
    const toolCalls: ToolCall[] = (msg.tool_calls ?? []).map((tc: any) => ({
      id: tc.id,
      name: tc.function.name,
      arguments: JSON.parse(tc.function.arguments || "{}"),
    }));
    const usage = resp.usage && {
      input_tokens: resp.usage.prompt_tokens,
      output_tokens: resp.usage.completion_tokens,
    };
    return { text: msg.content ?? "", toolCalls, usage };
  }

  formatAssistantTurn(response: ProviderResponse): Message {
    const turn: Message = { role: "assistant", content: response.text || null };
    if (response.toolCalls.length) {
      turn.tool_calls = response.toolCalls.map((c) => ({
        id: c.id,
        type: "function",
        function: { name: c.name, arguments: JSON.stringify(c.arguments) },
      }));
    }
    return turn;
  }

  formatToolResult(call: ToolCall, result: string): Message {
    return { role: "tool", tool_call_id: call.id, content: result };
  }
}


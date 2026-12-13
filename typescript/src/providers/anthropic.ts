import Anthropic from "@anthropic-ai/sdk";
import type { Message, Provider, ProviderResponse, ToolCall, ToolSpec } from "./base.js";

export class AnthropicProvider implements Provider {
  private client: Anthropic;
  private model: string;

  constructor(model?: string) {
    this.client = new Anthropic({ apiKey: process.env.ANTHROPIC_API_KEY });
    this.model = model ?? process.env.ANTHROPIC_MODEL ?? "claude-sonnet-4-5";
  }

  async complete(messages: Message[], tools: ToolSpec[], system: string): Promise<ProviderResponse> {
    const resp = await this.client.messages.create({
      model: this.model,
      max_tokens: 1024,
      system,
      tools: tools.map((t) => ({
        name: t.name,
        description: t.description,
        input_schema: t.parameters as Anthropic.Tool.InputSchema,
      })),
      messages: messages as unknown as Anthropic.MessageParam[],
    });
    let text = "";
    const toolCalls: ToolCall[] = [];
    for (const block of resp.content) {
      if (block.type === "text") text += block.text;
      else if (block.type === "tool_use") {
        toolCalls.push({ id: block.id, name: block.name, arguments: block.input as Record<string, unknown> });
      }
    }
    const usage = resp.usage && {
      input_tokens: resp.usage.input_tokens,
      output_tokens: resp.usage.output_tokens,
    };
    return { text, toolCalls, usage };
  }

  formatAssistantTurn(response: ProviderResponse): Message {
    const content: unknown[] = [];
    if (response.text) content.push({ type: "text", text: response.text });
    for (const c of response.toolCalls) {
      content.push({ type: "tool_use", id: c.id, name: c.name, input: c.arguments });
    }
    return { role: "assistant", content };
  }

  formatToolResult(call: ToolCall, result: string): Message {
    return { role: "user", content: [{ type: "tool_result", tool_use_id: call.id, content: result }] };
  }
}


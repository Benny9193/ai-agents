// Provider abstraction: a uniform interface over LLM chat APIs.
export interface ToolCall {
  id: string;
  name: string;
  arguments: Record<string, unknown>;
}
export interface ProviderResponse {
  text: string;
  toolCalls: ToolCall[];
  usage?: { input_tokens: number; output_tokens: number };
}
export type Message = Record<string, unknown>;
export interface ToolSpec {
  name: string;
  description: string;
  parameters: Record<string, unknown>;
}
export interface Provider {
  complete(messages: Message[], tools: ToolSpec[], system: string): Promise<ProviderResponse>;
  formatAssistantTurn(response: ProviderResponse): Message;
  formatToolResult(call: ToolCall, result: string): Message;
}
export function wantsTools(r: ProviderResponse): boolean {
  return r.toolCalls.length > 0;
}


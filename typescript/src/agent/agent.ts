import { getProvider, type Message, type Provider, wantsTools } from "../providers/index.js";
import { Tool } from "../tools/tool.js";

const DEFAULT_SYSTEM =
  "You are a helpful assistant. Use the provided tools when they help you " +
  "answer accurately. Think step by step and call tools as needed.";

export type AgentEvent =
  | { type: "tool_call"; name: string; args: Record<string, unknown> }
  | { type: "tool_result"; name: string; result: string }
  | { type: "final"; text: string };

export interface AgentOptions {
  tools?: Tool[];
  provider?: Provider;
  system?: string;
  maxIterations?: number;
  onEvent?: (event: AgentEvent) => void;
}

export class Agent {
  private provider!: Provider;
  private tools = new Map<string, Tool>();
  private system: string;
  private maxIterations: number;
  private onEvent: (event: AgentEvent) => void;
  private providerPromise?: Promise<Provider>;

  constructor(opts: AgentOptions = {}) {
    if (opts.provider) this.provider = opts.provider;
    else this.providerPromise = getProvider();
    for (const t of opts.tools ?? []) this.tools.set(t.name, t);
    this.system = opts.system ?? DEFAULT_SYSTEM;
    this.maxIterations = opts.maxIterations ?? 8;
    this.onEvent = opts.onEvent ?? (() => {});
  }

  register(tool: Tool): void {
    this.tools.set(tool.name, tool);
  }

  async run(prompt: string): Promise<string> {
    if (!this.provider) this.provider = await this.providerPromise!;
    const messages: Message[] = [{ role: "user", content: prompt }];
    const specs = [...this.tools.values()].map((t) => t.spec());

    for (let i = 0; i < this.maxIterations; i++) {
      const response = await this.provider.complete(messages, specs, this.system);
      messages.push(this.provider.formatAssistantTurn(response));

      if (!wantsTools(response)) {
        this.onEvent({ type: "final", text: response.text });
        return response.text;
      }

      for (const call of response.toolCalls) {
        this.onEvent({ type: "tool_call", name: call.name, args: call.arguments });
        const tool = this.tools.get(call.name);
        const result = tool ? await tool.run(call.arguments) : `Error: unknown tool '${call.name}'`;
        this.onEvent({ type: "tool_result", name: call.name, result });
        messages.push(this.provider.formatToolResult(call, result));
      }
    }
    return "Stopped: reached max iterations without a final answer.";
  }
}
